"""Adapter for Google Cirq (cirq-core 1.7.0): CZ-gateset optimization + ``RouteCQC`` routing.

Cirq has no "one-call compile" entry point; the flow recommended by the official Cirq
transformer documentation is assembled here:

1. ``optimize_for_target_gateset(CZTargetGateset)``: decomposes gates on 3 or more qubits,
   merges adjacent 2q blocks and resynthesizes them to CZ with KAK, and merges single-qubit
   gates into PhasedXZ;
2. ``RouteCQC`` (Cirq's heuristic router, with lookahead; default ``LineInitialMapper``
   initial layout);
3. ``optimize_for_target_gateset(CZTargetGateset)`` once more: merges the SWAPs inserted by
   routing with adjacent gates and resynthesizes them, and removes negligible gates / empty
   moments.

Cirq's output is CZ + single-qubit gates (PhasedXZ etc.). It is converted to qiskit exactly,
gate by gate (single-qubit gates as unitary matrices), and then rebased by :mod:`._rebase`
(CZ -> H.CX.H for the cx basis; single-qubit runs are expanded with the template).

Qubit conventions: the device graph nodes are ``cirq.LineQubit(i)``, where i is the physical
qubit index. ``RouteCQC`` returns initial_mapping (logical -> initial physical) and
swap_mapping (initial physical -> final physical), hence
``final[logical] = swap_map[initial_map[logical]]``.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

import numpy as np

from compilation.compilers.base import CompileResult

if TYPE_CHECKING:
    from compilation.topologies import Topology


_CZ = np.diag([1, 1, 1, -1]).astype(complex)


class CirqCompiler:
    name = "cirq"

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        import cirq
        import networkx as nx
        from cirq.contrib.qasm_import import circuit_from_qasm
        from qiskit import QuantumCircuit

        from compilation.compilers._rebase import to_basis

        ref = QuantumCircuit.from_qasm_str(qasm)
        # cirq's QASM importer names the i-th qubit of qreg q NamedQubit("q_i")
        logical = [
            cirq.NamedQubit(
                f"{ref.find_bit(q).registers[0][0].name}_{ref.find_bit(q).registers[0][1]}"
            )
            for q in ref.qubits
        ]
        circ = circuit_from_qasm(qasm)
        circ = cirq.Circuit(
            op for op in circ.all_operations() if not cirq.is_measurement(op)
        )
        gateset = cirq.CZTargetGateset()
        device = nx.Graph()
        device.add_nodes_from(cirq.LineQubit(i) for i in range(topology.num_qubits))
        device.add_edges_from(
            (cirq.LineQubit(a), cirq.LineQubit(b)) for a, b in topology.edges
        )

        t0 = time.perf_counter()
        circ = cirq.optimize_for_target_gateset(circ, gateset=gateset)
        routed, init_map, swap_map = cirq.RouteCQC(device).route_circuit(circ)
        routed = cirq.optimize_for_target_gateset(routed, gateset=gateset)
        seconds = time.perf_counter() - t0

        phys = QuantumCircuit(topology.num_qubits)
        for op in routed.all_operations():
            qs = [q.x for q in op.qubits]
            if isinstance(op.gate, cirq.GlobalPhaseGate):
                phys.global_phase += float(np.angle(op.gate.coefficient))
            elif len(qs) == 1:
                phys.unitary(cirq.unitary(op), qs)
            elif len(qs) == 2 and np.allclose(cirq.unitary(op), _CZ):
                # CZ may appear as cirq.CZ or as ControlledOperation(Z); decide by matrix
                phys.cz(*qs)
            else:
                raise RuntimeError(f"Cirq emitted an unexpected gate {op!r}")
        phys = to_basis(phys)

        # Logical qubits that take part in no gate are missing from init_map: place them on
        # physical qubits never touched by routing (identity)
        touched = {p.x for p in init_map.values()} | {p.x for p in swap_map}
        touched |= {q.x for op in routed.all_operations() for q in op.qubits}
        idle = iter(p for p in range(topology.num_qubits) if p not in touched)
        initial, final = [], []
        for q in logical:
            if q in init_map:
                p0 = init_map[q]
                initial.append(p0.x)
                final.append(swap_map.get(p0, p0).x)
            else:
                p = next(idle)
                initial.append(p)
                final.append(p)
        return CompileResult(phys, initial, final, seconds, {})
