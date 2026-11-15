"""Hardware circuits of the main run with the final compiler (the paper's hardware experiment, 6 scenarios).

- quspect O3: recompiled with the final compiler (the quspect checkout on ``PYTHONPATH``, expected
  commit ``be4ecda``) with the coupling graphs, seed 0 and gate set of the v0.6.0 run. The checks are
  those of ``hardware/prepare.py`` (gate set, coupling, state-vector equivalence fidelity
  >= 1 - 1e-6, TVD < 1e-6 between the ideal distribution with measurements and that of the logical
  circuit), and every circuit must be byte-identical to the recompilation recorded in
  ``compilation/results/20261108-010221_final-hw-recompile/hw_recompile.json``;
- Qiskit O3 / tket O2: the hardware circuits of ``hardware/results/v0.6.0/compiled.json`` are reused
  unchanged (no recompilation).

Writes ``compiled.json`` in this directory (or ``--out``) in the format of ``v0.6.0/compiled.json``,
so that ``hardware.run_hw`` / ``hardware.analyze`` / ``hardware.verify_compiled`` can use it directly
(with ``HW_RESULTS_DIR`` pointing to this directory).

Usage (from the package root)::

    PYTHONPATH=<quspect checkout at be4ecda>:. python hardware/results/20261108_final-main/prepare_main.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qiskit import QuantumCircuit, qasm2

from hardware.compile_lib import compile_all, topology_from_edges
from hardware.lq_convert import ideal_distribution, merge_1q, native_counts, with_measurements
from hardware.lqenv import software_versions
from hardware.prepare import tvd
from hardware.workloads import WORKLOADS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "hardware/results/v0.6.0"
RECOMPILE = ROOT / "compilation/results/20261108-010221_final-hw-recompile/hw_recompile.json"
MAIN_SET = "main_v0.6.0"  # value of "set" for the main-run rows of hw_recompile.json
SOURCE_UNCHANGED = "v0.6.0/compiled.json (unchanged)"
SOURCE_RECOMPILED = "recompiled with the final compiler"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "compiled.json", help="output file")
    args = ap.parse_args()
    old = json.loads((SRC / "compiled.json").read_text())
    devs = json.loads((SRC / "devices.json").read_text())["backends"]
    ref = {(r["device"], r["workload"], r["seed"]): r for r in json.loads(RECOMPILE.read_text())["rows"]
           if r["set"] == MAIN_SET}
    entries = []
    for e in old["entries"]:
        if e["compiler"] != "quspect_O3":
            entries.append({**e, "source": SOURCE_UNCHANGED})
            continue
        dev, wl, seed = e["device"], e["workload"], e["seed"]
        d = next(x for x in devs if x["name"] == dev)
        edges = sorted({(min(a, b), max(a, b)) for a, b in d["topology"]["coupling_map"]})
        topo = topology_from_edges(dev, d["qubits"], edges)
        r = compile_all(WORKLOADS[wl](), topo, seed=seed, compilers=["quspect_O3"], check=True)["quspect_O3"]
        assert not r.bad_basis and r.bad_coupling == 0, (dev, wl)
        assert r.equiv_fidelity > 1 - 1e-6, (dev, wl, r.equiv_fidelity)
        n = e["n_logical"]
        hw = with_measurements(merge_1q(r.result.circuit), r.result.final_layout, n)
        dist = tvd(ideal_distribution(hw), e["ideal"])
        assert dist < 1e-6, (dev, wl, dist)
        nat = native_counts(hw)
        assert nat["n_cz"] == r.metrics["n_2q"]
        text = qasm2.dumps(hw)
        assert text == ref[(dev, wl, seed)]["qasm_hw"], ("differs from hw_recompile.json", dev, wl)
        lm = QuantumCircuit.from_qasm_str(WORKLOADS[wl]())
        lm.measure_all()
        assert tvd(ideal_distribution(lm), e["ideal"]) < 1e-9
        entries.append({
            "device": dev, "workload": wl, "compiler": "quspect_O3", "seed": seed, "n_logical": n,
            "metrics": r.metrics, "native": nat, "equiv_fidelity": r.equiv_fidelity,
            "initial_layout": list(map(int, r.result.initial_layout)),
            "final_layout": list(map(int, r.result.final_layout)),
            "target": e["target"], "ideal": e["ideal"], "ideal_tvd_hw_vs_logical": dist, "qasm_hw": text,
            "source": SOURCE_RECOMPILED, "same_as_v0.6.0": text == e["qasm_hw"],
            "v0.6.0_native": e["native"],
        })
        print(f"{dev[5:9]} {wl:11s} CZ {e['native']['n_cz']} -> {nat['n_cz']}  depth {e['native']['depth']} -> "
              f"{nat['depth']}  same={text == e['qasm_hw']}", flush=True)
    doc = {"versions": software_versions(), "baseline_versions": old["versions"],
           "compilers": old["compilers"], "devices": old["devices"], "workloads": old["workloads"],
           "entries": entries}
    args.out.write_text(json.dumps(doc, indent=1))


if __name__ == "__main__":
    main()
