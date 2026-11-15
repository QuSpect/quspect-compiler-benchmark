"""Re-run of the extended study with the final circuits (2026-11-08) against the extended study
with the v0.6.0 circuits (2026-11-07), scenario by scenario.

Input: ``summary<suffix>.json`` of this directory and ``summary_all.json`` (all six rounds) of
``20261107_extended-qz01``, both written by ``analyze_ext.py``.  Output: ``compare<suffix>.json``
and ``compare<suffix>.md``.  Runs offline.

Both sides are restricted to the 16 scenarios of the re-run x 2 baselines = 32 comparisons, and
the two-sided Benjamini-Hochberg procedure (q = 0.05) is recomputed within these 32 comparisons
for each side (in the extended study itself the family is its 72 comparisons).

Usage (from the package root)::

    PYTHONPATH=. python hardware/results/20261108_final-extended-subset/compare_ext.py [_all]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXT_DIR = HERE.parents[0] / "20261107_extended-qz01"
SUF = sys.argv[1] if len(sys.argv) > 1 else "_all"
DEV = {"QZ01-repetition_code": "chain", "QZ01-surface_code": "grid"}
CN = {"qiskit_O3": "Qiskit O3", "tket_O2": "tket O2", "quspect_O3": "quspect O3"}
SIGN = {"win": "+", "loss": "−", "tie": "0"}


def bh(ps, q=0.05):
    ps = np.asarray(ps)
    o = np.argsort(ps)
    m = len(ps)
    ok = ps[o] <= q * np.arange(1, m + 1) / m
    k = int(np.max(np.nonzero(ok)[0]) + 1) if ok.any() else 0
    res = np.zeros(m, bool)
    res[o[:k]] = True
    return res


def tally(rows, tag, src, rej):
    """``rej``: (device, workload, baseline) -> rejected by the two-sided BH over all rows of ``src``."""
    v = [r[src][f"verdict_{tag}"] for r in rows]
    k = [rej[(r["device"], r["workload"], r["baseline"])] for r in rows]
    d = [r[src][tag]["delta"] for r in rows]
    return {"n": len(rows), "higher": sum(x > 0 for x in d), "sig_plus": v.count("win"),
            "sig_minus": v.count("loss"), "ns": v.count("tie"),
            "bh_plus": sum(a and x > 0 for a, x in zip(k, d, strict=True)),
            "bh_minus": sum(a and x < 0 for a, x in zip(k, d, strict=True))}


def main() -> None:
    new = json.loads((HERE / f"summary{SUF}.json").read_text())
    old = json.loads((EXT_DIR / "summary_all.json").read_text())
    comp = json.loads((HERE / "compiled.json").read_text())
    wls = {w["key"]: w for w in comp["workloads"]}
    oc = {(c["device"], c["workload"], c["baseline"]): c for c in old["comparisons"]}
    rows = []
    for c in new["comparisons"]:
        k = (c["device"], c["workload"], c["baseline"])
        rows.append({"device": k[0], "workload": k[1], "baseline": k[2], "family": c["family"], "new": c, "old": oc[k]})
    out = {"n_jobs": new["n_jobs"], "n_completed": new["n_completed"], "rounds": new["rounds"],
           "round_sd_mean": new["round_sd_mean"], "calibration_summary": new.get("calibration_summary")}
    for tag in ("avg", "seed0"):
        for src in ("old", "new"):
            # two-sided Benjamini-Hochberg with the 32 comparisons of this side as one family
            p2 = [2 * min(r[src][tag]["p_boot"], 1 - r[src][tag]["p_boot"]) for r in rows]
            rej = {(r["device"], r["workload"], r["baseline"]): bool(x) for r, x in zip(rows, bh(p2), strict=True)}
            out[f"tally_{tag}_{src}"] = {b: tally([r for r in rows if b == "all" or r["baseline"] == b], tag, src, rej)
                                         for b in ("qiskit_O3", "tket_O2", "all")}
    out["round_pairs_new"] = {b: {"n": sum(len(r["new"]["round_delta"]) for r in rows if r["baseline"] == b),
                                  "quspect_higher": sum(r["new"]["round_wins"] for r in rows if r["baseline"] == b)}
                              for b in ("qiskit_O3", "tket_O2")}
    out["round_pairs_old"] = {b: {"n": sum(len(r["old"]["round_delta"]) for r in rows if r["baseline"] == b),
                                  "quspect_higher": sum(r["old"]["round_wins"] for r in rows if r["baseline"] == b)}
                              for b in ("qiskit_O3", "tket_O2")}
    changes = []
    for r in rows:
        a, b = SIGN[r["old"]["verdict_avg"]], SIGN[r["new"]["verdict_avg"]]
        if a != b:
            changes.append(f"{DEV[r['device']]} {r['family']} {wls[r['workload']]['label']} vs {CN[r['baseline']]}: {a} -> {b}")
    out["verdict_changes_avg"] = changes
    # change of the metric of the baseline circuits (byte-identical on both days): drift of the device
    ocell = {x["circuit_id"]: x for x in old["cells"]}
    drift = [x["metric"] - ocell[x["circuit_id"]]["metric"] for x in new["cells"] if x["compiler"] != "quspect_O3"]
    out["baseline_drift"] = {"n": len(drift), "mean": float(np.mean(drift)), "mean_abs": float(np.mean(np.abs(drift))),
                             "max_abs": float(np.max(np.abs(drift)))}
    out["rows"] = [{"device": r["device"], "workload": r["workload"], "baseline": r["baseline"],
                    "old": {t: r["old"][t] for t in ("avg", "seed0")} | {"cz_q": r["old"]["cz_q"], "cz_b": r["old"]["cz_b"],
                                                                          "verdict_avg": r["old"]["verdict_avg"], "verdict_seed0": r["old"]["verdict_seed0"]},
                    "new": {t: r["new"][t] for t in ("avg", "seed0")} | {"cz_q": r["new"]["cz_q"], "cz_b": r["new"]["cz_b"],
                                                                          "verdict_avg": r["new"]["verdict_avg"], "verdict_seed0": r["new"]["verdict_seed0"],
                                                                          "round_wins": r["new"]["round_wins"], "round_n": len(r["new"]["round_delta"])}}
                   for r in rows]
    (HERE / f"compare{SUF}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    L = [f"# Re-run of the extended study with the final circuits (rounds: {SUF.strip('_') or 'all'}) against the "
         "v0.6.0 circuits of 2026-11-07 (seed average unless stated)", ""]
    L.append(f"{out['n_jobs']} jobs ({out['n_completed']} completed), {out['rounds']} rounds; mean standard deviation of one circuit "
             f"between rounds {out['round_sd_mean']:.3f}. The baseline circuits are byte-identical to those of 2026-11-07; change of their "
             f"metric between the two days: mean {out['baseline_drift']['mean']:+.3f}, mean absolute {out['baseline_drift']['mean_abs']:.3f}, "
             f"maximum absolute {out['baseline_drift']['max_abs']:.3f} ({out['baseline_drift']['n']} circuits).")
    L += ["", "| Graph | Circuit | Input | Baseline | CZ quspect (v0.6.0 -> final) / baseline | v0.6.0: quspect / baseline, delta [CI] | verdict | "
          "final: quspect / baseline, delta [CI] | verdict | seed-0 verdict v0.6.0 -> final | rounds won (final) |",
          "|---|---|---|---|---|---|:-:|---|:-:|:-:|--:|"]
    for r in rows:
        o, n = r["old"], r["new"]
        cq_o, cq_n, cb = np.mean(o["cz_q"]), np.mean(n["cz_q"]), np.mean(n["cz_b"])
        L.append(f"| {DEV[r['device']]} | {r['family']} | {wls[r['workload']]['label']} | {CN[r['baseline']]} | {cq_o:.1f} -> {cq_n:.1f} / {cb:.1f} | "
                 f"{o['avg']['q']:.3f} / {o['avg']['b']:.3f}, {o['avg']['delta']:+.3f} [{o['avg']['lo']:+.3f}, {o['avg']['hi']:+.3f}] | {SIGN[o['verdict_avg']]} | "
                 f"{n['avg']['q']:.3f} / {n['avg']['b']:.3f}, {n['avg']['delta']:+.3f} [{n['avg']['lo']:+.3f}, {n['avg']['hi']:+.3f}] | {SIGN[n['verdict_avg']]} | "
                 f"{SIGN[o['verdict_seed0']]} -> {SIGN[n['verdict_seed0']]} | {n['round_wins']}/{len(n['round_delta'])} |")
    L += ["", "## Tally (32 comparisons; two-sided BH recomputed within the 32)", "",
          "| Seeds | Circuits | Baseline | higher | sig. + | sig. - | n.s. | BH + / - |", "|---|---|---|--:|--:|--:|--:|---|"]
    for tag in ("avg", "seed0"):
        for src, nm in (("old", "v0.6.0 (2026-11-07)"), ("new", "final")):
            for b in ("qiskit_O3", "tket_O2", "all"):
                t = out[f"tally_{tag}_{src}"][b]
                L.append(f"| {'seed average' if tag == 'avg' else 'seed 0'} | {nm} | {CN.get(b, 'both')} | {t['higher']} | {t['sig_plus']} | "
                         f"{t['sig_minus']} | {t['ns']} | {t['bh_plus']} / {t['bh_minus']} |")
    rp, rpo = out["round_pairs_new"], out["round_pairs_old"]
    L += ["", f"Back-to-back pairs within a round in which quspect is higher: final, against Qiskit {rp['qiskit_O3']['quspect_higher']}/{rp['qiskit_O3']['n']}, "
          f"against tket {rp['tket_O2']['quspect_higher']}/{rp['tket_O2']['n']}; v0.6.0 on the same scenarios, against Qiskit "
          f"{rpo['qiskit_O3']['quspect_higher']}/{rpo['qiskit_O3']['n']}, against tket {rpo['tket_O2']['quspect_higher']}/{rpo['tket_O2']['n']}.", "",
          "Changes of the verdict (seed average):", ""] + [f"- {x}" for x in changes]
    (HERE / f"compare{SUF}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
