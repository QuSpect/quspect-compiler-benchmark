"""Build the 117-instance routing set: Standard-42 circuits from compilation/qasm, lowered to {cx, rz, sx, x},
written in the suite format of SimpleTES (QASM3 circuits + a suite json), with a LightSABRE baseline
(Qiskit 2.6.1, 4 layout iterations, 20 layout trials, 20 swap trials).

A circuit is kept if it uses at most 20 qubits and has between 20 and 40000 two-qubit gates (39 circuits);
each is paired with the three devices q20, willow and heron_fez (117 instances).

The device topologies are NOT bundled. They are read from the user's SimpleTES checkout
(SIMPLETES_ROOT or --simpletes, see simpletes_paths.py) to compute the LightSABRE baseline; the suite json
only stores the relative name "topologies/<device>.json", which the runners resolve in the same checkout.

Usage: python routing/make_suite_117.py [--out routing/suite_117] [--simpletes /path/to/SimpleTES]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from qiskit import QuantumCircuit, qasm3, transpile
from qiskit.transpiler import CouplingMap, PassManager
from qiskit.transpiler.passes import SabreLayout

import simpletes_paths

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "compilation" / "qasm"
TOPOS = {"q20": 0.2, "willow": 0.4, "heron_fez": 0.4}  # device -> case weight (as in the SimpleTES suite)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "suite_117"), help="output directory")
    ap.add_argument("--simpletes", default="", help="SimpleTES checkout (default: $SIMPLETES_ROOT)")
    a = ap.parse_args()
    out = Path(a.out)
    topologies = {t: json.loads(simpletes_paths.topology_file(t, a.simpletes or None).read_text()) for t in TOPOS}
    (out / "circuits").mkdir(parents=True, exist_ok=True)

    cases = []
    for f in sorted(SRC.glob("*.qasm")):
        try:
            qc = QuantumCircuit.from_qasm_file(str(f))
        except Exception as exc:  # noqa: BLE001
            print("skip (parse)", f.name, exc)
            continue
        qc.remove_final_measurements(inplace=True)
        qc = transpile(qc, basis_gates=["cx", "rz", "sx", "x"], optimization_level=0)
        qc = QuantumCircuit.from_instructions(
            [ins for ins in qc.data if ins.operation.name not in ("barrier", "measure", "reset", "delay")],
            qubits=qc.qubits,
        )
        used = sorted({qc.find_bit(q).index for ins in qc.data for q in ins.qubits})
        if not used:
            continue
        # compact qubit indices (drop idle wires)
        m = {u: i for i, u in enumerate(used)}
        c2 = QuantumCircuit(len(used))
        for ins in qc.data:
            c2.append(ins.operation, [m[qc.find_bit(q).index] for q in ins.qubits])
        n2q = sum(1 for ins in c2.data if len(ins.qubits) == 2)
        if len(used) > 20 or n2q < 20 or n2q > 40000:
            print("skip (size)", f.name, len(used), n2q)
            continue
        name = f.stem
        (out / "circuits" / f"{name}.qasm").write_text(qasm3.dumps(c2))
        for t, w in TOPOS.items():
            edges = [tuple(e) for e in topologies[t]["edges"]]
            cm = CouplingMap(edges + [(b, a) for a, b in edges])
            pm = PassManager([SabreLayout(cm, seed=42, max_iterations=4, layout_trials=20, swap_trials=20)])
            routed = pm.run(c2)
            swaps = routed.count_ops().get("swap", 0)
            cases.append({"id": f"{name}_{t}", "qasm3_path": f"circuits/{name}.qasm",
                          "topology_path": f"topologies/{t}.json", "original_cnot_added": 3 * swaps,
                          "weight": w, "seed": 42, "n_log": len(used), "n2q": n2q})
        print("ok", name, len(used), n2q, flush=True)

    (out / "suite_117.json").write_text(json.dumps({"cases": cases}, indent=1))
    print(len(cases), "cases")


if __name__ == "__main__":
    main()
