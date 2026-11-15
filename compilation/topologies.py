"""Target topologies (coupling graphs).

A few typical topologies cover the range from sparse to fully connected.
The device size is the smallest instance of the family that fits the circuit.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Topology:
    name: str  # e.g. "grid_3x3"
    kind: str  # line / ring / grid / heavy_hex / full
    num_qubits: int
    edges: tuple[tuple[int, int], ...]  # undirected edges, a < b

    def edge_set(self) -> set[tuple[int, int]]:
        return set(self.edges)


def _norm(edges: list[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted({(min(a, b), max(a, b)) for a, b in edges if a != b}))


def line(n: int) -> Topology:
    return Topology(f"line_{n}", "line", n, _norm([(i, i + 1) for i in range(n - 1)]))


def ring(n: int) -> Topology:
    return Topology(f"ring_{n}", "ring", n, _norm([(i, (i + 1) % n) for i in range(n)]))


def grid(n: int) -> Topology:
    rows = max(1, math.isqrt(n))
    cols = math.ceil(n / rows)
    edges = []
    for r in range(rows):
        for c in range(cols):
            q = r * cols + c
            if c + 1 < cols:
                edges.append((q, q + 1))
            if r + 1 < rows:
                edges.append((q, q + cols))
    return Topology(f"grid_{rows}x{cols}", "grid", rows * cols, _norm(edges))


def heavy_hex(n: int) -> Topology:
    """IBM heavy-hex lattice: the smallest odd distance with at least n qubits."""
    from qiskit.transpiler import CouplingMap

    d = 3
    while True:
        cmap = CouplingMap.from_heavy_hex(d)
        if cmap.size() >= n:
            break
        d += 2
    return Topology(
        f"heavy_hex_d{d}", "heavy_hex", cmap.size(), _norm(list(cmap.get_edges()))
    )


def full(n: int) -> Topology:
    """Fully connected: no routing needed; measures decomposition + optimisation only and serves
    as the baseline for the routing overhead."""
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    return Topology(f"full_{n}", "full", n, _norm(edges))


BUILDERS: dict[str, Callable[[int], Topology]] = {
    "line": line,
    "ring": ring,
    "grid": grid,
    "heavy_hex": heavy_hex,
    "full": full,
}


def build(kind: str, n: int) -> Topology:
    return BUILDERS[kind](n)
