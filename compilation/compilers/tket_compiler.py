"""Adapter for pytket 2.18.5 (TKET): pass sequences modelled on pytket-qiskit's default pass.

There is no device backend, so the sequences are assembled after
``default_compilation_pass`` of pytket-qiskit:

- O1: SynthesiseTket -> mapping/routing -> SynthesiseTket -> rebase
- O2: FullPeepholeOptimise -> mapping/routing -> KAK + CliffordSimp + SynthesiseTket -> rebase
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from compilation.compilers.base import CompileResult

if TYPE_CHECKING:
    from compilation.topologies import Topology


class TketCompiler:
    def __init__(self, level: int) -> None:
        self.level = level
        self.name = f"tket_O{level}"

    def _pass(self, topology: Topology):  # noqa: ANN202
        from pytket.architecture import Architecture
        from pytket.circuit import OpType
        from pytket.passes import (
            AutoRebase,
            CliffordSimp,
            DecomposeBoxes,
            DefaultMappingPass,
            FullPeepholeOptimise,
            KAKDecomposition,
            RemoveRedundancies,
            SequencePass,
            SynthesiseTket,
        )

        from compilation.config import BASIS_GATES

        tk_names = {
            "cz": OpType.CZ,
            "cx": OpType.CX,
            "h": OpType.H,
            "rz": OpType.Rz,
            "s": OpType.S,
            "sdg": OpType.Sdg,
            "t": OpType.T,
            "tdg": OpType.Tdg,
            "x": OpType.X,
            "sx": OpType.SX,
            "y": OpType.Y,
            "z": OpType.Z,
        }
        basis = {tk_names[g] for g in BASIS_GATES}
        arch = Architecture([list(e) for e in topology.edges])
        if self.level == 1:
            passes = [
                DecomposeBoxes(),
                SynthesiseTket(),
                DefaultMappingPass(arch),
                SynthesiseTket(),
            ]
        else:
            passes = [
                DecomposeBoxes(),
                FullPeepholeOptimise(),
                DefaultMappingPass(arch),
                KAKDecomposition(allow_swaps=False),
                CliffordSimp(allow_swaps=False),
                SynthesiseTket(),
            ]
        passes += [AutoRebase(basis), RemoveRedundancies()]
        return SequencePass(passes)

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from pytket.predicates import CompilationUnit
        from pytket.qasm import circuit_from_qasm_str, circuit_to_qasm_str
        from qiskit import QuantumCircuit

        circ = circuit_from_qasm_str(qasm)
        logical = list(circ.qubits)
        cu = CompilationUnit(circ)
        t0 = time.perf_counter()
        self._pass(topology).apply(cu)
        seconds = time.perf_counter() - t0
        out = cu.circuit

        # the tket output register is node[i], where i is the physical qubit index
        tk_qc = QuantumCircuit.from_qasm_str(circuit_to_qasm_str(out))
        phys = QuantumCircuit(topology.num_qubits)
        phys.compose(tk_qc, qubits=list(range(tk_qc.num_qubits)), inplace=True)

        # FullPeepholeOptimise absorbs SWAPs into an implicit permutation that final_map does
        # not include, so it has to be composed in (replace_implicit_wire_swaps cannot be
        # used: it inserts SWAPs that violate the connectivity).
        # implicit_qubit_permutation() is given in the direction "output wire -> input wire"
        # and must be inverted before composing; for an involution (e.g. the reversal at the
        # end of a QFT) both directions coincide, otherwise the wrong direction gives a wrong
        # result.
        perm = out.implicit_qubit_permutation()
        inv_perm = {v: k for k, v in perm.items()}
        initial = [cu.initial_map[q].index[0] for q in logical]
        final = [inv_perm[cu.final_map[q]].index[0] for q in logical]
        return CompileResult(phys, initial, final, seconds, {})
