"""Recompile the quspect circuits of the hardware experiments with the final version of quspect (compile only).

Two sets of circuits:

- main experiment (6 scenarios, quspect v0.6.0, seed 0): ``hardware/results/v0.6.0/compiled.json``;
- extended study (36 scenarios x seeds 0-2): ``hardware/results/20261107_extended-qz01/compiled.json``.

Every quspect O3 entry is recompiled with the quspect found on ``PYTHONPATH`` for the same chip coupling graph, seed
and basis, and passes the same checks as the original scripts (basis, coupling, state-vector equivalence fidelity
>= 1 - 1e-6, total-variation distance < 1e-6 between the ideal distribution of the measured hardware circuit and
that of the logical circuit).  CZ count / CZ depth / total depth are counted as submitted to the hardware (adjacent
single-qubit gates merged into one SU(2), measurements placed by the final layout) and compared with the circuit
that was originally run.

Usage (from the repository root)::

    PYTHONPATH=$QUSPECT_PATH:. python analysis/final_eval/hw_recompile.py <output directory>

where ``$QUSPECT_PATH`` is a checkout of quspect at the commit to evaluate (be4ecda for the paper).  Writes
``<output directory>/hw_recompile.json`` (one row per entry) and ``hw_recompile.md`` (one table per set).  The
output used by the paper is ``compilation/results/20261108-010221_final-hw-recompile/``.
"""

from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

from qiskit import QuantumCircuit, qasm2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from hardware.compile_lib import compile_all, topology_from_edges
from hardware.lq_convert import (
    ideal_distribution,
    merge_1q,
    native_counts,
    with_measurements,
)
from hardware.prepare import tvd
from hardware.workloads import WORKLOADS

SETS = {
    "main_v0.6.0": ROOT / "hardware/results/v0.6.0",
    "extended": ROOT / "hardware/results/20261107_extended-qz01",
}


def device_topo(devices_json: Path, name: str):
    devs = json.loads(devices_json.read_text())["backends"]
    d = next(x for x in devs if x["name"] == name)
    edges = sorted({(min(a, b), max(a, b)) for a, b in d["topology"]["coupling_map"]})
    return topology_from_edges(name, d["qubits"], edges)


def quspect_version() -> dict:
    import subprocess

    import quspect

    root = Path(quspect.__file__).resolve().parent.parent
    sha = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False).stdout.strip()
    return {"commit": sha}


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for set_name, d in SETS.items():
        doc = json.loads((d / "compiled.json").read_text())
        if set_name == "extended":
            qasm_of = {w["key"]: w["qasm"] for w in doc["workloads"]}
            ideal_of = {w["key"]: w["ideal"] for w in doc["workloads"]}
            nlog_of = {w["key"]: w["n_logical"] for w in doc["workloads"]}
        else:
            qasm_of = {k: WORKLOADS[k]() for k in doc["workloads"]}
            ideal_of, nlog_of = {}, {}
            for k, q in qasm_of.items():
                lc = QuantumCircuit.from_qasm_str(q)
                nlog_of[k] = lc.num_qubits
                lm = lc.copy()
                lm.measure_all()
                ideal_of[k] = ideal_distribution(lm)
        # baselines (Qiskit O3 / tket O2) of the same (chip, scenario, seed)
        base = {(e["device"], e["workload"], e["seed"], e["compiler"]): e["native"] for e in doc["entries"]}
        topos = {}
        for e in doc["entries"]:
            if e["compiler"] != "quspect_O3":
                continue
            dev, wl, seed = e["device"], e["workload"], e["seed"]
            topo = topos.setdefault(dev, device_topo(d / "devices.json", dev))
            t0 = time.time()
            r = compile_all(qasm_of[wl], topo, seed=seed, compilers=["quspect_O3"], check=True)["quspect_O3"]
            assert not r.bad_basis and r.bad_coupling == 0, (set_name, dev, wl, seed)
            assert r.equiv_fidelity > 1 - 1e-6, (set_name, dev, wl, seed, r.equiv_fidelity)
            hw = with_measurements(merge_1q(r.result.circuit), r.result.final_layout, nlog_of[wl])
            dist = tvd(ideal_distribution(hw), ideal_of[wl])
            assert dist < 1e-6, (set_name, dev, wl, seed, dist)
            nat = native_counts(hw)
            assert nat["n_cz"] == r.metrics["n_2q"]
            old = e["native"]
            text_new = qasm2.dumps(hw)
            row = {
                "set": set_name, "device": dev, "workload": wl, "seed": seed,
                "old": {k: old[k] for k in ("n_cz", "depth", "depth_cz", "n_su2")},
                "new": {k: nat[k] for k in ("n_cz", "depth", "depth_cz", "n_su2")},
                "same_circuit": text_new == e.get("qasm_hw", (doc.get("circuits", {}).get(e.get("circuit_id"), {}) or {}).get("qasm_hw")),
                "equiv_fidelity": r.equiv_fidelity,
                "tvd_hw_vs_logical": dist,
                "seconds": r.metrics["seconds"],
                "qiskit_O3": {k: base[(dev, wl, seed, "qiskit_O3")][k] for k in ("n_cz", "depth")},
                "tket_O2": {k: base[(dev, wl, seed, "tket_O2")][k] for k in ("n_cz", "depth")},
                "initial_layout": list(map(int, r.result.initial_layout)),
                "final_layout": list(map(int, r.result.final_layout)),
                "qasm_hw": text_new,
            }
            rows.append(row)
            print(f"{set_name:11s} {dev[5:9]} {wl:10s} s{seed} CZ {old['n_cz']}->{nat['n_cz']} "
                  f"depth {old['depth']}->{nat['depth']} {time.time() - t0:.1f}s", flush=True)
    meta = {"quspect": quspect_version(), "sources": {k: str(v.relative_to(ROOT)) for k, v in SETS.items()}}
    (out / "hw_recompile.json").write_text(json.dumps({"meta": meta, "rows": rows}, indent=1))
    write_md(out, rows, meta)


def write_md(out: Path, rows: list[dict], meta: dict) -> None:
    L = [f"# Hardware circuits recompiled (quspect `{meta['quspect']['commit'][:7]}`, compile only)", ""]
    for set_name in SETS:
        sub = [r for r in rows if r["set"] == set_name]
        if not sub:
            continue
        L += [f"## {set_name}", "",
              "| chip | scenario | seed | CZ old -> new | depth old -> new | CZ depth old -> new | identical circuit | Qiskit O3 CZ | tket O2 CZ |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in sub:
            o, n = r["old"], r["new"]
            L.append(f"| {r['device'][5:]} | {r['workload']} | {r['seed']} | {o['n_cz']} -> {n['n_cz']} | {o['depth']} -> {n['depth']} | "
                     f"{o['depth_cz']} -> {n['depth_cz']} | {'yes' if r['same_circuit'] else 'no'} | {r['qiskit_O3']['n_cz']} | {r['tket_O2']['n_cz']} |")
        dcz = [r["new"]["n_cz"] - r["old"]["n_cz"] for r in sub]
        L += ["", (f"{len(sub)} entries; CZ fewer {sum(x < 0 for x in dcz)}, same {sum(x == 0 for x in dcz)}, more {sum(x > 0 for x in dcz)}; "
              f"median CZ change {statistics.median(dcz)}; byte-identical circuits {sum(r['same_circuit'] for r in sub)}"), ""]
    (out / "hw_recompile.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
