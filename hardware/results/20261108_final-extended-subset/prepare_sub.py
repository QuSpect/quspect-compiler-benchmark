"""Hardware circuits for the re-run of the extended study with the final circuits (16-scenario subset).

Subset = the 16 scenarios of the extended study whose quspect CZ count (mean over seeds) changes by
at least 14% when the circuit is recompiled with the final compiler: Grover-3 a/b (chain, grid),
Adder-8 a/b (chain, grid), Hidden-shift-6 (chain a/b, grid b), QAOA-8 (chain a, grid a/b),
Draper-6 (grid a/b).

- quspect O3: recompiled with the final compiler (the quspect checkout on ``PYTHONPATH``, expected
  commit ``be4ecda``) on the coupling graphs of the extended study with seeds 0-2. The checks are
  those of the extended study's ``prepare_ext.py``, and every circuit must be byte-identical to the
  recompilation recorded in
  ``compilation/results/20261108-010221_final-hw-recompile/hw_recompile.json``. When several seeds
  of a scenario give the same text only one hardware circuit is kept;
- Qiskit O3 / tket O2: the hardware circuits and entries of the extended study's ``compiled.json``
  are reused unchanged (no recompilation).

Writes ``compiled.json`` in this directory (or ``--out``); the format is that of the extended study
plus a ``scenarios`` list.

Usage (from the package root)::

    PYTHONPATH=<quspect checkout at be4ecda>:. python hardware/results/20261108_final-extended-subset/prepare_sub.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qiskit import qasm2

from hardware.compile_lib import compile_all, topology_from_edges
from hardware.lq_convert import ideal_distribution, merge_1q, native_counts, with_measurements
from hardware.lqenv import software_versions
from hardware.prepare import tvd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EXT_DIR = ROOT / "hardware/results/20261107_extended-qz01"
RECOMPILE = ROOT / "compilation/results/20261108-010221_final-hw-recompile/hw_recompile.json"
CH, GR = "QZ01-repetition_code", "QZ01-surface_code"
SCENARIOS = [
    (CH, "adder8_a"), (GR, "adder8_a"), (CH, "adder8_b"), (GR, "adder8_b"),
    (CH, "qaoa8_a"), (GR, "qaoa8_a"), (GR, "qaoa8_b"),
    (CH, "grover3_a"), (GR, "grover3_a"), (CH, "grover3_b"), (GR, "grover3_b"),
    (GR, "draper6_a"), (GR, "draper6_b"),
    (CH, "hshift6_a"), (CH, "hshift6_b"), (GR, "hshift6_b"),
]
SEEDS = (0, 1, 2)
MAIN_SET = "main_v0.6.0"  # value of "set" for the main-run rows of hw_recompile.json
SOURCE_UNCHANGED = "extended study compiled.json (unchanged)"
SOURCE_RECOMPILED = "recompiled with the final compiler"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "compiled.json", help="output file")
    args = ap.parse_args()
    old = json.loads((EXT_DIR / "compiled.json").read_text())
    devs = json.loads((EXT_DIR / "devices.json").read_text())["backends"]
    # rows of the extended-study circuits = every row that does not belong to the main-run set
    ref = {(r["device"], r["workload"], r["seed"]): r for r in json.loads(RECOMPILE.read_text())["rows"]
           if r["set"] != MAIN_SET}
    wls = {w["key"]: w for w in old["workloads"]}
    scen = set(SCENARIOS)
    keep_wl = [w for w in old["workloads"] if any(wk == w["key"] for _, wk in SCENARIOS)]
    entries, circuits = [], {}
    # baselines: reused unchanged
    for e in old["entries"]:
        if (e["device"], e["workload"]) in scen and e["compiler"] != "quspect_O3":
            entries.append(e)
            cid = e["circuit_id"]
            circuits.setdefault(cid, {**old["circuits"][cid], "source": SOURCE_UNCHANGED})
    # quspect: recompiled with the final compiler
    topos = {}
    for dev, wk in SCENARIOS:
        if dev not in topos:
            d = next(x for x in devs if x["name"] == dev)
            edges = sorted({(min(a, b), max(a, b)) for a, b in d["topology"]["coupling_map"]})
            topos[dev] = topology_from_edges(dev, d["qubits"], edges)
        w = wls[wk]
        for seed in SEEDS:
            r = compile_all(w["qasm"], topos[dev], seed=seed, compilers=["quspect_O3"], check=True)["quspect_O3"]
            assert not r.bad_basis and r.bad_coupling == 0, (dev, wk, seed)
            assert r.equiv_fidelity > 1 - 1e-6, (dev, wk, seed, r.equiv_fidelity)
            hw = with_measurements(merge_1q(r.result.circuit), r.result.final_layout, w["n_logical"])
            dist = tvd(ideal_distribution(hw), w["ideal"])
            assert dist < 1e-6, (dev, wk, seed, dist)
            nat = native_counts(hw)
            assert nat["n_cz"] == r.metrics["n_2q"]
            text = qasm2.dumps(hw)
            assert text == ref[(dev, wk, seed)]["qasm_hw"], ("differs from hw_recompile.json", dev, wk, seed)
            cid = next((k for k, v in circuits.items() if v["device"] == dev and v["workload"] == wk
                        and v["compiler"] == "quspect_O3" and v["qasm_hw"] == text), None)
            if cid is None:
                cid = f"{dev}|{wk}|quspect_O3|s{seed}"
                circuits[cid] = {"device": dev, "workload": wk, "compiler": "quspect_O3", "seeds": [],
                                 "qasm_hw": text, "native": nat,
                                 "final_layout": list(map(int, r.result.final_layout)),
                                 "initial_layout": list(map(int, r.result.initial_layout)),
                                 "source": SOURCE_RECOMPILED}
            circuits[cid]["seeds"].append(seed)
            old_e = next(x for x in old["entries"] if (x["device"], x["workload"], x["compiler"], x["seed"])
                         == (dev, wk, "quspect_O3", seed))
            entries.append({"device": dev, "workload": wk, "compiler": "quspect_O3", "seed": seed,
                            "circuit_id": cid, "metrics": r.metrics, "native": nat,
                            "equiv_fidelity": r.equiv_fidelity,
                            "initial_layout": list(map(int, r.result.initial_layout)),
                            "final_layout": list(map(int, r.result.final_layout)),
                            "ideal_tvd_hw_vs_logical": dist,
                            "ext_native": old_e["native"], "ext_circuit_id": old_e["circuit_id"]})
            print(f"{dev[5:9]} {wk:10s} s{seed} CZ {old_e['native']['n_cz']} -> {nat['n_cz']}  "
                  f"depth {old_e['native']['depth']} -> {nat['depth']}", flush=True)
    doc = {"versions": software_versions(), "baseline_versions": old["versions"],
           "compilers": old["compilers"], "devices": old["devices"], "seeds": list(SEEDS),
           "scenarios": [list(s) for s in SCENARIOS], "workloads": keep_wl, "entries": entries,
           "circuits": circuits}
    args.out.write_text(json.dumps(doc, indent=1))
    print("unique circuits:", len(circuits), "entries:", len(entries),
          "quspect:", sum(v["compiler"] == "quspect_O3" for v in circuits.values()))


if __name__ == "__main__":
    main()
