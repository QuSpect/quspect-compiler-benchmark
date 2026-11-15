"""True optimum of non-aligned (asynchronous) routing for very small n: 0-1 BFS over (arrangement, executed blocks, dirty qubits).

Same model: a block needs adjacent qubits; a SWAP on the same pair is free after the block while neither qubit
has taken part in another operation; every other SWAP costs 1. Free initial layout. Used to test that aligned scheduling loses nothing.
"""
from __future__ import annotations

from collections import deque


def async_optimum(n: int, layers, max_states: int = 30_000_000) -> int | None:
    blocks = [p for layer in layers for p in layer]
    # block sequence on every qubit -> predecessors
    last: dict[int, int] = {}
    preds = []
    for k, (a, b) in enumerate(blocks):
        preds.append(tuple(sorted({last[q] for q in (a, b) if q in last})))
        last[a] = last[b] = k
    nb = len(blocks)
    full = (1 << nb) - 1
    pmask = [sum(1 << p for p in ps) for ps in preds]

    def last_block(done: int, q: int) -> int:
        lb = -1
        for k, (a, b) in enumerate(blocks):
            if (done >> k) & 1 and q in (a, b):
                lb = k
        return lb

    import itertools

    dist: dict = {}
    dq: deque = deque()
    for perm in itertools.permutations(range(n)):
        s = (perm, 0, 0)
        dist[s] = 0
        dq.append((0, s))
    lb_cache: dict = {}
    while dq:
        d, s = dq.popleft()
        if dist.get(s, 1 << 30) < d:
            continue
        perm, done, dirty = s
        if done == full:
            return d
        if len(dist) > max_states:
            return None
        pos = {q: i for i, q in enumerate(perm)}
        # execute the executable blocks (cost 0)
        for k in range(nb):
            if (done >> k) & 1 or (pmask[k] & done) != pmask[k]:
                continue
            a, b = blocks[k]
            if abs(pos[a] - pos[b]) != 1:
                continue
            ns = (perm, done | (1 << k), dirty & ~((1 << a) | (1 << b)))
            if dist.get(ns, 1 << 30) > d:
                dist[ns] = d
                dq.appendleft((d, ns))
        # SWAP
        key = done
        if key not in lb_cache:
            lb_cache[key] = [last_block(done, q) for q in range(n)]
        lbq = lb_cache[key]
        for i in range(n - 1):
            u, v = perm[i], perm[i + 1]
            p2 = list(perm)
            p2[i], p2[i + 1] = v, u
            p2 = tuple(p2)
            free = (
                not (dirty >> u) & 1
                and not (dirty >> v) & 1
                and lbq[u] >= 0
                and lbq[u] == lbq[v]
            )
            if free:
                ns = (p2, done, dirty)
                if dist.get(ns, 1 << 30) > d:
                    dist[ns] = d
                    dq.appendleft((d, ns))
            else:
                ns = (p2, done, dirty | (1 << u) | (1 << v))
                if dist.get(ns, 1 << 30) > d + 1:
                    dist[ns] = d + 1
                    dq.append((d + 1, ns))
    return None
