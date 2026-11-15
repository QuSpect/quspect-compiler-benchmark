"""Merge the results of all verification stages into a per-case table and a summary.

Stages (jsonl files written by qcec_verify.py into ``<root>/results/``):

1. ``full-*.jsonl``: exact Clifford comparison (stim) + combined QCEC check at the strict thresholds (main result);
2. ``relaxed.jsonl``: non-Clifford cases reported as not_equivalent by the main stage, re-checked with trace /
   fidelity thresholds of 1e-10;
3. ``zx.jsonl``: cases left inconclusive by the main stage (timeout / out of memory), ZX checker only;
4. ``sv*.jsonl``: cases still inconclusive or to be re-checked, with at most 26 (27) qubits after compaction:
   dense state vectors with random product inputs.

Each case gets its strongest verdict: exact (equivalent / equivalent_up_to_global_phase) > probably_equivalent >
timeout (including out of memory); not_equivalent is listed separately with the outcome of the re-check.

Usage (from the repository root)::

    python analysis/verification/summarize.py previous        # previous version (quspect 8ec73d8)
    python analysis/verification/summarize.py final           # final version (quspect be4ecda)
    python analysis/verification/summarize.py final/numeric   # final version, outputs with numerical instantiation

Writes ``<root>/results/verification.csv``, ``summary.json`` and ``summary.md``.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
# root -> title; each root contains outputs/ and results/
TITLES = {
    "previous": "previous version, quspect 8ec73d8: all quspect_O3 outputs with more than 20 physical qubits",
    "final": "final version, quspect be4ecda: all quspect_O3 outputs with more than 20 physical qubits",
    "final/numeric": "final version, quspect be4ecda: all quspect_O3 outputs that use numerical instantiation",
}
ROOT = HERE / "previous"
RES = ROOT / "results"
MATCH_COL = "match_reference"

SUITE_LABEL = {
    "cz-large_std": "Large-20 (CZ)",
    "cz-full": "Synthetic 20q heavy-hex + 32/50q (CZ)",
    "cz-qasm": "Standard-42 >20 phys. qubits (CZ)",
    "cx-qasm": "Standard-42 >20 phys. qubits (CX)",
    "ibm-qasm": "Standard-42 >20 phys. qubits (IBM)",
}
ORDER = ["equivalent", "equivalent_up_to_global_phase", "probably_equivalent",
         "not_equivalent", "timeout"]
EXACT = {"equivalent", "equivalent_up_to_global_phase"}


def _load(pattern: str) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for path in sorted(RES.glob(pattern)):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r  # the last record of a case wins
    return out


def _decider(r: dict) -> str:
    if r.get("clifford") in ("equal", "differ"):
        return "stim (Clifford tableau)"
    if r.get("mode") == "sv":
        return "dense statevector (3 random product inputs)"
    for item in (r.get("qcec_checkers") or "").split(";"):
        if "=" not in item:
            continue
        name, eq = item.split("=", 1)
        if eq in ("equivalent", "equivalent_up_to_global_phase", "not_equivalent"):
            return {"decision_diagram_alternating": "QCEC alternating (DD)",
                    "decision_diagram_simulation": "QCEC simulation (DD)",
                    "zx": "QCEC ZX"}.get(name, name)
    if r.get("qcec") == "probably_equivalent":
        return f"QCEC simulation ({r.get('qcec_sims')} random stimuli)"
    return ""


def main(argv: list[str] | None = None) -> None:
    global ROOT, RES
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("root", nargs="?", default="previous", choices=sorted(TITLES),
                   help="result set, relative to analysis/verification/")
    args = p.parse_args(argv)
    ROOT = HERE / args.root
    RES = ROOT / "results"
    title = TITLES[args.root]

    full = _load("full-*.jsonl")
    relaxed = _load("relaxed.jsonl")
    zxr = _load("zx.jsonl")
    sv = _load("sv*.jsonl")  # sv27.jsonl: 27-qubit additions (read later, override "skipped" in sv.jsonl)

    # list of cases (from the manifests under outputs/, so that no case is missed)
    manifest: dict[str, dict] = {}
    for d in sorted((ROOT / "outputs").iterdir()):
        mf = d / "manifest.csv"
        if not d.is_dir() or not mf.exists():
            continue
        with mf.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                manifest[f"{d.name}/{r['key']}"] = {**r, "set": d.name}

    rows = []
    for cid, m in sorted(manifest.items()):
        r = full.get(cid, {})
        status = r.get("status", "missing")
        decider = _decider(r) if status in EXACT | {"not_equivalent", "probably_equivalent"} else ""
        seconds = r.get("qcec_seconds") or r.get("clifford_seconds")
        tol = f"{r.get('trace_threshold', 1e-13):g}" if status in EXACT and r.get("qcec") != "skipped" else ""
        note = ""
        if status == "not_equivalent" and r.get("clifford") != "differ":
            # not equivalent at the strict thresholds: re-check with QCEC at 1e-10 and dense state vectors, to
            # separate floating-point noise from real errors
            rl, s_ = relaxed.get(cid, {}), sv.get(cid, {})
            sv_ok = s_.get("status") == "probably_equivalent"
            sv_bad = s_.get("status") == "not_equivalent"
            if rl.get("status") in EXACT and not sv_bad:
                note = (f"reported not equivalent at the strict thresholds (trace 1e-13 / fidelity 1e-12) by "
                        f"{r.get('qcec_checkers', '')}; re-check at 1e-10: {rl['status']} ({_decider(rl)})")
                if sv_ok:
                    note += f"; dense state vector 1-F={1 - s_['sv_fidelity']:.1e}"
                status, decider, tol = rl["status"], _decider(rl), "1e-10"
                seconds = rl.get("qcec_seconds")
            elif sv_ok:
                # QCEC still reports not equivalent at 1e-10, but the dense state-vector 1-F is at the
                # floating-point level (see also dense_random_check.py, random entangled inputs):
                # counted as probably_equivalent
                note = (f"reported not equivalent by QCEC at the strict thresholds and at 1e-10 "
                        f"({rl.get('qcec_checkers', r.get('qcec_checkers', ''))}); dense state vector "
                        f"1-F={1 - s_['sv_fidelity']:.1e} (numerical error of the decision diagrams)")
                status, decider, tol = "probably_equivalent", _decider(s_), ""
                seconds = s_.get("sv_seconds")
        if status in ("timeout", "error", "probably_equivalent"):
            z = zxr.get(cid, {})
            if z.get("status") in EXACT:
                status, decider, tol = z["status"], "QCEC ZX (ZX-only pass)", "exact (ZX)"
                seconds = z.get("qcec_seconds")
                note = "inconclusive in the main stage, proven by the ZX-only pass"
        if status in ("timeout", "error"):
            s_ = sv.get(cid, {})
            if s_.get("status") == "probably_equivalent":
                status, decider = "probably_equivalent", _decider(s_)
                seconds = s_.get("sv_seconds")
                note = f"dense state vector 1-F={1 - s_['sv_fidelity']:.1e}"
            elif s_.get("status") == "not_equivalent":
                status, decider = "not_equivalent", _decider(s_)
                note = f"dense state vector 1-F={1 - s_['sv_fidelity']:.1e}"
        if status in ("timeout", "error") and not note:
            err = r.get("error") or ""
            note = "out of memory (2.7 GB per process on the node)" if "bad_alloc" in err else err
            status = "timeout"  # timeouts and out-of-memory both count as inconclusive
        if status == "missing":
            status, note = "timeout", "not run"
        rows.append({
            "set": m["set"], "suite": SUITE_LABEL.get(m["set"], m["set"]),
            "circuit": m["circuit"], "topology": m["topology"], "seed": m["seed"],
            "n_logical": m["n_logical"], "n_physical": m["n_physical"],
            "n_active": r.get("n_active", ""), "n_work": r.get("n_work", ""),
            "n_2q": m["n_2q"], MATCH_COL: m.get("match_reference", ""),
            "status": status, "decided_by": decider, "tolerance": tol,
            "unitary_mode": r.get("unitary_mode", ""),
            "perm_consistent": r.get("perm_consistent", ""),
            "swaps_extracted": r.get("swaps_extracted", ""),
            "full_stage_status": r.get("status", ""),
            "full_stage_checkers": r.get("qcec_checkers", ""),
            "seconds": seconds, "host": r.get("host", ""), "note": note,
        })

    fields = list(rows[0])
    with (RES / "verification.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    by_suite: dict[str, Counter] = defaultdict(Counter)
    by_decider: Counter = Counter()
    for r in rows:
        by_suite[r["set"]][r["status"]] += 1
        if r["decided_by"]:
            by_decider[(r["status"], r["decided_by"])] += 1
    total = Counter(r["status"] for r in rows)
    summary = {
        "num_cases": len(rows),
        "by_suite": {k: dict(v) for k, v in by_suite.items()},
        "total": dict(total),
        "by_decider": {f"{s} | {d}": c for (s, d), c in sorted(by_decider.items())},
        "not_equivalent": [r for r in rows if r["status"] == "not_equivalent"],
    }
    (RES / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False),
                                      encoding="utf-8")

    lines = [f"# Equivalence verification summary ({title})", "",
             "| Suite | Cases | " + " | ".join(ORDER) + " |",
             "|---|---|" + "---|" * len(ORDER)]
    for key in [*SUITE_LABEL, *sorted(set(by_suite) - set(SUITE_LABEL))]:
        if key in by_suite:
            c = by_suite[key]
            lines.append(f"| {SUITE_LABEL.get(key, key)} | {sum(c.values())} | "
                         + " | ".join(str(c.get(s, 0)) for s in ORDER) + " |")
    lines.append(f"| **Total** | {len(rows)} | " + " | ".join(str(total.get(s, 0)) for s in ORDER) + " |")
    lines += ["", "## Deciding method", "", "| Verdict | Method | Cases |", "|---|---|---|"]
    lines += [f"| {s} | {d} | {c} |" for (s, d), c in sorted(by_decider.items())]
    nt = [r for r in rows if r["status"] == "timeout"]
    if nt:
        lines += ["", "## Inconclusive cases", "", "| Set | Circuit | Topology | 2q gates | Active qubits | Note |",
                  "|---|---|---|---|---|---|"]
        lines += [f"| {r['set']} | {r['circuit']} | {r['topology']} | {r['n_2q']} | "
                  f"{r['n_active']} | {r['status']} {r['note'][:60]} |" for r in nt]
    (RES / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
