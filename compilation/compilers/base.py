"""Common interface of the compiler adapters (``Compiler`` protocol and ``CompileResult``)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

    from compilation.topologies import Topology


@dataclass
class CompileResult:
    """Compiler output, converted to a qiskit circuit so that one code path computes all metrics.

    Attributes:
        circuit: physical circuit; number of qubits = number of qubits of the topology,
            index = physical qubit index.
        initial_layout: ``initial_layout[logical qubit] = initial physical qubit``.
        final_layout: ``final_layout[logical qubit] = physical qubit at the end``.
        seconds: compile time (excluding format conversion).
        extra: compiler-specific information (e.g. the number of SWAPs inserted by quspect).
    """

    circuit: QuantumCircuit
    initial_layout: list[int]
    final_layout: list[int]
    seconds: float
    extra: dict[str, object]


class Compiler(Protocol):
    name: str

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult: ...
