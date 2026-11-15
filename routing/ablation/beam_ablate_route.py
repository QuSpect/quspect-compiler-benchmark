"""Drop-in replacement for the beam_route binary (ablation): calls the beam router of the quspect native
core with all parameters taken from the command line.

argv: width ext_depth gamma ext_weight exec_bonus layout_iters decay identity cap_ratio
- identity=1: ignore the SABRE starts and use the identity layout as the only start;
- cap_ratio>0: SWAP cap = cap_ratio x environment variable QS_SABRE_BEST (fewest SWAPs of quspect SABRE).
Switches (environment variables read by the C++ core; they exist only in a quspect build patched with
beam_ablation_switches.patch on commit a7ba770):
QS_BEAM_NO_DEDUP=1, QS_BEAM_NO_VALVE=1, QS_BEAM_COMMIT_DEPTH=k (rolling commit, Qiu-et-al. style).
On failure (-1 over the cap, -2 stalled) the SWAP count printed is negative and the event list is empty;
the replay check of the driver then marks the instance invalid.
"""
import os
import sys

from quspect._native_loader import load_core

core = load_core()
width, ext_depth = int(sys.argv[1]), int(sys.argv[2])
gamma, ext_w, bonus = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
iters, decay, identity, cap_ratio = int(sys.argv[6]), float(sys.argv[7]), sys.argv[8] == "1", float(sys.argv[9])
tok = sys.stdin.read().split()
it = iter(tok)
nl, npy = int(next(it)), int(next(it))
E = int(next(it)); edges = [(int(next(it)), int(next(it))) for _ in range(E)]
G = int(next(it)); blocks = [(int(next(it)), int(next(it))) for _ in range(G)]
S = int(next(it)); starts = [[int(next(it)) for _ in range(nl)] for _ in range(S)]
if identity:
    starts = [list(range(nl))]
adj = [[] for _ in range(npy)]
for a, b in edges:
    adj[a].append(b); adj[b].append(a)
full = []
for st in starts:
    used = set(st)
    full.append(st + [p for p in range(npy) if p not in used])
cap = int(cap_ratio * int(os.environ["QS_SABRE_BEST"])) if cap_ratio > 0 else 0
outs = core._route_beam_many(adj, blocks, full, [1 + 7919 * i for i in range(len(full))], width,
                             ext_depth, gamma, ext_w, bonus, iters, cap, decay)
ok = [o for o in outs if o[0] >= 0]
if not ok:
    print(min(o[0] for o in outs))  # -2 (stalled) takes precedence over -1 (over the cap)
    print(" ".join(map(str, range(nl))))
    print(0)
    print("")
else:
    swaps, layout, events = min(ok, key=lambda o: o[0])
    print(swaps)
    print(" ".join(map(str, layout[:nl])))
    print(len(events))
    print(" ".join(map(str, events)))
