"""Compile with the three compilers (quspect O3 / Qiskit O3 / tket O2) to the coupling graphs of the QZ01 chip.

The compiler adapters of ``compilation/compilers`` and the metrics and equivalence check of
``compilation/metrics`` are reused directly, so the conventions are those of the compilation
benchmark:

- target gate set ``{cz, h, rz, s, sdg, t, tdg, x, y, z}`` (the benchmark's default ``cz`` gate set;
  CZ is the native two-qubit gate of QZ01);
- every compiler receives the coupling graph of the whole chip (no noise information) and chooses
  its own subset of physical qubits;
- before a circuit is run, adjacent single-qubit gates in each compiler's output are merged into one
  ``su2`` (the chip's native arbitrary single-qubit gate; a virtual ``rz`` when diagonal) with the
  same rule for all three compilers, see :mod:`hardware.lq_convert`.
"""

from __future__ import annotations

from dataclasses import dataclass

from compilation.compilers import REGISTRY
from compilation.metrics import check_basis, check_coupling, check_equivalence, quality_metrics
from compilation.topologies import Topology, _norm

COMPILERS = {
    "quspect_O3": "quspect_O3",
    "qiskit_O3": "qiskit_O3",
    "tket_O2": "tket_O2",
}


def topology_from_edges(name: str, n: int, edges) -> Topology:
    return Topology(name, "device", n, _norm(list(edges)))


@dataclass
class Compiled:
    compiler: str
    result: object  # CompileResult
    metrics: dict
    equiv_fidelity: float | None
    bad_basis: list
    bad_coupling: int


def compile_all(qasm: str, topo: Topology, *, seed: int = 0, compilers=None, check=True):
    out = {}
    for name in compilers or COMPILERS:
        comp = REGISTRY[COMPILERS.get(name, name)]()
        res = comp.compile(qasm, topo, seed)
        m = quality_metrics(res.circuit)
        m["seconds"] = res.seconds
        fid = check_equivalence(qasm, res, topo) if check else None
        out[name] = Compiled(
            name, res, m, fid, check_basis(res.circuit), check_coupling(res.circuit, topo)
        )
    return out
