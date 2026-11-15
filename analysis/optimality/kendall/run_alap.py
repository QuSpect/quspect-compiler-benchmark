"""Aligned DP with ALAP layering (against the ASAP layering used by quspect), n = 8 and 10.
QV instances with merged blocks (same pair in consecutive layers) have non-full layers, so the layering affects the aligned optimum."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aligned_dp import PermSpace, aligned_optimum  # noqa: E402
from qv_gen import blocks_from_qasm  # noqa: E402

HERE = Path(__file__).resolve().parent


def alap(L):
    blocks = [p for layer in L for p in layer]
    lvl, q = {}, {}
    for i in reversed(range(len(blocks))):
        a, b = blocks[i]
        v = max(q.get(a, -1), q.get(b, -1)) + 1
        lvl[i] = v
        q[a] = q[b] = v
    D = max(lvl.values()) + 1
    out = [[] for _ in range(D)]
    for i, p in enumerate(blocks):
        out[D - 1 - lvl[i]].append(p)
    return out


if __name__ == "__main__":
    with (HERE / "results" / "alap_dp.jsonl").open("w") as f:
        for n in (8, 10):
            sp = PermSpace(n)
            for s in range(5):
                L = blocks_from_qasm((HERE / "qasm" / f"qv_{n}_s{s}.qasm").read_text())
                r = {"n": n, "seed": s, "dp_asap": aligned_optimum(n, L, sp), "dp_alap": aligned_optimum(n, alap(L), sp)}
                f.write(json.dumps(r) + "\n")
