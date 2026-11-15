"""Convert compiler output (a physical qiskit circuit) into the circuit that is run on the chip.

The same post-processing is applied to all three compilers:

1. Adjacent single-qubit gates on each wire are merged into one ``u3`` (qiskit
   ``Optimize1qGatesDecomposition``; it only touches single-qubit runs and changes neither the
   two-qubit gates nor their order). On the chip the provider SDK turns each ``u3`` into one native
   ``su2`` pulse (a virtual ``rz`` when it is diagonal), so the single-qubit gate count equals the
   number of non-trivial runs.
2. Logical qubit i is measured into classical bit i on the physical qubit ``final_layout[i]`` that
   holds it at the end of the compiled circuit.
3. The circuit has as many qubits as the chip (17) and qubit indices are physical indices; no
   ``initial_layout`` is passed and jobs are submitted with ``transpile=False``, so neither the
   provider SDK nor the cloud service applies any layout, routing or optimisation (see
   hardware/README.md).
"""

from __future__ import annotations

import numpy as np


def merge_1q(qc):
    from qiskit.transpiler import PassManager
    from qiskit.transpiler.passes import Optimize1qGatesDecomposition

    return PassManager([Optimize1qGatesDecomposition(basis=["u3"])]).run(qc)


def with_measurements(qc, final_layout, n_logical):
    from qiskit import ClassicalRegister, QuantumCircuit

    out = QuantumCircuit(qc.num_qubits)
    out.compose(qc, inplace=True)
    creg = ClassicalRegister(n_logical, "c")
    out.add_register(creg)
    meas = [final_layout[i] for i in range(n_logical)]
    out.barrier(*meas)
    for i, p in enumerate(meas):
        out.measure(p, creg[i])
    return out


def native_counts(qc) -> dict:
    """Native gate counts of a hardware circuit (a u3 with theta ~ 0 counts as a virtual rz)."""
    n_cz = n_su2 = n_rz = 0
    for inst in qc.data:
        name = inst.operation.name
        if name == "cz":
            n_cz += 1
        elif name == "u3":
            theta = float(inst.operation.params[0])
            if abs(np.sin(theta / 2)) < 1e-9:
                n_rz += 1
            else:
                n_su2 += 1
        elif name in ("barrier", "measure"):
            pass
        else:
            raise ValueError(f"unexpected gate {name}")
    body = qc.copy()
    body.remove_final_measurements(inplace=True)
    depth = body.depth(lambda i: i.operation.name not in ("barrier",))
    depth_pulse = body.depth(
        lambda i: i.operation.name == "cz"
        or (i.operation.name == "u3" and abs(np.sin(float(i.operation.params[0]) / 2)) >= 1e-9)
    )
    used = sorted({qc.find_bit(q).index for inst in qc.data for q in inst.qubits
                   if inst.operation.name != "barrier"})
    return {"n_cz": n_cz, "n_su2": n_su2, "n_rz_virtual": n_rz, "depth": depth,
            "depth_pulse": depth_pulse, "depth_cz": body.depth(lambda i: i.operation.name == "cz"),
            "physical_qubits_used": used}


def to_quspect(qc_measured):
    """qiskit circuit -> quspect circuit (via OpenQASM 2.0), for submission through quspect's LogicalQubit provider."""
    from qiskit import qasm2

    from quspect.ir import qasm2_loads

    return qasm2_loads(qasm2.dumps(qc_measured))


def ideal_distribution(qc_measured) -> dict[str, float]:
    """Ideal (noiseless) measurement distribution; keys are bit strings in the qiskit convention (classical bit 0 rightmost)."""
    from qiskit.quantum_info import Statevector

    body = qc_measured.copy()
    meas = [(qc_measured.find_bit(i.qubits[0]).index, qc_measured.find_bit(i.clbits[0]).index)
            for i in qc_measured.data if i.operation.name == "measure"]
    body.remove_final_measurements(inplace=True)
    probs = Statevector(body).probabilities_dict(qargs=[p for p, _ in sorted(meas, key=lambda t: t[1])])
    return {k: float(v) for k, v in probs.items() if v > 1e-12}
