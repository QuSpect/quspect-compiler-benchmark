"""Control run (2026-11-08): the final and the v0.6.0 quspect circuits back to back under one
calibration, with Qiskit O3 as the anchor.

Same statistics as ``hardware.analyze``: Wilson interval of the three pooled rounds; hierarchical
bootstrap (B = 20000) for the 95% interval of each difference and its one-sided probability.
Output: ``summary.json`` and ``summary.md`` in this directory.  Runs offline.

Usage (from the package root)::

    PYTHONPATH=. python hardware/results/20261108_final-main-control/analyze_control.py
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from hardware.analyze import bit_order, hier_bootstrap, load_runs, norm_counts, wilson

HERE = Path(__file__).resolve().parent
DEV = {"QZ01-repetition_code": "chain", "QZ01-surface_code": "grid"}
WL = {"bv_ones_10": "BV-10", "iqft_6": "IQFT-6", "adder_8": "Adder-8"}
VER = {"quspect_O3": "quspect final", "quspect_v060": "quspect v0.6.0", "qiskit_O3": "Qiskit O3"}


def main() -> None:
    doc = json.loads((HERE / "compiled.json").read_text())
    ent = {(e["device"], e["workload"], e["compiler"]): e for e in doc["entries"]}
    runs = load_runs(HERE)
    order = bit_order(runs)
    data = defaultdict(list)
    n_jobs = 0
    # whether the calibration changed during the run: derived from calibration snapshots that are
    # not published; read from derived_calibration.json
    dpath = HERE / "derived_calibration.json"
    calsum = json.loads(dpath.read_text())["calibration_summary"] if dpath.exists() else None
    for run in runs:
        for j in run["jobs"]:
            n_jobs += 1
            if j.get("status") != "completed" or j["label"] == "probe_bitorder":
                continue
            wl, c = j["label"].split("|")
            counts = norm_counts(j["counts"], order)
            tgt = ent[(run["device"], wl, c)]["target"]
            n = sum(counts.values())
            data[(run["device"], wl, c)].append({"rep": run["rep"], "k": counts.get(tgt, 0), "n": n})
    cells, pairs = [], []
    for d in DEV:
        for w in WL:
            for c in VER:
                rs = sorted(data[(d, w, c)], key=lambda r: r["rep"])
                K, N = sum(r["k"] for r in rs), sum(r["n"] for r in rs)
                lo, hi = wilson(K, N)
                cells.append({"device": d, "workload": w, "version": c, "p": K / N, "wilson": [lo, hi],
                              "rep_p": [r["k"] / r["n"] for r in rs], "n_cz": ent[(d, w, c)]["native"]["n_cz"],
                              "depth": ent[(d, w, c)]["native"]["depth"]})
            for a, b in (("quspect_O3", "quspect_v060"), ("quspect_O3", "qiskit_O3"), ("quspect_v060", "qiskit_O3")):
                ra = sorted(data[(d, w, a)], key=lambda r: r["rep"])
                rb = sorted(data[(d, w, b)], key=lambda r: r["rep"])
                m, lo, hi, p = hier_bootstrap([r["k"] for r in ra], [r["n"] for r in ra], [r["k"] for r in rb], [r["n"] for r in rb])
                pa = sum(r["k"] for r in ra) / sum(r["n"] for r in ra)
                pb = sum(r["k"] for r in rb) / sum(r["n"] for r in rb)
                pairs.append({"device": d, "workload": w, "a": a, "b": b, "delta": pa - pb, "lo": lo, "hi": hi, "p_boot": p,
                              "verdict": "+" if lo > 0 else "−" if hi < 0 else "0"})
    out = {"bit_order": order, "n_jobs": n_jobs, "calibration_summary": calsum, "cells": cells, "pairs": pairs}
    (HERE / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    L = ["# Control run: final against v0.6.0 quspect circuits (one calibration, back to back, 3 rounds x 4000 shots)", "",
         f"{n_jobs} jobs (including the bit-order probe); distinct calibration updates during the run: "
         f"{calsum['distinct_calibration_updates'] if calsum else 'n/a'} (from derived_calibration.json; the calibration "
         "snapshots are not published).", "",
         "| Graph | Circuit | quspect final: CZ / depth / p | quspect v0.6.0: CZ / depth / p | Qiskit O3: CZ / p | final - v0.6.0 [CI] | final - Qiskit [CI] | v0.6.0 - Qiskit [CI] |",
         "|---|---|---|---|---|---|---|---|"]
    cm = {(x["device"], x["workload"], x["version"]): x for x in cells}
    pm = {(x["device"], x["workload"], x["a"], x["b"]): x for x in pairs}
    for d in DEV:
        for w in WL:
            q, v, k = (cm[(d, w, c)] for c in VER)
            ps = [pm[(d, w, a, b)] for a, b in (("quspect_O3", "quspect_v060"), ("quspect_O3", "qiskit_O3"), ("quspect_v060", "qiskit_O3"))]
            L.append(f"| {DEV[d]} | {WL[w]} | {q['n_cz']} / {q['depth']} / **{q['p']:.3f}** | {v['n_cz']} / {v['depth']} / {v['p']:.3f} | "
                     f"{k['n_cz']} / {k['p']:.3f} | " + " | ".join(f"{x['delta']:+.3f} [{x['lo']:+.3f}, {x['hi']:+.3f}] {x['verdict']}" for x in ps) + " |")
    (HERE / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
