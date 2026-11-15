"""Compare two main-type hardware runs (by default the 2026-10-30 run with the previous version
and the 2026-11-02 run with quspect v0.6.0).

Input: two run directories, each with ``compiled.json`` and ``summary.json`` (the latter written
by :mod:`hardware.analyze`).  Output, on stdout and in ``<new>/compare_vs_prev.json``:

- compiled circuits of both runs (CZ count, CZ depth, su2 count, total depth; whether the
  submitted circuit is the same text, has the same CZ gates (as a multiset, and in the same order), the same initial layout and the
  same final mapping);
- success probability of each (graph, circuit, compiler) in both runs, delta = new - earlier,
  with a hierarchical-bootstrap 95% interval;
- the difference quspect - baseline in both runs.

The two runs have different calibrations, so the change of the success probability of one
circuit mixes the device state with the change of the circuit; only the differences between
compilers within one run are comparable.  Runs offline.

Usage (from the package root)::

    python -m hardware.compare_runs hardware/results/20261030_previous-main hardware/results/v0.6.0
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from hardware.analyze import (
    CNAME,
    COMPILERS,
    DEVICES,
    DSHORT,
    WNAME,
    WORKLOADS,
    _pfmt,
    hier_bootstrap,
)


def _cz_gates(qasm: str) -> list[tuple[int, ...]]:
    """CZ gates of a submitted circuit as unordered qubit pairs, in the order of the text."""
    return [tuple(sorted(map(int, re.findall(r"\[(\d+)\]", ln))))
            for ln in qasm.splitlines() if ln.startswith("cz ")]


def _load(d: Path):
    comp = json.loads((d / "compiled.json").read_text())
    summ = json.loads((d / "summary.json").read_text())
    ents = {(e["device"], e["workload"], e["compiler"]): e for e in comp["entries"]}
    cells = {(c["device"], c["workload"], c["compiler"]): c for c in summ["cells"]}
    comps = {(c["device"], c["workload"], c["baseline"]): c for c in summ["comparisons"]}
    return comp, ents, cells, comps


def _rep_counts(cell: dict) -> tuple[list[int], list[int]]:
    n_rep = cell["n"] // cell["n_reps"]
    ks = [round(p * n_rep) for p in cell["rep_p"]]
    return ks, [n_rep] * len(ks)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("prev", type=Path)
    ap.add_argument("new", type=Path)
    args = ap.parse_args()

    _, e_old, c_old, p_old = _load(args.prev)
    comp_new, e_new, c_new, p_new = _load(args.new)
    out = {"prev": args.prev.name, "new": args.new.name, "versions_new": comp_new.get("versions"),
           "compile": [], "success": [], "advantage": []}

    print("\n### Compiled circuits: earlier run -> new run\n")
    print("| Graph | Circuit | Compiler | CZ | CZ depth | su2 | depth | circuit text | CZ gates | layouts |")
    print("|---|---|---|--:|--:|--:|--:|---|---|---|")
    for dev in DEVICES:
        for wl in WORKLOADS:
            for c in COMPILERS:
                a, b = e_old[(dev, wl, c)], e_new[(dev, wl, c)]
                row = {"device": dev, "workload": wl, "compiler": c,
                       "same_circuit": a["qasm_hw"] == b["qasm_hw"],
                       "same_cz_gates": sorted(_cz_gates(a["qasm_hw"])) == sorted(_cz_gates(b["qasm_hw"])),
                       "same_cz_order": _cz_gates(a["qasm_hw"]) == _cz_gates(b["qasm_hw"]),
                       "same_initial_layout": a["initial_layout"] == b["initial_layout"],
                       "same_final_layout": a["final_layout"] == b["final_layout"]}
                cols = []
                for k in ("n_cz", "depth_cz", "n_su2", "depth"):
                    x, y = a["native"][k], b["native"][k]
                    row[k] = [x, y]
                    cols.append(f"{x}" if x == y else f"{x} -> **{y}**")
                out["compile"].append(row)
                same = ["same" if row[k] else "different" for k in ("same_circuit", "same_cz_gates")]
                same.append("same" if row["same_initial_layout"] and row["same_final_layout"] else "different")
                print(f"| {DSHORT[dev]} | {WNAME[wl]} | {CNAME[c]} | " + " | ".join(cols + same) + " |")

    print("\n### Success probability: earlier run -> new run (delta = new - earlier, hierarchical bootstrap)\n")
    print("| Graph | Circuit | Compiler | earlier p | new p | delta | 95% CI |")
    print("|---|---|---|--:|--:|--:|---|")
    for dev in DEVICES:
        for wl in WORKLOADS:
            for c in COMPILERS:
                a, b = c_old.get((dev, wl, c)), c_new.get((dev, wl, c))
                if not a or not b:
                    continue
                ka, na = _rep_counts(a)
                kb, nb = _rep_counts(b)
                _, lo, hi, _ = hier_bootstrap(kb, nb, ka, na)
                d = b["p"] - a["p"]
                out["success"].append({"device": dev, "workload": wl, "compiler": c, "p_prev": a["p"],
                                       "p_new": b["p"], "delta": d, "boot_lo": lo, "boot_hi": hi})
                print(f"| {DSHORT[dev]} | {WNAME[wl]} | {CNAME[c]} | {a['p']:.3f} | {b['p']:.3f} | "
                      f"{d:+.3f} | [{lo:+.3f}, {hi:+.3f}] |")

    print("\n### quspect - baseline in both runs\n")
    print("| Graph | Circuit | Baseline | earlier delta p [CI] | earlier p_boot | new delta p [CI] | new p_boot | rounds won (new) |")
    print("|---|---|---|---|--:|---|--:|--:|")
    for dev in DEVICES:
        for wl in WORKLOADS:
            for base in ("qiskit_O3", "tket_O2"):
                a, b = p_old.get((dev, wl, base)), p_new.get((dev, wl, base))
                if not a or not b:
                    continue
                out["advantage"].append({"device": dev, "workload": wl, "baseline": base,
                                         "prev": a, "new": b})
                print(f"| {DSHORT[dev]} | {WNAME[wl]} | {CNAME[base]} | "
                      f"{a['delta']:+.3f} [{a['boot_lo']:+.3f}, {a['boot_hi']:+.3f}] | {_pfmt(a['boot_p'], 20000)} | "
                      f"{b['delta']:+.3f} [{b['boot_lo']:+.3f}, {b['boot_hi']:+.3f}] | {_pfmt(b['boot_p'], 20000)} | "
                      f"{b['rep_wins']} |")

    (args.new / "compare_vs_prev.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
