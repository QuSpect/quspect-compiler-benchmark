"""Extended study: compile, check equivalence and write the hardware circuits (seeds 0-2,
de-duplicated by circuit text).

Usage (from the package root)::

    PYTHONPATH=<quspect v0.6.0 checkout>:. python hardware/results/20261107_extended-qz01/prepare_ext.py [--out FILE]

The coupling graphs are read from ``$HW_DEVICES_JSON`` (default ``hardware/devices.json``; the device
snapshot taken for this run is ``devices.json`` in this directory and has the same coupling maps).

Writes ``compiled.json`` in this directory (or ``--out``):

- ``entries``: one per (coupling graph, workload input, compiler, seed): compilation metrics, native
  gate counts of the hardware circuit, state-vector equivalence fidelity, layouts, TVD between the
  ideal distribution of the hardware circuit and that of the logical circuit, ``circuit_id``;
- ``circuits``: the de-duplicated hardware circuits (when one compiler emits exactly the same text
  for several seeds only one copy is kept) with their QASM (17 qubits, measurements included);
  ``circuit_id`` has the form ``<backend>|<workload input>|<compiler>|s<smallest seed>``;
- ``workloads``: workload inputs, success criterion, set of success strings, ideal distribution;
- ``excluded``: seed-0 compilation metrics of the excluded candidates (mirror Clifford circuits).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from qiskit import QuantumCircuit, qasm2  # noqa: E402

from hardware.compile_lib import COMPILERS, compile_all, topology_from_edges  # noqa: E402
from hardware.lq_convert import ideal_distribution, merge_1q, native_counts, with_measurements  # noqa: E402
from hardware.lqenv import device_edges, load_device, software_versions  # noqa: E402
from hardware.prepare import tvd  # noqa: E402
from workloads_ext import all_workloads, excluded_workloads  # noqa: E402

DEVICES = ("QZ01-repetition_code", "QZ01-surface_code")
SEEDS = (0, 1, 2)


def success_set(w, ideal: dict) -> list[str]:
    if w.kind == "support":
        return sorted(k for k, v in ideal.items() if v > 1e-9)
    if w.kind == "marked":
        return list(w.marked)
    return []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "compiled.json", help="output file")
    args = ap.parse_args()
    wls = all_workloads()
    entries, circuits, wl_meta = [], {}, []
    for w in wls:
        logical = QuantumCircuit.from_qasm_str(w.qasm)
        n = logical.num_qubits
        lm = logical.copy()
        lm.measure_all()
        ideal = ideal_distribution(lm)
        succ = success_set(w, ideal)
        wl_meta.append({"key": w.key, "family": w.family, "label": w.label, "kind": w.kind,
                        "n_logical": n, "success_set": succ,
                        "ideal_success": sum(ideal.get(s, 0.0) for s in succ) if succ else None,
                        "ideal": ideal, "qasm": w.qasm, "note": w.note})
    for dev in DEVICES:
        topo = topology_from_edges(dev, load_device(dev)["qubits"], device_edges(dev))
        for w, meta in zip(wls, wl_meta, strict=True):
            n = meta["n_logical"]
            for seed in SEEDS:
                t0 = time.time()
                res = compile_all(w.qasm, topo, seed=seed, check=True)
                for c, r in res.items():
                    assert not r.bad_basis and r.bad_coupling == 0, (dev, w.key, c, seed)
                    assert r.equiv_fidelity > 1 - 1e-6, (dev, w.key, c, seed, r.equiv_fidelity)
                    hw = with_measurements(merge_1q(r.result.circuit), r.result.final_layout, n)
                    ideal_hw = ideal_distribution(hw)
                    d = tvd(ideal_hw, meta["ideal"])
                    assert d < 1e-6, (dev, w.key, c, seed, d)
                    nat = native_counts(hw)
                    assert nat["n_cz"] == r.metrics["n_2q"]
                    text = qasm2.dumps(hw)
                    cid = next((k for k, v in circuits.items()
                                if v["device"] == dev and v["workload"] == w.key and v["compiler"] == c
                                and v["qasm_hw"] == text), None)
                    if cid is None:
                        cid = f"{dev}|{w.key}|{c}|s{seed}"
                        circuits[cid] = {"device": dev, "workload": w.key, "compiler": c, "seeds": [],
                                         "qasm_hw": text, "native": nat,
                                         "final_layout": list(map(int, r.result.final_layout)),
                                         "initial_layout": list(map(int, r.result.initial_layout))}
                    circuits[cid]["seeds"].append(seed)
                    entries.append({"device": dev, "workload": w.key, "compiler": c, "seed": seed,
                                    "circuit_id": cid, "metrics": r.metrics, "native": nat,
                                    "equiv_fidelity": r.equiv_fidelity,
                                    "initial_layout": list(map(int, r.result.initial_layout)),
                                    "final_layout": list(map(int, r.result.final_layout)),
                                    "ideal_tvd_hw_vs_logical": d})
                print(f"{dev[5:9]} {w.key:10s} s{seed} " + " ".join(
                    f"{c}:{e['native']['n_cz']}/{e['native']['depth']}" for c, e in
                    ((e["compiler"], e) for e in entries[-3:])) + f"  {time.time() - t0:.1f}s", flush=True)

    excluded = []
    for w in excluded_workloads():
        for dev in DEVICES:
            topo = topology_from_edges(dev, load_device(dev)["qubits"], device_edges(dev))
            res = compile_all(w.qasm, topo, seed=0, check=True)
            excluded.append({"device": dev, "workload": w.key, "family": w.family,
                             "metrics": {c: {k: r.metrics[k] for k in ("n_2q", "depth", "depth_2q")}
                                         for c, r in res.items()},
                             "equiv": {c: r.equiv_fidelity for c, r in res.items()}})
    doc = {"versions": software_versions(), "compilers": list(COMPILERS), "devices": list(DEVICES),
           "seeds": list(SEEDS), "workloads": wl_meta, "entries": entries, "circuits": circuits,
           "excluded": excluded}
    args.out.write_text(json.dumps(doc, indent=1))
    print("unique circuits:", len(circuits), "entries:", len(entries))


if __name__ == "__main__":
    main()
