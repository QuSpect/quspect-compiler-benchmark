"""Generate the XL (120-156 qubit) circuits for the device-scale study.

Usage: python gen_xl.py OUTDIR [NAME ...]
Fixed seeds throughout. Each circuit is built with qiskit 2.6.1, translated by an O0
transpile to a broad basis (pure gate translation) and then normalized with
``compilation.circuits.normalize_qasm`` (the same conventions as ``qasm_large/``).

Widths: 120 (fits IBM Eagle 127, a 12x12 grid and IBM Heron 156), 140 (12x12 grid and
Heron) and 156 (Heron, every physical qubit used).
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from qiskit import QuantumCircuit, qasm2, transpile  # noqa: E402
from qiskit.circuit.library import QFT, PauliEvolutionGate, QuantumVolume, qaoa_ansatz  # noqa: E402
from qiskit.quantum_info import SparsePauliOp  # noqa: E402
from qiskit.synthesis import LieTrotter, SuzukiTrotter  # noqa: E402

from compilation.circuits import normalize_qasm  # noqa: E402

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
ONLY = set(sys.argv[2:])
BASIS = ["u3", "cx", "h", "x", "y", "z", "s", "sdg", "t", "tdg", "rx", "ry",
         "rz", "p", "cz", "cp", "crz", "swap", "ccx", "id"]
WIDTHS = (120, 140, 156)
LATTICE = {120: (10, 12), 140: (10, 14), 156: (12, 13)}
meta_path = OUT / "meta.json"
meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}


def save(name, build, desc):
    if ONLY and name not in ONLY:
        return
    qc = transpile(build(), basis_gates=BASIS, optimization_level=0)
    text = normalize_qasm(qasm2.dumps(qc))
    (OUT / f"{name}.qasm").write_text(text)
    norm = QuantumCircuit.from_qasm_str(text)
    n2q = sum(1 for i in norm.data if i.operation.num_qubits == 2)
    meta[name] = {"desc": desc, "qubits": norm.num_qubits, "n2q": n2q, "depth": norm.depth()}
    print(name, norm.num_qubits, n2q, norm.depth(), flush=True)


def bind(qc, seed):
    rng = np.random.default_rng(seed)
    return qc.assign_parameters(rng.uniform(-np.pi, np.pi, qc.num_parameters))


def lattice_edges(r, c):
    e = []
    for i in range(r):
        for j in range(c):
            q = i * c + j
            if j + 1 < c:
                e.append((q, q + 1))
            if i + 1 < r:
                e.append((q, q + c))
    return e


def trotter_circuit(H, n, synth, t):
    qc = QuantumCircuit(n)
    qc.append(PauliEvolutionGate(H, time=t, synthesis=synth), range(n))
    return qc


def ghz(n):
    qc = QuantumCircuit(n)
    qc.h(0)
    for i in range(n - 1):
        qc.cx(i, i + 1)
    return qc


def bv(n, seed):
    """Bernstein-Vazirani, last qubit is the oracle ancilla, secret bits ~ Bernoulli(1/2)."""
    rng = np.random.default_rng(seed)
    qc = QuantumCircuit(n)
    qc.x(n - 1)
    qc.h(range(n))
    for q in range(n - 1):
        if rng.random() < 0.5:
            qc.cx(q, n - 1)
    qc.h(range(n - 1))
    return qc


def clifford(n, seed, layers=10):
    """Random Clifford: each layer = random {h,s,sdg,x} on every qubit, then CX on a random
    perfect matching of all qubits (all-to-all)."""
    rng = np.random.default_rng(seed)
    qc = QuantumCircuit(n)
    one = ["h", "s", "sdg", "x"]
    for _ in range(layers):
        for q in range(n):
            getattr(qc, one[rng.integers(len(one))])(q)
        perm = rng.permutation(n)
        for a, b in perm[: n - n % 2].reshape(-1, 2).tolist():
            qc.cx(a, b)
    return qc


def clifford_t(n, seed, layers=20):
    """Random Clifford+T, same construction as custom_clifford_t_60 in qasm_large/."""
    rng = np.random.default_rng(seed)
    qc = QuantumCircuit(n)
    one = ["h", "s", "t", "sdg", "tdg"]
    for _ in range(layers):
        for q in range(n):
            getattr(qc, one[rng.integers(len(one))])(q)
        perm = rng.permutation(n)
        for a, b in perm[: n - n % 2].reshape(-1, 2).tolist():
            qc.cx(a, b)
    return qc


def qaoa_3reg(n, seed, reps=1):
    rng = np.random.default_rng(seed)
    while True:
        stubs = rng.permutation(np.repeat(np.arange(n), 3))
        pairs = {tuple(sorted(p)) for p in stubs.reshape(-1, 2).tolist()}
        if len(pairs) == 3 * n // 2 and all(a != b for a, b in pairs):
            break
    terms = [("ZZ", [a, b], 1.0) for a, b in sorted(pairs)]
    H = SparsePauliOp.from_sparse_list(terms, num_qubits=n)
    return bind(qaoa_ansatz(H, reps=reps), seed)


def heis_1d(n, steps=3):
    edges = [(i, i + 1) for i in range(n - 1)]
    H = SparsePauliOp.from_sparse_list(
        [(p, list(e), 1.0) for e in edges for p in ("XX", "YY", "ZZ")], num_qubits=n)
    return trotter_circuit(H, n, LieTrotter(reps=steps), 0.3)


def tfim_2d(n):
    r, c = LATTICE[n]
    ed = lattice_edges(r, c)
    H = SparsePauliOp.from_sparse_list(
        [("ZZ", list(e), 1.0) for e in ed] + [("X", [q], 0.7) for q in range(n)], num_qubits=n)
    return trotter_circuit(H, n, SuzukiTrotter(order=2, reps=2), 0.5)


for w in WIDTHS:
    save(f"xl_ghz_{w}", lambda w=w: ghz(w), f"GHZ chain, n={w}")
    save(f"xl_bv_{w}", lambda w=w: bv(w, 100 + w), f"Bernstein-Vazirani n={w} (secret numpy seed={100 + w})")
    save(f"xl_clifford_{w}", lambda w=w: clifford(w, 200 + w),
         f"random Clifford n={w}, 10 layers of random {{h,s,sdg,x}} + CX on a random perfect matching, numpy seed={200 + w}")
    save(f"xl_clifford_t_{w}", lambda w=w: clifford_t(w, 300 + w),
         f"random Clifford+T n={w}, 20 layers of random {{h,s,t,sdg,tdg}} + CX on a random perfect matching, numpy seed={300 + w}")
    save(f"xl_aqft_{w}", lambda w=w: QFT(w, approximation_degree=w - 10, do_swaps=True),
         f"QFT({w}, approximation_degree={w - 10}, do_swaps=True) (keeps controlled rotations with k<=10)")
    save(f"xl_qaoa_3reg_{w}", lambda w=w: qaoa_3reg(w, 400 + w),
         f"qaoa_ansatz(MaxCut on random 3-regular graph n={w}, configuration model numpy seed={400 + w}, reps=1), params seed={400 + w}")
    save(f"xl_heisenberg_1d_{w}", lambda w=w: heis_1d(w),
         f"PauliEvolutionGate(1D Heisenberg chain n={w}, XX+YY+ZZ, t=0.3, LieTrotter(reps=3))")
    r, c = LATTICE[w]
    save(f"xl_tfim_2d_{w}", lambda w=w: tfim_2d(w),
         f"PauliEvolutionGate(2D TFIM {r}x{c} grid J=1 h=0.7, t=0.5, SuzukiTrotter(order=2, reps=2))")
    save(f"xl_qv_{w}", lambda w=w: QuantumVolume(w, depth=5, seed=500 + w),
         f"QuantumVolume({w}, depth=5, seed={500 + w})")
save("xl_qft_120", lambda: QFT(120, do_swaps=True), "QFT(120, do_swaps=True) (full, no approximation)")

meta_path.write_text(json.dumps(meta, indent=1, sort_keys=True))
print(len(meta), "circuits")
