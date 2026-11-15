"""Independent check of all de-duplicated hardware circuits of a ``compiled.json`` of the extended
study or of its re-run with the final circuits (Qiskit simulation only, no quspect).

For every circuit: the TVD between the ideal distribution of the hardware circuit (with
measurements) and that of the logical circuit; with the measurements removed, the state-vector
fidelity to the logical circuit on 5 random product-state inputs (mapped through the initial /
final layout).

Usage (from the package root)::

    PYTHONPATH=. python hardware/results/20261107_extended-qz01/verify_ext.py [run_dir] [--out verify.json]

``run_dir`` is the directory that holds ``compiled.json`` (default: the directory of this script;
pass ``hardware/results/20261108_final-extended-subset`` for the re-run). The result is written to
``<run_dir>/verify.json`` unless ``--out`` is given.
"""

from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from hardware.lq_convert import ideal_distribution
from hardware.prepare import tvd

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", nargs="?", type=Path, default=HERE,
                    help="directory that holds compiled.json (default: the directory of this script)")
    ap.add_argument("--out", type=Path, default=None, help="output file (default: <run_dir>/verify.json)")
    args = ap.parse_args()
    out_path = args.out or args.run_dir / "verify.json"
    doc = json.loads((args.run_dir / "compiled.json").read_text())
    wls = {w["key"]: w for w in doc["workloads"]}
    rng = random.Random(7)
    out, bad = [], 0
    for cid, e in doc["circuits"].items():
        w = wls[e["workload"]]
        hw = QuantumCircuit.from_qasm_str(e["qasm_hw"])
        d = tvd(ideal_distribution(hw), w["ideal"])
        logical = QuantumCircuit.from_qasm_str(w["qasm"])
        n, N = logical.num_qubits, hw.num_qubits
        body = hw.copy()
        body.remove_final_measurements(inplace=True)
        ini, fin = e["initial_layout"], e["final_layout"]
        worst = 1.0
        for _ in range(5):
            ang = [[rng.uniform(0, 2 * math.pi) for _ in range(3)] for _ in range(n)]
            p = QuantumCircuit(n)
            for q, (a, b, c) in enumerate(ang):
                p.u(a, b, c, q)
            ideal = QuantumCircuit(N).compose(p.compose(logical), qubits=fin[:n])
            act = QuantumCircuit(N)
            for q, (a, b, c) in enumerate(ang):
                act.u(a, b, c, ini[q])
            act.compose(body, inplace=True)
            worst = min(worst, abs(Statevector(ideal).inner(Statevector(act))) ** 2)
        worst = float(worst)
        ok = bool(d < 1e-6 and worst > 1 - 1e-9)
        bad += not ok
        out.append({"circuit_id": cid, "tvd": d, "worst_fidelity": worst, "ok": ok})
    out_path.write_text(json.dumps({"n": len(out), "failed": bad, "items": out}, indent=1))
    print(f"{len(out)} circuits, max TVD {max(x['tvd'] for x in out):.1e}, "
          f"min fidelity {min(x['worst_fidelity'] for x in out):.12f}, failed {bad}")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
