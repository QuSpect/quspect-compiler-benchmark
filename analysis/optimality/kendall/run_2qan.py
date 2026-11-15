"""2QAN (py2qan 0.0.3, QuRouter) applied layer by layer to QV: the blocks of a layer act on disjoint qubits and commute,
as 2QAN requires; layers do not commute, so it is called per layer with the final mapping of one layer as the initial mapping of the next.
Paid SWAPs = swap_count - dswap_count of 2QAN (dressed SWAPs merge with gates of the layer and are free).
The initial mapping of the first layer is that of the midpoint baseline (blocks adjacent, zero SWAPs).

Environment: a separate one with Python 3.10, qiskit-terra 0.20.2 and py2qan 0.0.3 (https://github.com/lllingoo/2QAN, Apache-2.0,
not bundled); tweedledum has no arm64 wheel and was replaced by a stub module that is never called.
"""
import json
import sys
from pathlib import Path

import numpy as np
from py2qan import QuRouter

HERE = Path(__file__).resolve().parent


def layer_qasm(n, layer):
    s = f'OPENQASM 2.0;\ninclude "qelib1.inc";\nqreg q[{n}];\n'
    for a, b in layer:
        s += f"rzz(0.5) q[{a}],q[{b}];\n"
    return s


def first_map(n, layer):
    arr, used = [], set()
    for a, b in layer:
        arr += [a, b]
        used |= {a, b}
    arr += [q for q in range(n) if q not in used]
    return {q: i for i, q in enumerate(arr)}  # logical -> physical


def run(n, layers, seed):
    np.random.seed(seed)
    cmap = [(i, i + 1) for i in range(n - 1)]
    vp = first_map(n, layers[0])
    paid = 0
    total = 0
    for layer in layers[1:]:
        r = QuRouter(layer_qasm(n, layer), dict(vp), coupling_map=cmap)
        r.router()
        r.scheduler()
        paid += r.swap_count - r.dswap_count
        total += r.swap_count
        if r.maps:
            vp = dict(r.maps[list(r.maps.keys())[-1]])
    return paid, total


def main():
    layers = json.loads((HERE / "results" / "layers.json").read_text())
    out = HERE / "results" / "twoqan.jsonl"
    with out.open("w") as f:
        for key, ls in layers.items():
            n, s = map(int, key.split("_"))
            ls = [[tuple(p) for p in layer] for layer in ls]
            best = None
            for rs in range(5):  # random tie-breaking in 2QAN: best of 5 random seeds
                paid, total = run(n, ls, rs)
                if best is None or paid < best[0]:
                    best = (paid, total)
            row = {"n": n, "seed": s, "twoqan_paid": best[0], "twoqan_swaps": best[1]}
            f.write(json.dumps(row) + "\n")
            f.flush()
            print(row, flush=True)


if __name__ == "__main__":
    sys.exit(main())
