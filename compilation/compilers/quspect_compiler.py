"""Adapter for quspect, the compiler under test (previous version: commit 8ec73d8; final version: v0.6.3).

Labels ``quspect_O0`` / ``quspect_O1`` / ``quspect_O3``; whichever quspect is importable
is the version that gets measured.

For quspect versions without a one-call ``transpile()``, the pipeline is assembled from the
passes of ``quspect.transpiler``:

    decompose to the basis -> SABRE layout/routing -> decompose again (SWAP -> CX -> H.CZ.H)
    -> OptimizePass (DAG optimization, O1 only) -> decompose again (optimization may emit u3)

If the version under test provides ``ConsolidateBlocksPass`` (KAK resynthesis of two-qubit
blocks), O1 uses instead:

    decompose -> consolidate -> SABRE -> decompose -> consolidate -> OptimizePass
    -> decompose -> consolidate -> decompose

O0 never optimizes and serves as the "decomposition + routing only" reference.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from compilation.compilers.base import CompileResult
from compilation.config import BASIS_GATES

if TYPE_CHECKING:
    from compilation.topologies import Topology


def _optimize_pass(cls):  # noqa: ANN001, ANN202
    """Build OptimizePass according to the quspect version under test: pass the target basis if it is basis-aware."""
    try:
        return cls(basis_gates=set(BASIS_GATES))
    except TypeError:  # older OptimizePass does not accept basis_gates
        return cls()


def _consolidate_pass(target):  # noqa: ANN001, ANN202
    """Return a ConsolidateBlocksPass instance if the version under test has one, else None."""
    try:
        from quspect.transpiler import ConsolidateBlocksPass
    except ImportError:
        return None
    return ConsolidateBlocksPass(target)


class QuspectCompiler:
    def __init__(self, *, optimize: bool = True, sabre_iters: int = 3) -> None:
        self.optimize = optimize
        self.sabre_iters = sabre_iters
        self.name = "quspect_O1" if optimize else "quspect_O0"

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        # If the version under test has transpile(), O1 uses its level 2 directly (the same as
        # the hand-assembled pipeline below, plus that version's later pipeline improvements
        # such as routing Toffoli gates as a whole)
        if self.optimize:
            try:
                from quspect.transpiler import transpile  # noqa: F401
            except ImportError:
                pass
            else:
                return QuspectTranspileCompiler(2).compile(qasm, topology, seed)

        from qiskit import QuantumCircuit

        from quspect.ir import QASM2Exporter, qasm2_loads
        from quspect.transpiler import SABRE, CompilationTarget
        from quspect.transpiler._passes import DecomposePass, OptimizePass

        circuit = qasm2_loads(qasm)
        target = CompilationTarget.from_coupling_map(
            topology.num_qubits, list(topology.edges), native_gates=set(BASIS_GATES)
        )
        decompose = DecomposePass(target)
        consolidate = _consolidate_pass(target) if self.optimize else None

        t0 = time.perf_counter()
        c = decompose.run(circuit)
        if consolidate is not None:
            c = consolidate.run(c)
        routed, pi0, pi_final = SABRE(target).solve(
            c, iter_num=self.sabre_iters, seed=seed
        )
        n_swaps = sum(1 for i in routed if i.is_gate and i.gate.name == "swap")
        c = decompose.run(routed)
        if consolidate is not None:
            c = consolidate.run(c)
        if self.optimize:
            c = _optimize_pass(OptimizePass).run(c)
            c = decompose.run(c)
        if consolidate is not None:
            c = decompose.run(consolidate.run(c))
        seconds = time.perf_counter() - t0

        # SABRE output is indexed by "wire": wire w stays on physical qubit pi0[w]
        phys = QuantumCircuit(topology.num_qubits)
        if c.instructions:  # QASM2Exporter refuses an empty (fully optimized away) circuit
            wire_qc = QuantumCircuit.from_qasm_str(QASM2Exporter().export(c))
            phys.compose(
                wire_qc, qubits=[pi0[w] for w in range(wire_qc.num_qubits)], inplace=True
            )
        return CompileResult(
            circuit=phys,
            initial_layout=list(pi0),
            final_layout=list(pi_final),
            seconds=seconds,
            extra={"swaps": n_swaps},
        )


class QuspectTranspileCompiler:
    """The single entry point ``quspect.transpiler.transpile`` (if the version under test has it).

    Level 2 is gate-for-gate identical to the pipeline of ``QuspectCompiler(optimize=True)``;
    level 3 additionally selects the best of several candidates (layout / routing chosen by
    the two-qubit gate count after consolidation).
    """

    def __init__(self, level: int) -> None:
        self.level = level
        self.name = f"quspect_O{level}"

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from qiskit import QuantumCircuit

        from quspect.ir import QASM2Exporter, qasm2_loads
        from quspect.transpiler import CompilationTarget

        try:
            from quspect.transpiler import transpile
        except ImportError as exc:
            raise NotImplementedError("the quspect version under test has no transpile()") from exc

        circuit = qasm2_loads(qasm)
        target = CompilationTarget.from_coupling_map(
            topology.num_qubits, list(topology.edges), native_gates=set(BASIS_GATES)
        )
        t0 = time.perf_counter()
        res = transpile(circuit, target, optimization_level=self.level, seed=seed)
        seconds = time.perf_counter() - t0

        # res.circuit is already indexed by physical qubit
        phys = QuantumCircuit(topology.num_qubits)
        if res.circuit.instructions:
            qc = QuantumCircuit.from_qasm_str(QASM2Exporter().export(res.circuit))
            phys.compose(qc, qubits=list(range(qc.num_qubits)), inplace=True)
        return CompileResult(
            circuit=phys,
            initial_layout=list(res.initial_layout),
            final_layout=list(res.final_layout),
            seconds=seconds,
            extra={"swaps": res.stats.num_swaps},
        )
