"""Reference values of the aligned scheduling model: global DP optimum (n <= 10), per-layer greedy (n <= 10),
midpoint odd-even baseline (all n), full swap-network upper bound, asynchronous optimum (n <= 6; n = 8 with a state limit).

Usage: python analysis/optimality/kendall/run_models.py   (serial; the DP for n = 10 needs about 1.3 GB)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aligned_dp import PermSpace, aligned_optimum, greedy_per_layer, midpoint_baseline  # noqa: E402
from async_exact import async_optimum  # noqa: E402
from instances import HERE, instances  # noqa: E402
from qv_gen import blocks_from_qasm  # noqa: E402

OUT = HERE / "results" / "models.jsonl"


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    done = set()
    if OUT.exists():
        done = {(r["n"], r["seed"]) for r in map(json.loads, OUT.read_text().splitlines())}
    spaces: dict[int, PermSpace] = {}
    with OUT.open("a") as f:
        for n, s, p in instances():
            if (n, s) in done:
                continue
            layers = blocks_from_qasm(p.read_text())
            row = {
                "n": n,
                "seed": s,
                "blocks": sum(map(len, layers)),
                "layers": len(layers),
                "midpoint": midpoint_baseline(n, layers),
                "network_ub": (len(layers) - 1) * n * (n - 1) // 2,
            }
            if n <= 10:
                if n not in spaces:
                    spaces.clear()
                    spaces[n] = PermSpace(n)
                t = time.time()
                row["dp_opt"] = aligned_optimum(n, layers, spaces[n])
                row["dp_seconds"] = round(time.time() - t, 1)
                row["greedy"] = greedy_per_layer(n, layers, spaces[n])
            if n <= 8:
                t = time.time()
                cap = 30_000_000 if n <= 6 else 8_000_000
                row["async_opt"] = async_optimum(n, layers, max_states=cap)
                row["async_seconds"] = round(time.time() - t, 1)
            f.write(json.dumps(row) + "\n")
            f.flush()
            print(row, flush=True)


if __name__ == "__main__":
    main()
