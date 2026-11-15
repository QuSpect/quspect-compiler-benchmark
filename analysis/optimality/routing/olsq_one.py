"""Run OLSQ2 (transition-based mode, objective = SWAP count) on one routing DAG.

Usage: python olsq_one.py <OLSQ2 source directory> <dag.json>   (environment with z3-solver and OLSQ2's dependencies)
OLSQ2 source: https://github.com/WanHsuanLin/OLSQ2 (commit 2b83601, BSD-3-Clause); not distributed with this package.
The last output line is JSON: {"seconds": ..., "depth": ...}; the SWAP count is the last "result- additional SWAP count" on stdout.
Timeouts are handled by the caller, which then takes the best upper bound from intermediate_result_swap_count_*.qasm.
"""

import json
import sys
import time

sys.path.insert(0, sys.argv[1])
# OLSQ2 imports run_sabre at module level only for use_sabre (it needs the Unroller of old qiskit); stubbed, no SABRE bound is used.
import types  # noqa: E402

_stub = types.ModuleType("olsq.run_h_compiler")
_stub.run_sabre = lambda gates, edges, nphys: (len(gates), len(gates))  # only used for the growth of the depth limit
sys.modules["olsq.run_h_compiler"] = _stub
from olsq import OLSQ  # noqa: E402
from olsq.device import qcdevice  # noqa: E402

d = json.load(open(sys.argv[2]))
mode = sys.argv[3] if len(sys.argv) > 3 else "transition"
solver = OLSQ(True, mode, 1)
solver.setdevice(
    qcdevice(name="dev", nqubits=d["num_physical"], connection=[tuple(e) for e in d["edges"]], swap_duration=3)
)
gates = tuple(tuple(g) for g in d["gates"])
solver.setprogram((d["num_logical"], gates, tuple("cx" for _ in gates)), input_mode="IR")
solver.setdependency([tuple(x) for x in d["deps"]])
t0 = time.time()
res = solver.solve(False, output_mode="IR")
# in IR mode OLSQ2 returns the depth as objective_value (a bug in its source); the caller parses the SWAP
# count from the last line "result- additional SWAP count = N."
print(json.dumps({"seconds": time.time() - t0, "depth": res[0]}))
