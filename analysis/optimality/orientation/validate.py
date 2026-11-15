"""Check that the exact chain DP of model.py and quspect's C++ kernel give the same energy for fixed orientations.

For several random orientations x per instance, the CX gates with x=1 are flipped explicitly with ``_reverse_cx``
and the kernel is called with iterations=0 (initial_energy, beam=4 and beam=4096); compared with the unpruned Python DP.
"""
import pickle, random, sys
from pathlib import Path
import numpy as np
from model import extract, kernel, energy_exact, native_for
from quspect.transpiler._gauge import _reverse_cx

paths = sys.argv[1:]
rng = random.Random(0)
bad = 0; tot = 0; diff4 = 0
for p in paths:
    for inst in pickle.load(open(p, "rb")):
        c = inst["circuit"]; prob = extract(c); nat = native_for(inst["one_qubit"])
        if prob is None or prob.num_gates == 0: continue
        for t in range(4):
            x = [rng.randint(0, 1) if t else 0 for _ in range(prob.num_gates)]
            rc = _reverse_cx(c, {prob.cx_instr[g] for g, f in enumerate(x) if f})
            pr = extract(rc)
            e4 = kernel(pr, nat, beam=4, iterations=0)[2]
            eb = kernel(pr, nat, beam=4096, iterations=0)[2]
            ex = energy_exact(prob, nat, x, {})
            exr = energy_exact(pr, nat, [0]*pr.num_gates, {})
            tot += 1
            if not (abs(eb - ex) < 1e-9 and abs(exr-ex) < 1e-9): bad += 1; print("MISMATCH", Path(p).name, prob.num_gates, e4, eb, ex, exr)
            if e4 != eb: diff4 += 1
print("checked", tot, "mismatch", bad, "beam4!=exact", diff4)
