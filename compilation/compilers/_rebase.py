"""Pure basis change (rebase) from the output of an external compiler to the benchmark basis.

Shared by the BQSKit, MQT QMAP, Cirq and superoptimizer adapters; built on qiskit passes.

BQSKit / MQT QMAP / Cirq and similar frameworks natively emit gate sets that differ from
``BASIS_GATES`` (U3, PhasedXZ, SWAP, ...), so their output has to be translated uniformly.
This module **only changes the basis and does no additional optimization**:

1. Two-qubit gates are translated one by one, exactly, to the target two-qubit gate
   (SWAP -> 3 CX/CZ, CX <-> CZ with H on both sides). The number of two-qubit gates, the
   qubits they act on and their order are unchanged; nothing is cancelled or resynthesized.
2. Every maximal single-qubit run (adjacent single-qubit gates on one qubit between two
   two-qubit gates) is merged into one unitary and then expanded to the target basis with a
   fixed template:
   - ``ibm``: ZSX Euler decomposition (rz/sx/x);
   - ``cz``/``cx``: ZXZ Euler decomposition, with Rx(theta) written as H.Rz(theta).H.
   A single-qubit run equal to the identity (up to global phase) is removed.

Merging single-qubit runs is a local operation implicit in any rebase (it never crosses a
two-qubit gate and changes neither the 2q gate count nor the 2q depth), so these compilers
are fully comparable with qiskit/tket on the 2q metrics; for single-qubit gates the
basis-independent ``n_1q_runs`` metric gives a fairer comparison.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from compilation.config import BASIS_GATES, BASIS_NAME, TWO_QUBIT_GATE

if TYPE_CHECKING:
    from qiskit import QuantumCircuit


def to_basis(qc: QuantumCircuit) -> QuantumCircuit:
    """Translate a physical circuit of gates on <=2 qubits to ``BASIS_GATES`` (qubit indices unchanged)."""
    from qiskit.circuit.equivalence_library import SessionEquivalenceLibrary
    from qiskit.transpiler import PassManager
    from qiskit.transpiler.passes import (
        BasisTranslator,
        Optimize1qGatesDecomposition,
        RemoveBarriers,
    )

    for inst in qc.data:
        if inst.operation.num_qubits > 2:
            raise ValueError(
                f"rebase only accepts gates on <=2 qubits, got {inst.operation.name}"
            )

    two_q = TWO_QUBIT_GATE
    stage1 = PassManager(
        [
            RemoveBarriers(),
            # merge 1q gates (including UnitaryGate) run by run into U first, so that
            # BasisTranslator only has to handle the 2q gates
            Optimize1qGatesDecomposition(basis=["u"]),
            BasisTranslator(SessionEquivalenceLibrary, target_basis=[two_q, "u"]),
            # merge the H gates introduced by the 2q translation with the adjacent
            # single-qubit gates, again run by run (still never across a 2q gate)
            Optimize1qGatesDecomposition(basis=["u"]),
        ]
    )
    out = stage1.run(qc)
    _check_2q(out, two_q)
    if BASIS_NAME == "ibm":
        out = PassManager([Optimize1qGatesDecomposition(basis=list(BASIS_GATES))]).run(
            out
        )
    else:
        out = _u_to_zxz_h(out)
    bad = {i.operation.name for i in out.data} - set(BASIS_GATES)
    if bad:
        raise RuntimeError(f"gates outside the basis remain after rebase: {sorted(bad)}")
    return out


def _check_2q(qc: QuantumCircuit, two_q: str) -> None:
    for inst in qc.data:
        if inst.operation.num_qubits == 2 and inst.operation.name != two_q:
            raise RuntimeError(
                f"2q gate {inst.operation.name} could not be translated to {two_q}"
            )


def _u_to_zxz_h(qc: QuantumCircuit) -> QuantumCircuit:
    """Expand every single-qubit U by ZXZ Euler decomposition, with Rx(theta) = H.Rz(theta).H."""
    import math

    from qiskit import QuantumCircuit as QC
    from qiskit.synthesis import OneQubitEulerDecomposer

    dec = OneQubitEulerDecomposer("ZXZ")
    new = QC(*qc.qregs, *qc.cregs, global_phase=qc.global_phase)
    for inst in qc.data:
        op = inst.operation
        if op.num_qubits != 1:
            new.append(op, inst.qubits, inst.clbits)
            continue
        sub = dec(op.to_matrix(), simplify=True)
        new.global_phase += sub.global_phase
        (q,) = inst.qubits
        for s in sub.data:
            name, params = s.operation.name, s.operation.params
            if name == "rz":
                new.rz(params[0], q)
            elif name == "rx":
                theta = float(params[0])
                if math.isclose(abs(theta), math.pi, abs_tol=1e-12):
                    new.x(q)  # Rx(+-pi) = X (up to a global phase)
                    new.global_phase += -math.copysign(math.pi / 2, theta)
                else:
                    new.h(q)
                    new.rz(theta, q)
                    new.h(q)
            else:
                raise RuntimeError(f"ZXZ decomposition produced an unexpected gate {name}")
    return new
