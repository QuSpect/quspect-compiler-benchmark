"""Further test that aligned scheduling loses nothing: 30 QV instances with n = 6 (seeds 100-129), asynchronous optimum against the aligned DP optimum."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aligned_dp import PermSpace, aligned_optimum  # noqa: E402
from async_exact import async_optimum  # noqa: E402
from qv_gen import blocks_from_qasm, qv_qasm  # noqa: E402

HERE = Path(__file__).resolve().parent
sp = PermSpace(6)
with (HERE / "results" / "async_check.jsonl").open("w") as f:
    for s in range(100, 130):
        L = blocks_from_qasm(qv_qasm(6, s))
        row = {"n": 6, "seed": s, "blocks": sum(map(len, L)), "dp_opt": aligned_optimum(6, L, sp), "async_opt": async_optimum(6, L)}
        f.write(json.dumps(row) + "\n")
        print(row, flush=True)
