"""Print the verification numbers quoted in the paper from the stored result files.

Covers limitation (ii) (outputs with more than 20 physical qubits, previous and final version) and the independent
check of the 420 outputs with numerical instantiation (Sec. "Correctness and complexity"). Read-only; run
``summarize.py`` first if the result files changed.

Usage (repository root)::

    python analysis/verification/paper_numbers.py
"""

from __future__ import annotations

import csv
import gzip
import json
import statistics
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXACT = ("equivalent", "equivalent_up_to_global_phase")


def _jsonl(*paths: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r
    return out


def _table(root: Path) -> list[dict]:
    with (root / "results" / "verification.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["id"] = f"{r['set']}/{r['circuit']}__{r['topology']}__s{r['seed']}"
    return rows


def more_than_20_qubits(version: str) -> None:
    root = HERE / version
    rows = _table(root)
    sv = _jsonl(*sorted((root / "results").glob("sv*.jsonl")))
    exact = [r for r in rows if r["status"] in EXACT]
    dense = [r for r in rows if r["status"] == "probably_equivalent"]
    large = [r for r in rows if r["set"] == "cz-large_std"]
    print(f"[{version} version, outputs with more than 20 physical qubits]")
    print(f"  outputs: {len(rows)}; metrics equal to the reported run: "
          f"{sum(r['match_reference'] == 'yes' for r in rows)}")
    print(f"  proven equivalent: {len(exact)} (at the relaxed threshold 1e-10: "
          f"{sum(r['tolerance'] == '1e-10' for r in exact)})")
    print(f"  passed dense state-vector tests: {len(dense)}, "
          f"max 1-F = {max(1 - sv[r['id']]['sv_fidelity'] for r in dense):.2e}")
    print(f"  not equivalent: {sum(r['status'] == 'not_equivalent' for r in rows)}; "
          f"inconclusive: {sum(r['status'] == 'timeout' for r in rows)}")
    print(f"  Large-20: {sum(r['status'] == 'timeout' for r in large)} of {len(large)} inconclusive, "
          f"{sum(r['status'] in EXACT for r in large)} proven")


def byte_identical() -> None:
    same = total = 0
    for f in sorted((HERE / "final" / "outputs").glob("*/*.json.gz")):
        g = HERE / "previous" / "outputs" / f.parent.name / f.name
        with gzip.open(f, "rt", encoding="utf-8") as fa, gzip.open(g, "rt", encoding="utf-8") as fb:
            same += json.load(fa)["compiled_qasm"] == json.load(fb)["compiled_qasm"]
        total += 1
    print(f"  compiled QASM byte-identical between the previous and the final version: {same} of {total}")


def qram_case() -> None:
    cid = "cz-qasm/qasmbench_qram_20__heavy_hex_d5__s0"
    res = HERE / "final" / "results"
    full = _jsonl(*sorted(res.glob("full-*.jsonl")))[cid]
    relaxed = _jsonl(res / "relaxed.jsonl")[cid]
    sv = _jsonl(res / "sv.jsonl")[cid]
    print(f"  {cid}: strict {full['status']} ({full.get('qcec_checkers')}); 1e-10 {relaxed['status']} "
          f"({relaxed.get('qcec_checkers')}); dense 1-F = {1 - sv['sv_fidelity']:.2e}")


def fault_injection() -> None:
    rows = _jsonl(HERE / "previous" / "results" / "mutation.jsonl").values()
    by = Counter((r["set"], r["status"]) for r in rows)
    print("[fault injection, previous version]")
    for (kind, status), c in sorted(by.items()):
        print(f"  {kind:<16} {status:<16} {c}")
    print(f"  accepted as (probably) equivalent: "
          f"{sum(r['status'] in (*EXACT, 'probably_equivalent') for r in rows)}")


def numeric() -> None:
    root = HERE / "final" / "numeric"
    res = root / "results"
    rows = _table(root)
    full = _jsonl(res / "full-node.jsonl")
    relaxed = _jsonl(res / "relaxed.jsonl")
    sv = _jsonl(res / "sv.jsonl")
    uni = _jsonl(res / "unitary.jsonl")
    exact = [r for r in rows if r["status"] in EXACT]
    dense = [r for r in rows if r["status"] == "probably_equivalent"]
    incon = [r for r in rows if r["status"] == "timeout"]
    print("[final version, outputs with numerical instantiation]")
    print(f"  outputs: {len(rows)}; proven by QCEC / stim: {len(exact)} "
          f"(only at the relaxed threshold 1e-10: {sum(r['tolerance'] == '1e-10' for r in exact)})")
    print(f"  inconclusive: {len(incon)} "
          f"({', '.join(r['circuit'] + ' on ' + r['topology'] + ', ' + r['n_active'] + ' qubits' for r in incon)})")
    print(f"  checked densely only: {len(dense)}")

    def by_sim(r: dict) -> bool:
        return "decision_diagram_simulation=not_equivalent" in (r.get("qcec_checkers") or "")

    ne_strict = [r["id"] for r in dense if full[r["id"]]["status"] == "not_equivalent"]
    ne_relaxed = [i for i in ne_strict if relaxed.get(i, {}).get("status") == "not_equivalent"]
    print(f"  of these, reported not_equivalent by QCEC at the strict thresholds: {len(ne_strict)} "
          f"({sum(by_sim(full[i]) for i in ne_strict)} by the simulation checker)")
    print(f"    re-check at 1e-10: {dict(Counter(relaxed.get(i, {}).get('status', 'not run') for i in ne_strict))} "
          f"({sum(by_sim(relaxed[i]) for i in ne_relaxed)} of the not_equivalent by the simulation checker)")
    u = [uni[i] for i in ne_strict if uni[i]["status"] != "skipped"]
    print(f"    full unitaries available for {len(u)} of them, max elementwise deviation "
          f"{max(r['max_abs'] for r in u):.3e}")
    print(f"    dense state vectors on the {len(dense)}: max 1-F = "
          f"{max(1 - sv[r['id']]['sv_fidelity'] for r in dense):.2e}")
    svd = [r for r in sv.values() if "sv_fidelity" in r]
    print(f"  dense state vectors: {len(svd)} outputs (at most {max(r['n_active'] for r in svd)} active qubits), "
          f"max 1-F = {max(1 - r['sv_fidelity'] for r in svd):.2e}")
    ud = [r for r in uni.values() if r["status"] != "skipped"]
    dev = [r["max_abs"] for r in ud]
    worst = max(ud, key=lambda r: r["max_abs"])
    print(f"  full unitaries: {len(ud)} outputs (at most {max(r['n_active'] for r in ud)} qubits after compaction), "
          f"median elementwise deviation {statistics.median(dev):.2e}")
    print(f"    above 1e-10: {sum(d > 1e-10 for d in dev)}; above 1e-9: {sum(d > 1e-9 for d in dev)}")
    print(f"    largest: {worst['id']} max_abs = {worst['max_abs']:.3e}, "
          f"1-|tr|/d = {worst['one_minus_trace']:.2e}")


def main() -> None:
    more_than_20_qubits("previous")
    more_than_20_qubits("final")
    byte_identical()
    qram_case()
    fault_injection()
    numeric()


if __name__ == "__main__":
    main()
