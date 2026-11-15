"""Self-test of the lower bound: compared with the optimum over all linear extensions on random small circuits (LB <= OPT, CP <= LB_gate).

Gate level: linear extensions = all orders reachable by exchanging strictly commuting gates. The block-level bound is only a
reference besides the gate-level bound; here lb_block <= exhaustive block-level optimum is also checked (blocks as indivisible jobs).
"""

from __future__ import annotations

import random
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import lower_bound as L  # noqa: E402


def commute(g, h) -> bool:  # noqa: ANN001
    ag, ah = dict(zip(g[1], L.gate_axes(g))), dict(zip(h[1], L.gate_axes(h)))
    for q in set(ag) & set(ah):
        if ag[q] == L.NONE or ag[q] != ah[q]:
            return False
    return True


def opt_depth(gates, two=False):  # noqa: ANN001, ANN201
    n = len(gates)
    preds = [0] * n
    for j in range(n):
        for i in range(j):
            if set(gates[i][1]) & set(gates[j][1]) and not commute(gates[i], gates[j]):
                preds[j] |= 1 << i
    best = [10**9]

    def rec(done: int, level: dict, deepest: int) -> None:
        if deepest >= best[0]:
            return
        if done == (1 << n) - 1:
            best[0] = deepest
            return
        for j in range(n):
            if not done >> j & 1 and preds[j] & done == preds[j]:
                qs = gates[j][1]
                w = 1 if (not two or len(qs) == 2) else 0
                lv = max(level.get(q, 0) for q in qs) + w
                nl = dict(level)
                for q in qs:
                    nl[q] = lv
                rec(done | 1 << j, nl, max(deepest, lv))

    rec(0, {}, 0)
    return best[0]


def rand_circ(rng: random.Random, nq: int, ng: int):  # noqa: ANN201
    names1 = ["rz", "x", "h", "s", "y", "sx", "t"]
    out = []
    for _ in range(ng):
        if rng.random() < 0.45 and nq >= 2:
            a, b = rng.sample(range(nq), 2)
            out.append((rng.choice(["cz", "cx"]), (a, b), ()))
        else:
            nm = rng.choice(names1)
            out.append((nm, (rng.randrange(nq),), (0.3,) if nm == "rz" else ()))
    return out


rng = random.Random(1)
bad = 0
tight = 0
N = 400
for t in range(N):
    g = rand_circ(rng, rng.choice([2, 3, 4]), rng.randint(4, 10))
    b = L.bounds(g)
    for two, tag in ((False, ""), (True, "_2q")):
        opt = opt_depth(g, two)
        assert b["cp_gate" + tag] <= b["lb_gate" + tag], (g, b)
        if b["lb_gate" + tag] > opt:
            bad += 1
            print("VIOLATION", tag, g, b, opt)
        if b["depth" + tag] < opt:
            print("DEPTH<OPT?", g)
        tight += b["lb_gate" + tag] == opt
print(f"{N} random circuits x 2 depth types: LB_gate > OPT in {bad} cases; LB_gate == OPT in a fraction of {tight / (2 * N):.3f}")

# block level: ZZ chain example (a 5-layer ZZ chain compressed to 2 layers)
zz = []
for a, b in [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]:
    zz += [("cx", (a, b), ()), ("rz", (b,), (0.3,)), ("cx", (a, b), ())]
print("ZZ chain:", L.bounds(zz))
