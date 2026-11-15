"""Compilation-quality metrics and validity / correctness checks.

The output of every compiler is first converted to a qiskit physical circuit and then measured by
the same code, so that all compilers are counted in the same way.
"""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING, Any

import numpy as np

from compilation.config import BASIS_GATES, EQUIV_FIDELITY_TOL

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

    from compilation.compilers.base import CompileResult
    from compilation.topologies import Topology


def _is_2q(inst: Any) -> bool:
    return inst.operation.num_qubits == 2


def quality_metrics(qc: QuantumCircuit) -> dict[str, Any]:
    """Gate counts and depths.

    ``n_1q_runs`` is a gate-set-independent single-qubit metric: adjacent single-qubit gates are
    merged into runs, and the runs whose matrix is not the identity (up to global phase) are counted.
    """
    from qiskit.converters import circuit_to_dag

    ops = [i for i in qc.data if i.operation.name not in ("barrier", "measure")]
    n_2q = sum(1 for i in ops if _is_2q(i))
    n_1q = sum(1 for i in ops if i.operation.num_qubits == 1)

    dag = circuit_to_dag(qc)
    n_runs = 0
    for run in dag.collect_1q_runs():
        m = np.eye(2, dtype=complex)
        for node in run:
            m = node.op.to_matrix() @ m
        if not _is_identity_up_to_phase(m):
            n_runs += 1

    return {
        "n_2q": n_2q,
        "n_1q": n_1q,
        "n_1q_runs": n_runs,
        "n_total": n_2q + n_1q,
        "depth": qc.depth(lambda i: i.operation.name != "barrier"),
        "depth_2q": qc.depth(_is_2q),
    }


def _is_identity_up_to_phase(m: np.ndarray, atol: float = 1e-9) -> bool:
    return abs(abs(np.trace(m)) - 2.0) < atol


def check_basis(qc: QuantumCircuit) -> list[str]:
    """Return the names of gates outside the target gate set (empty list = valid)."""
    return sorted({i.operation.name for i in qc.data} - set(BASIS_GATES) - {"barrier"})


def check_coupling(qc: QuantumCircuit, topology: Topology) -> int:
    """Return the number of two-qubit gates that are not on a coupling edge."""
    edges = topology.edge_set()
    bad = 0
    for inst in qc.data:
        if inst.operation.num_qubits == 2:
            a, b = (qc.find_bit(q).index for q in inst.qubits)
            if (min(a, b), max(a, b)) not in edges:
                bad += 1
        elif inst.operation.num_qubits > 2:
            bad += 1
    return bad


def check_equivalence(
    logical_qasm: str,
    result: CompileResult,
    topology: Topology,
    *,
    trials: int = 2,
    seed: int = 1234,
) -> float:
    """State-vector equivalence check; returns the minimum fidelity over several random inputs.

    A random single-qubit state is prepared at the initial physical position of each logical qubit
    and the compiled output is run; the ideal result is the original circuit applied to the same
    random state, with logical qubit i at its final physical position. Ancilla qubits
    stay in |0>. The comparison uses |<ideal|out>|^2, which ignores the global phase.
    """
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    logical = QuantumCircuit.from_qasm_str(logical_qasm)
    n, big_n = logical.num_qubits, topology.num_qubits
    initial = _complete_layout(result.initial_layout, n, big_n)
    final = _complete_layout(result.final_layout, n, big_n)

    rng = random.Random(seed)
    worst = 1.0
    for _ in range(trials):
        angles = [
            tuple(rng.uniform(0, 2 * math.pi) for _ in range(3)) for _ in range(n)
        ]

        prep = QuantumCircuit(n)
        for q, (a, b, c) in enumerate(angles):
            prep.u(a, b, c, q)
        ideal_logical = prep.compose(logical)
        ideal = QuantumCircuit(big_n).compose(ideal_logical, qubits=final)

        actual = QuantumCircuit(big_n)
        for q, (a, b, c) in enumerate(angles):
            actual.u(a, b, c, initial[q])
        actual.compose(result.circuit, inplace=True)

        sv_ideal = Statevector(ideal)
        sv_actual = Statevector(actual)
        fid = float(abs(np.vdot(sv_ideal.data, sv_actual.data)) ** 2)
        worst = min(worst, fid)
    return worst


def _complete_layout(layout: list[int], n: int, big_n: int) -> list[int]:
    """If the layout is shorter than n (a logical qubit is not used by any gate), pad it with idle
    physical qubits."""
    out = list(layout[:n])
    free = [p for p in range(big_n) if p not in out]
    while len(out) < n:
        out.append(free.pop(0))
    return out


def is_equivalent(fidelity: float) -> bool:
    return fidelity >= 1 - EQUIV_FIDELITY_TOL
