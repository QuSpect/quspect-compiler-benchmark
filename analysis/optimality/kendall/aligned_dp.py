"""Exact global optimum of the aligned scheduling model (DP over layers), per-layer greedy and naive odd-even baselines.

Model: on a line, the blocks of a layer (SU(4) on one pair) need adjacent qubits when executed; a SWAP on the same
pair right after the block is free (absorbed by the SU(4)), every other SWAP is paid (3 CZ). The minimum number of
paid SWAPs between layers is the distance in the Cayley graph of adjacent transpositions (bubble-sort graph). Per layer:
    D_l(p') = min_p D_{l-1}(p) + d(p, p'),  p' valid for layer l (blocks adjacent),
followed by the closure under the free flips of the blocks of layer l. Free initial layout (D_0 = 0), free final layout.
All n! arrangements are enumerated, feasible for n <= 10.
"""
from __future__ import annotations

import itertools
import math

import numpy as np

INF = np.int32(1 << 29)


class PermSpace:
    def __init__(self, n: int) -> None:
        self.n = n
        perms = np.array(list(itertools.permutations(range(n))), dtype=np.int8)
        self.perms = perms  # perms[r, pos] = qubit (lexicographic order, rank = row index)
        self.N = len(perms)
        self.fact = np.array([math.factorial(n - 1 - i) for i in range(n)], dtype=np.int64)
        # neighbours by adjacent transpositions
        self.nbr = np.empty((n - 1, self.N), dtype=np.int32)
        for i in range(n - 1):
            q = perms.copy()
            q[:, [i, i + 1]] = q[:, [i + 1, i]]
            self.nbr[i] = self.rank(q)
        self.pos = np.argsort(perms, axis=1).astype(np.int8)  # pos[r, qubit]

    def rank(self, q: np.ndarray) -> np.ndarray:
        n = self.n
        q = q.astype(np.int64)
        r = np.zeros(len(q), dtype=np.int64)
        for i in range(n):
            smaller = (q[:, i + 1:] < q[:, i : i + 1]).sum(axis=1)
            r += smaller * self.fact[i]
        return r.astype(np.int32)

    def valid(self, layer: list[tuple[int, int]]) -> np.ndarray:
        m = np.ones(self.N, dtype=bool)
        for a, b in layer:
            m &= np.abs(self.pos[:, a].astype(np.int16) - self.pos[:, b]) == 1
        return m

    def flip_index(self, a: int, b: int) -> np.ndarray:
        """Index of the arrangement after exchanging the positions of qubits a and b (for all arrangements)."""
        q = self.perms.copy()
        pa = self.pos[:, a]
        pb = self.pos[:, b]
        idx = np.arange(self.N)
        q[idx, pa] = b
        q[idx, pb] = a
        return self.rank(q)

    def transform(self, D: np.ndarray) -> np.ndarray:
        """Min-plus distance transform on unit edges (relax until a fixed point)."""
        D = D.copy()
        while True:
            best = D.copy()
            for i in range(self.n - 1):
                np.minimum(best, D[self.nbr[i]] + 1, out=best)
            if np.array_equal(best, D):
                return D
            D = best


class _Flips:
    """Flip index tables computed on demand with a small cache (storing all of them for n=10 needs too much memory)."""

    def __init__(self, space: PermSpace, keep: int = 16) -> None:
        self.space, self.keep, self.cache = space, keep, {}

    def __getitem__(self, p):
        if p not in self.cache:
            if len(self.cache) >= self.keep:
                self.cache.pop(next(iter(self.cache)))
            self.cache[p] = self.space.flip_index(*p)
        return self.cache[p]


def _closure(space: PermSpace, D: np.ndarray, layer, flips) -> np.ndarray:
    for a, b in layer:
        fi = flips[(a, b)]
        D = np.minimum(D, D[fi])
    return D


def aligned_optimum(n: int, layers: list[list[tuple[int, int]]], space: PermSpace | None = None) -> int:
    space = space or PermSpace(n)
    flips = _Flips(space)
    D = np.where(space.valid(layers[0]), 0, INF).astype(np.int32)
    D = _closure(space, D, layers[0], flips)
    for layer in layers[1:]:
        D = space.transform(D)
        D = np.where(space.valid(layer), D, INF).astype(np.int32)
        D = _closure(space, D, layer, flips)
    return int(D.min())


def greedy_per_layer(n: int, layers, space: PermSpace | None = None) -> int:
    """Per-layer greedy: from the current (unique) arrangement take the valid arrangement with the fewest paid SWAPs
    (exact), ties broken by the smallest index; the first layer takes the valid arrangement with the smallest index."""
    space = space or PermSpace(n)
    flips = _Flips(space)
    v0 = space.valid(layers[0])
    cur_D = np.where(v0, 0, INF).astype(np.int32)
    cur_D = _closure(space, cur_D, layers[0], flips)
    # current set = the smallest valid arrangement of the first layer and its free flips
    start = int(np.flatnonzero(v0)[0])
    total = 0
    S = np.full(space.N, INF, dtype=np.int32)
    S[start] = 0
    S = _closure(space, S, layers[0], flips)
    for layer in layers[1:]:
        D = space.transform(S)
        v = space.valid(layer)
        Dv = np.where(v, D, INF)
        best = int(Dv.min())
        total += best
        pick = int(np.flatnonzero(Dv == best)[0])
        S = np.full(space.N, INF, dtype=np.int32)
        S[pick] = 0
        S = _closure(space, S, layer, flips)
    return total


# ---------------------------------------------------------------- baselines for any n
def layer_cost(prev_arr: list[int], new_arr: list[int], prev_layer, new_layer) -> int:
    """Formula of the paper: number of qubit pairs, not both in one block, whose order differs."""
    same = set()
    for a, b in list(prev_layer) + list(new_layer):
        same.add((a, b))
        same.add((b, a))
    pp = {q: i for i, q in enumerate(prev_arr)}
    np_ = {q: i for i, q in enumerate(new_arr)}
    qs = list(prev_arr)
    c = 0
    for i in range(len(qs)):
        for j in range(i + 1, len(qs)):
            u, v = qs[i], qs[j]
            if (u, v) in same:
                continue
            if (pp[u] - pp[v]) * (np_[u] - np_[v]) < 0:
                c += 1
    return c


def midpoint_baseline(n: int, layers) -> int:
    """Naive swap network: each layer sorts the blocks by the midpoint of their two current positions (idle qubits
    keep their position as key), keeping the order inside a block, by odd-even transposition sort (paid SWAPs = inversions)."""
    arr = list(range(n))
    # first layer: arrange the qubits by index so that blocks are adjacent
    arr = _target(arr, layers[0])
    total = 0
    for prev, layer in zip(layers, layers[1:]):
        new = _target(arr, layer)
        total += layer_cost(arr, new, prev, layer)
        arr = new
    return total


def _target(arr: list[int], layer) -> list[int]:
    pos = {q: i for i, q in enumerate(arr)}
    in_block = set()
    units = []
    for a, b in layer:
        in_block |= {a, b}
        first, second = (a, b) if pos[a] < pos[b] else (b, a)
        units.append(((pos[a] + pos[b]) / 2, [first, second]))
    for q in arr:
        if q not in in_block:
            units.append((float(pos[q]), [q]))
    units.sort(key=lambda u: u[0])
    return [q for _, qs in units for q in qs]
