"""Dense state-vector check with random entangled inputs, for cases that QCEC reports as not_equivalent.

Stronger than random product states: a Gaussian random state samples the whole 2^n-dimensional logical space, so
1-F approximates the average deviation of the whole unitary.

Usage (QCEC environment)::  python analysis/verification/dense_random_check.py <case.json.gz> [trials]
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qcec_verify import build_circuits, load_case  # noqa: E402

from qiskit.quantum_info import Statevector  # noqa: E402

case = load_case(Path(sys.argv[1]))
trials = int(sys.argv[2]) if len(sys.argv) > 2 else 3
ideal, comp, n = build_circuits(case)
m = ideal.num_qubits
rng = np.random.default_rng(2026)
worst = 1.0
for t in range(trials):
    # Gaussian random state on the logical qubits (x) work qubits in |0> (qiskit little-endian: work qubits are the high bits)
    v = rng.normal(size=2**n) + 1j * rng.normal(size=2**n)
    v /= np.linalg.norm(v)
    full = np.zeros(2**m, dtype=complex)
    full[: 2**n] = v
    a = Statevector(full).evolve(ideal).data
    b = Statevector(full).evolve(comp).data
    f = abs(np.vdot(a, b)) ** 2
    worst = min(worst, f)
    print(f"trial {t}: 1-F = {1 - f:.3e}", flush=True)
print(f"{case['key']}: m={m} n={n} worst 1-F = {1 - worst:.3e}")
