"""Stress set: synthetic families (random / qft / qaoa / heisenberg, 32 and 50 qubits) on a line of the
same width (Table "tab:beam-stress").

The decay penalty and the release valve of the beam router were added for long, crowded chains of this
kind; on the 72- and 117-instance sets they hardly matter, so they are tested on this set separately.
Usage: python make_stress.py <output directory>   (writes circuits/, topologies/, stress_suite.json;
the output is regenerated on demand and not part of the package)
"""
import json
import sys
from pathlib import Path

from qiskit import QuantumCircuit, qasm3, transpile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from compilation.circuits import generate  # noqa: E402

out = Path(sys.argv[1])
(out / "circuits").mkdir(parents=True, exist_ok=True)
(out / "topologies").mkdir(exist_ok=True)
cases = []
for n in (32, 50):
    topo = f"line{n}"
    (out / "topologies" / f"{topo}.json").write_text(
        json.dumps({"num_qubits": n, "edges": [[i, i + 1] for i in range(n - 1)]}))
    for fam in ("random", "qft", "qaoa", "heisenberg"):
        bc = generate(fam, n, seed=0)
        qc = QuantumCircuit.from_qasm_str(bc.qasm)
        qc.remove_final_measurements(inplace=True)
        qc = transpile(qc, basis_gates=["cx", "rz", "sx", "x"], optimization_level=0)
        qc = QuantumCircuit.from_instructions(
            [i for i in qc.data if i.operation.name not in ("barrier", "measure", "reset", "delay")],
            qubits=qc.qubits)
        c2 = QuantumCircuit(qc.num_qubits)  # single register named q[...], required by the parser of run_beam
        for ins in qc.data:
            c2.append(ins.operation, [qc.find_bit(q).index for q in ins.qubits])
        qc = c2
        (out / "circuits" / f"{bc.name}.qasm").write_text(qasm3.dumps(qc))
        cases.append({"id": f"{bc.name}_{topo}", "qasm3_path": f"circuits/{bc.name}.qasm",
                      "topology_path": f"topologies/{topo}.json", "original_cnot_added": 0,
                      "weight": 1.0, "seed": 42})
(out / "stress_suite.json").write_text(json.dumps({"cases": cases}, indent=1))
print(len(cases), "cases")
