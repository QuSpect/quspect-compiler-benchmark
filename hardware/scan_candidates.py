"""Candidate scan: compare the compilation metrics of the three compilers on the two QZ01 coupling
graphs (chain and grid); used to choose the circuits of the hardware experiment.

Usage (from the package root; optional arguments restrict the scan to the named workloads)::

    PYTHONPATH=<quspect checkout>:. python -m hardware.scan_candidates [workload ...]

Writes ``$HW_RESULTS_DIR/candidate_scan.json`` (default
``hardware/results/20261030_previous-main/candidate_scan.json``); rows already present are kept.
"""

from __future__ import annotations

import json
import sys

from compilation.circuits import generate, load_qasm_dir
from hardware.compile_lib import compile_all, topology_from_edges
from hardware.lqenv import RESULTS_DIR, device_edges, load_device
from hardware.workloads import WORKLOADS


def main() -> None:
    names = sys.argv[1:] or list(WORKLOADS)
    topos = {
        dev: topology_from_edges(dev, load_device(dev)["qubits"], device_edges(dev))
        for dev in ("QZ01-repetition_code", "QZ01-surface_code")
    }
    path = RESULTS_DIR / "candidate_scan.json"
    rows = json.loads(path.read_text()) if path.exists() else []
    done = {(r["workload"], r["device"]) for r in rows}
    for wl in names:
        qasm = WORKLOADS[wl]()
        for dev, topo in topos.items():
            if (wl, dev) in done:
                continue
            res = compile_all(qasm, topo)
            row = {"workload": wl, "device": dev}
            for c, r in res.items():
                row[c] = {**r.metrics, "equiv": r.equiv_fidelity, "bad_basis": r.bad_basis,
                          "bad_coupling": r.bad_coupling}
            rows.append(row)
            print(f"{wl:22s} {dev:22s} " + "  ".join(
                f"{c}: 2q={r.metrics['n_2q']:3d} d={r.metrics['depth']:3d} d2={r.metrics['depth_2q']:3d} "
                f"1q={r.metrics['n_1q_runs']:3d} eq={r.equiv_fidelity:.6f}" for c, r in res.items()), flush=True)
            path.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
