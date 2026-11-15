"""Consistency check: exact MILP depth against the optimum over all linear extensions (random small circuits)."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import exact_opt as E  # noqa: E402
import selftest as S  # importing runs the lower-bound self-test once

rng = random.Random(7)
bad = 0
for _ in range(150):
    g = S.rand_circ(rng, rng.choice([2, 3, 4]), rng.randint(4, 10))
    for two in (False, True):
        best, dual, status, _ = E.solve(g, two, 30)
        opt = S.opt_depth(g, two)
        if best != opt:
            bad += 1
            print("MISMATCH", two, g, best, opt, status)
print("MILP vs exhaustive, mismatches:", bad)
