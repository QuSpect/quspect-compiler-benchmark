"""Generate LARGE (40-100 qubit) Qiskit circuit-library / custom benchmark circuits as raw QASM2.

Usage: python gen_qiskit_large.py OUTDIR [NAME ...]
Fixed seeds throughout. Each output is qiskit.qasm2.dumps of the circuit after an O0
transpile to a broad basis (pure gate translation, so qasm2 export works); final
normalization (compilation.circuits.normalize_qasm) happens in normalize_check.py.
"""
import json
import sys
from pathlib import Path

import numpy as np
import rustworkx as rx
from qiskit import QuantumCircuit, transpile, qasm2
from qiskit.circuit.library import (
    QFT, QuantumVolume, HiddenLinearFunction, GraphStateGate,
    VBERippleCarryAdder, DraperQFTAdder, RGQFTMultiplier, HRSCumulativeMultiplier,
    qaoa_ansatz, PauliEvolutionGate,
)
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import SparsePauliOp, random_unitary
from qiskit.synthesis import LieTrotter, SuzukiTrotter

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
ONLY = set(sys.argv[2:])
BASIS = ["u3", "cx", "h", "x", "y", "z", "s", "sdg", "t", "tdg", "rx", "ry",
         "rz", "p", "cz", "cp", "crz", "swap", "ccx", "id"]
meta_path = OUT / "meta.json"
meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}


def save(name, build, desc):
    if ONLY and name not in ONLY:
        return
    qc = transpile(build(), basis_gates=BASIS, optimization_level=0)
    (OUT / f"{name}.qasm").write_text(qasm2.dumps(qc))
    meta[name] = desc
    n2q = sum(1 for i in qc.data if i.operation.num_qubits == 2)
    print(name, qc.num_qubits, n2q, flush=True)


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


# ---------------- QFT / QPE ----------------
save("qiskit_aqft_80", lambda: QFT(80, approximation_degree=64, do_swaps=True),
     "QFT(80, approximation_degree=64, do_swaps=True)  (approximate QFT, keeps rotations with k<=16)")


def qpe(m=40, seed=21):
    """Textbook QPE built by hand: controlled-U^(2^j) as UnitaryGate(U^(2^j)).control(1),
    U^(2^j) computed from the Schur eigendecomposition of U
    (qiskit's PhaseEstimation repeats a circuit 2^j times, infeasible for 40 evaluation qubits),
    then inverse QFT on the evaluation register."""
    from scipy.linalg import schur

    u = random_unitary(4, seed=seed).data
    T, V = schur(u, output="complex")  # u = V diag(e^{i theta}) V^dagger, V unitary
    theta = np.angle(np.diag(T))
    qc = QuantumCircuit(m + 2)
    qc.h(range(m))
    for j in range(m):
        ph = np.exp(1j * np.mod(theta * float(2 ** j), 2 * np.pi))
        uj = (V * ph) @ V.conj().T
        qc.append(UnitaryGate(uj).control(1), [j, m, m + 1])
    qc.append(QFT(m, inverse=True, do_swaps=True), range(m))
    return qc


save("qiskit_qpe_random_u_42", qpe,
     "hand-built QPE: 40 evaluation qubits, controlled UnitaryGate(U^(2^j)) for 2-qubit random_unitary(4, seed=21), QFT(40, inverse=True)")

# ---------------- arithmetic ----------------
save("qiskit_vbe_adder_73", lambda: VBERippleCarryAdder(24, kind="full"), "VBERippleCarryAdder(24, kind='full')")
save("qiskit_draper_adder_64", lambda: DraperQFTAdder(32, kind="fixed"), "DraperQFTAdder(32, kind='fixed')")
save("qiskit_rgqft_multiplier_40", lambda: RGQFTMultiplier(10), "RGQFTMultiplier(10)")
save("qiskit_hrs_multiplier_41", lambda: HRSCumulativeMultiplier(10), "HRSCumulativeMultiplier(10)")


# ---------------- QAOA ----------------
def qaoa_3reg(n=64, seed=31, reps=3):
    rng = np.random.default_rng(seed)
    # random 3-regular graph via configuration model with rejection (fixed numpy seed)
    while True:
        stubs = rng.permutation(np.repeat(np.arange(n), 3))
        pairs = {tuple(sorted(p)) for p in stubs.reshape(-1, 2).tolist()}
        if len(pairs) == 3 * n // 2 and all(a != b for a, b in pairs):
            break
    terms = [("ZZ", [a, b], 1.0) for a, b in sorted(pairs)]
    H = SparsePauliOp.from_sparse_list(terms, num_qubits=n)
    return bind(qaoa_ansatz(H, reps=reps), seed)


save("qiskit_qaoa_3reg_64", qaoa_3reg,
     "qaoa_ansatz(MaxCut on random 3-regular graph n=64 (configuration model, numpy seed=31), reps=3), params seed=31")


def qaoa_sk(n=40, seed=32, reps=2):
    rng = np.random.default_rng(seed)
    terms = [("ZZ", [i, j], float(rng.choice([-1.0, 1.0]))) for i in range(n) for j in range(i + 1, n)]
    H = SparsePauliOp.from_sparse_list(terms, num_qubits=n)
    return bind(qaoa_ansatz(H, reps=reps), seed)


save("qiskit_qaoa_sk_40", qaoa_sk, "qaoa_ansatz(SK model n=40, J_ij=+-1 seed=32, reps=2), params seed=32")


# ---------------- Hamiltonian simulation ----------------
def tfim_7x7():
    ed = lattice_edges(7, 7)
    H = SparsePauliOp.from_sparse_list(
        [("ZZ", list(e), 1.0) for e in ed] + [("X", [q], 0.7) for q in range(49)], num_qubits=49)
    return trotter_circuit(H, 49, SuzukiTrotter(order=2, reps=4), 1.0)


save("qiskit_tfim_2d_trotter_49", tfim_7x7, "PauliEvolutionGate(2D TFIM 7x7 grid J=1 h=0.7, t=1, SuzukiTrotter(order=2, reps=4))")


def heis_8x8():
    ed = lattice_edges(8, 8)
    H = SparsePauliOp.from_sparse_list(
        [(p, list(e), 1.0) for e in ed for p in ("XX", "YY", "ZZ")]
        + [("Z", [q], 0.3 * ((-1) ** q)) for q in range(64)], num_qubits=64)
    return trotter_circuit(H, 64, LieTrotter(reps=3), 0.5)


save("qiskit_heisenberg_2d_trotter_64", heis_8x8,
     "PauliEvolutionGate(2D Heisenberg 8x8 grid + staggered Z field 0.3, t=0.5, LieTrotter(reps=3))")

# ---------------- quantum volume ----------------
save("qiskit_quantum_volume_48", lambda: QuantumVolume(48, depth=16, seed=41), "QuantumVolume(48, depth=16, seed=41)")

# ---------------- graph state / HLF ----------------
def graph_state():
    g = rx.undirected_gnp_random_graph(80, 0.05, seed=51)
    qc = QuantumCircuit(80)
    qc.append(GraphStateGate(rx.adjacency_matrix(g).astype(int)), range(80))
    return qc


save("qiskit_graph_state_gnp_80", graph_state, "GraphStateGate(G(n=80, p=0.05) rustworkx seed=51)")


def hlf():
    rng = np.random.default_rng(52)
    A = np.triu(rng.integers(0, 2, (60, 60)), 0)
    A = A | A.T
    return HiddenLinearFunction(A.tolist())


save("qiskit_hidden_linear_function_60", hlf, "HiddenLinearFunction(random symmetric 60x60 0/1 matrix, numpy seed=52)")


# ---------------- random Clifford+T (custom) ----------------
def clifford_t(n=60, layers=60, seed=61):
    """Brickwork-free random Clifford+T: each layer = random 1q gate from {h,s,t,sdg,tdg} on
    every qubit, then CX on a random perfect matching of all qubits (all-to-all)."""
    rng = np.random.default_rng(seed)
    qc = QuantumCircuit(n)
    one = ["h", "s", "t", "sdg", "tdg"]
    for _ in range(layers):
        for q in range(n):
            getattr(qc, one[rng.integers(len(one))])(q)
        perm = rng.permutation(n)
        for a, b in perm.reshape(-1, 2).tolist():
            qc.cx(a, b)
    return qc


save("custom_clifford_t_60", clifford_t,
     "random Clifford+T, n=60, 60 layers of random {h,s,t,sdg,tdg} on every qubit + CX on a random perfect matching, numpy seed=61")

meta_path.write_text(json.dumps(meta, indent=1))
print(len(meta), "circuits")
