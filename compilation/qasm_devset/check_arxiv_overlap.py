"""Compare unitaries with the arXiv evaluation set up to qubit permutation and global phase (<= 9 qubits;
spectra first, then all permutations).

Usage (repository root): PYTHONPATH=. python compilation/qasm_devset/check_arxiv_overlap.py
Result when the development set was frozen (all 136 files present): 57 pairs with equal spectrum (mostly
permutation matrices), 0 pairs equivalent under permutation.
"""
import itertools, numpy as np
from pathlib import Path
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from compilation.circuits import normalize_qasm
def load(p):
    qc = QuantumCircuit.from_qasm_str(normalize_qasm(Path(p).read_text()))
    return qc.num_qubits, (Operator(qc).data if qc.num_qubits <= 9 else None)
A = {p.stem: load(p) for p in Path("compilation/qasm_arxiv").glob("*.qasm")}
if not A:
    raise SystemExit("compilation/qasm_arxiv is empty: run `python -m compilation.qasm_arxiv.fetch` first")
D = {p.stem: load(p) for p in Path("compilation/qasm_devset").glob("*.qasm")}
def spec_match(a, b):
    ea, eb = np.linalg.eigvals(a), np.linalg.eigvals(b)
    for ph in ea[0] / eb:
        bb = eb * ph
        if all(np.min(np.abs(bb - x)) < 1e-6 for x in ea): return True
    return False
def perm_equal(Ua, Ub, n):
    N = 1 << n; idx = np.arange(N)
    k = np.unravel_index(np.argmax(np.abs(Ua)), Ua.shape)
    for perm in itertools.permutations(range(n)):
        m = np.zeros(N, dtype=int)
        for j, pj in enumerate(perm):
            m |= ((idx >> j) & 1) << pj
        # Ub conjugated by the qubit permutation
        Ubp = np.empty_like(Ub); Ubp[np.ix_(m, m)] = Ub
        if abs(Ubp[k]) < 1e-9: continue
        ph = Ua[k] / Ubp[k]; ph /= abs(ph)
        if np.max(np.abs(Ua[:, 0] - ph * Ubp[:, 0])) > 1e-7: continue
        if np.max(np.abs(Ua - ph * Ubp)) < 1e-7: return perm
    return None
hits = 0
for dn, (n, Ud) in D.items():
    if Ud is None: continue
    for an, (m, Ua) in A.items():
        if m == n and Ua is not None and spec_match(Ud, Ua):
            r = perm_equal(Ud, Ua, n)
            print(("PERM-EQUAL " if r else "spectrum-only ") + dn, an, r, flush=True); hits += r is not None
print("done; perm-equal hits:", hits)
