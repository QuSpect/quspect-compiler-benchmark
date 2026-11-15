"""Compile the circuits of the hardware experiment, check equivalence locally, collect metrics and
write the physical circuits that are submitted.

Usage (from the package root; the quspect checkout on ``PYTHONPATH`` is the compiler version under
test)::

    PYTHONPATH=<quspect checkout>:. python -m hardware.prepare

Writes ``$HW_RESULTS_DIR/compiled.json`` (default
``hardware/results/20261030_previous-main/compiled.json``) with one entry per (coupling graph,
circuit, compiler):

- compilation metrics (benchmark conventions) and native gate counts of the hardware circuit;
- state-vector equivalence fidelity (compiler output vs logical circuit);
- OpenQASM 2.0 text of the hardware circuit (17 qubits, measurements included);
- ideal measurement distribution and target bit string (the ideal distribution of the hardware
  circuit is checked against that of the logical circuit).

In addition the compilation metrics are recorded for seeds 0-4 (``seed_sweep``), to show that seed 0
was not selected for its result. All hardware circuits use seed 0.
"""

from __future__ import annotations

import json

from qiskit import QuantumCircuit, qasm2

from hardware.compile_lib import COMPILERS, compile_all, topology_from_edges
from hardware.lq_convert import ideal_distribution, merge_1q, native_counts, with_measurements
from hardware.lqenv import RESULTS_DIR, device_edges, load_device, software_versions
from hardware.workloads import WORKLOADS

DEVICES = ("QZ01-repetition_code", "QZ01-surface_code")
SELECTED = ("bv_ones_10", "iqft_6", "adder_8")
SWEEP_SEEDS = (0, 1, 2, 3, 4)


def tvd(p: dict, q: dict) -> float:
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in keys)


def main() -> None:
    entries = []
    sweep = []
    for dev in DEVICES:
        topo = topology_from_edges(dev, load_device(dev)["qubits"], device_edges(dev))
        for wl in SELECTED:
            qasm = WORKLOADS[wl]()
            logical = QuantumCircuit.from_qasm_str(qasm)
            n = logical.num_qubits
            lm = logical.copy()
            lm.measure_all()
            ideal_logical = ideal_distribution(lm)
            target = max(ideal_logical, key=ideal_logical.get)

            for seed in SWEEP_SEEDS:
                res = compile_all(qasm, topo, seed=seed, check=False)
                for c, r in res.items():
                    sweep.append({"device": dev, "workload": wl, "compiler": c, "seed": seed,
                                  **{k: r.metrics[k] for k in ("n_2q", "depth", "depth_2q", "n_1q_runs")}})

            res = compile_all(qasm, topo, seed=0, check=True)
            for c, r in res.items():
                assert not r.bad_basis and r.bad_coupling == 0, (dev, wl, c)
                assert r.equiv_fidelity > 1 - 1e-6, (dev, wl, c, r.equiv_fidelity)
                phys = merge_1q(r.result.circuit)
                hw = with_measurements(phys, r.result.final_layout, n)
                ideal_hw = ideal_distribution(hw)
                d = tvd(ideal_hw, ideal_logical)
                assert d < 1e-6, (dev, wl, c, d)
                nat = native_counts(hw)
                assert nat["n_cz"] == r.metrics["n_2q"]
                entries.append({
                    "device": dev, "workload": wl, "compiler": c, "seed": 0,
                    "n_logical": n,
                    "metrics": r.metrics,
                    "native": nat,
                    "equiv_fidelity": r.equiv_fidelity,
                    "initial_layout": list(map(int, r.result.initial_layout)),
                    "final_layout": list(map(int, r.result.final_layout)),
                    "target": target,
                    "ideal": ideal_logical,
                    "ideal_tvd_hw_vs_logical": d,
                    "qasm_hw": qasm2.dumps(hw),
                })
                print(f"{dev:22s} {wl:11s} {c:11s} cz={nat['n_cz']:3d} su2={nat['n_su2']:3d} "
                      f"rz={nat['n_rz_virtual']:3d} depth={nat['depth']:3d} pulse_depth={nat['depth_pulse']:3d} "
                      f"cz_depth={nat['depth_cz']:3d} qubits={nat['physical_qubits_used']} eq={r.equiv_fidelity:.8f}",
                      flush=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "compiled.json").write_text(json.dumps(
        {"versions": software_versions(),
         "compilers": list(COMPILERS), "devices": list(DEVICES), "workloads": list(SELECTED),
         "entries": entries, "seed_sweep": sweep}, indent=1))


if __name__ == "__main__":
    main()
