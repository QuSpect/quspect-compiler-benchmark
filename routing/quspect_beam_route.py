"""Drop-in replacement for the beam_route binary: same stdin / stdout format, but it calls the beam router
of the quspect native core (_route_beam_many, quspect commit a7ba770 or later) with the default parameters
of quspect.transpiler._beam_route and without a SWAP cap.

Usage: run_beam.py --router quspect_beam_route.py   (with quspect importable, e.g. PYTHONPATH=$QUSPECT_PATH)
"""
import sys

from quspect._native_loader import load_core
from quspect.transpiler import _beam_route as br
core = load_core()
tok = sys.stdin.read().split()
it = iter(tok)
nl, npy = int(next(it)), int(next(it))
E = int(next(it)); edges = [(int(next(it)), int(next(it))) for _ in range(E)]
G = int(next(it)); blocks = [(int(next(it)), int(next(it))) for _ in range(G)]
S = int(next(it)); starts = [[int(next(it)) for _ in range(nl)] for _ in range(S)]
adj = [[] for _ in range(npy)]
for a, b in edges:
    adj[a].append(b); adj[b].append(a)
full = []
for st in starts:
    used = set(st)
    full.append(st + [p for p in range(npy) if p not in used])
outs = core._route_beam_many(adj, blocks, full, [1 + 7919 * i for i in range(S)], br.BEAM_WIDTH,
                             br.BEAM_EXT_DEPTH, br.BEAM_GAMMA, br.BEAM_EXT_WEIGHT, br.BEAM_EXEC_BONUS,
                             br.BEAM_LAYOUT_ITERS, 0, br.BEAM_DECAY)
swaps, layout, events = min(outs, key=lambda o: o[0])
print(swaps)
print(" ".join(map(str, layout[:nl])))
print(len(events))
print(" ".join(map(str, events)))
