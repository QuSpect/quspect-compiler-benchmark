"""Adapter for Qiskit 2.6.1: ``qiskit.transpile`` at a given optimization level."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from compilation.compilers.base import CompileResult
from compilation.config import BASIS_GATES

if TYPE_CHECKING:
    from compilation.topologies import Topology


class QiskitCompiler:
    def __init__(self, optimization_level: int) -> None:
        self.level = optimization_level
        self.name = f"qiskit_O{optimization_level}"

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from qiskit import QuantumCircuit, transpile
        from qiskit.transpiler import CouplingMap

        qc = QuantumCircuit.from_qasm_str(qasm)
        directed = [list(e) for e in topology.edges] + [
            [b, a] for a, b in topology.edges
        ]
        t0 = time.perf_counter()
        out = transpile(
            qc,
            basis_gates=list(BASIS_GATES),
            coupling_map=CouplingMap(directed),
            optimization_level=self.level,
            seed_transpiler=seed,
        )
        seconds = time.perf_counter() - t0

        n = qc.num_qubits
        layout = out.layout
        initial = layout.initial_index_layout()[:n]
        final = layout.final_index_layout(filter_ancillas=True)
        return CompileResult(out, list(initial), list(final), seconds, {})
