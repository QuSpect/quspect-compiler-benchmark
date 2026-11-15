"""Generate Qiskit circuit-library benchmark circuits as raw QASM2 (fixed seeds).

Usage: python gen_qiskit.py OUTDIR
Each output is qiskit.qasm2.dumps of the circuit decomposed (O0 transpile to a
broad basis) so that qasm2 export works; final normalization happens later.
"""
import sys
import json
from pathlib import Path

import numpy as np
import rustworkx as rx
from qiskit import QuantumCircuit, transpile, qasm2
from qiskit.circuit.library import (
    QuantumVolume, HiddenLinearFunction, random_iqp, GraphStateGate,
    PhaseEstimation, grover_operator, MCXGate, VBERippleCarryAdder,
    DraperQFTAdder, RGQFTMultiplier, HRSCumulativeMultiplier, ExactReciprocal,
    IntegerComparator, WeightedAdder, real_amplitudes, efficient_su2,
    excitation_preserving, zz_feature_map, pauli_two_design, qaoa_ansatz,
    PauliEvolutionGate, QuadraticForm, PolynomialPauliRotations,
)
from qiskit.quantum_info import SparsePauliOp, random_unitary
from qiskit.synthesis import LieTrotter, SuzukiTrotter

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
BASIS = ["u3", "cx", "h", "x", "y", "z", "s", "sdg", "t", "tdg", "rx", "ry",
         "rz", "p", "cz", "cp", "crz", "swap", "ccx", "id"]
meta = {}


def save(name, qc, desc):
    qc = transpile(qc, basis_gates=BASIS, optimization_level=0)
    (OUT / f"{name}.qasm").write_text(qasm2.dumps(qc))
    meta[name] = desc


def bind(qc, seed):
    rng = np.random.default_rng(seed)
    return qc.assign_parameters(rng.uniform(-np.pi, np.pi, qc.num_parameters))


# ---------------- arithmetic ----------------
save("qiskit_vbe_adder", VBERippleCarryAdder(4, kind="full"), "VBERippleCarryAdder(4, kind='full')")
save("qiskit_draper_adder", DraperQFTAdder(6, kind="fixed"), "DraperQFTAdder(6, kind='fixed')")
save("qiskit_rgqft_multiplier", RGQFTMultiplier(3), "RGQFTMultiplier(3)")
save("qiskit_hrs_multiplier", HRSCumulativeMultiplier(3), "HRSCumulativeMultiplier(3)")
save("qiskit_exact_reciprocal", ExactReciprocal(6, 0.25), "ExactReciprocal(6, scaling=0.25)")
save("qiskit_int_comparator", IntegerComparator(8, 151, geq=True), "IntegerComparator(8, value=151, geq=True)")
save("qiskit_weighted_adder", WeightedAdder(6, [1, 2, 3, 5, 7, 11]), "WeightedAdder(6, weights=[1,2,3,5,7,11])")
save("qiskit_quadratic_form",
     QuadraticForm(4, quadratic=[[1, -2, 0], [0, 3, 1], [2, 0, -1]], linear=[1, -1, 2], offset=1),
     "QuadraticForm(num_result_qubits=4, quadratic=[[1,-2,0],[0,3,1],[2,0,-1]], linear=[1,-1,2], offset=1)")
save("qiskit_poly_pauli_rot", PolynomialPauliRotations(8, [0.1, 0.5, -0.3, 0.2]),
     "PolynomialPauliRotations(8, coeffs=[0.1,0.5,-0.3,0.2])")

# ---------------- QPE ----------------
u = random_unitary(4, seed=7)
uq = QuantumCircuit(2); uq.unitary(u, [0, 1])
save("qiskit_qpe_random_u", PhaseEstimation(6, uq), "PhaseEstimation(6, 2-qubit random_unitary(4, seed=7))")

# ---------------- Grover ----------------
def grover(n, marked, iters):
    oracle = QuantumCircuit(n)
    zeros = [i for i, b in enumerate(reversed(marked)) if b == "0"]
    if zeros:
        oracle.x(zeros)
    oracle.h(n - 1); oracle.append(MCXGate(n - 1), list(range(n))); oracle.h(n - 1)
    if zeros:
        oracle.x(zeros)
    g = grover_operator(oracle)
    qc = QuantumCircuit(n); qc.h(range(n))
    for _ in range(iters):
        qc.compose(g, inplace=True)
    return qc

save("qiskit_grover_mcx", grover(7, "1011001", 2), "grover_operator(MCX phase oracle marking '1011001'), n=7, 2 iterations")

# ---------------- variational / QNN ----------------
save("qiskit_real_amplitudes_full", bind(real_amplitudes(12, reps=3, entanglement="full"), 1),
     "real_amplitudes(12, reps=3, entanglement='full'), params U(-pi,pi) seed=1")
save("qiskit_efficient_su2_circular", bind(efficient_su2(16, reps=3, entanglement="circular"), 2),
     "efficient_su2(16, reps=3, entanglement='circular'), params seed=2")
save("qiskit_excitation_preserving", bind(excitation_preserving(10, reps=2, entanglement="linear"), 3),
     "excitation_preserving(10, reps=2, entanglement='linear', mode='iswap'), params seed=3")
save("qiskit_pauli_two_design", bind(pauli_two_design(14, reps=4, seed=4), 4),
     "pauli_two_design(14, reps=4, seed=4), params seed=4")
save("qiskit_zz_feature_map_full", bind(zz_feature_map(10, reps=2, entanglement="full"), 5),
     "zz_feature_map(10, reps=2, entanglement='full'), params seed=5")

# QAOA on SK model (complete graph, random +-1 weights) -- not 3-regular
rng = np.random.default_rng(6)
n = 10
terms = [("ZZ", [i, j], float(rng.choice([-1.0, 1.0]))) for i in range(n) for j in range(i + 1, n)]
H = SparsePauliOp.from_sparse_list(terms, num_qubits=n)
save("qiskit_qaoa_sk", bind(qaoa_ansatz(H, reps=2), 6), "qaoa_ansatz(SK model n=10, J_ij=+-1 seed=6, reps=2), params seed=6")

# ---------------- quantum volume / random ----------------
save("qiskit_quantum_volume", QuantumVolume(12, depth=12, seed=11), "QuantumVolume(12, depth=12, seed=11)")
save("qiskit_iqp", random_iqp(12, seed=12), "random_iqp(12, seed=12)")

# ---------------- simulation ----------------
def lattice_edges(r, c):
    e = []
    for i in range(r):
        for j in range(c):
            q = i * c + j
            if j + 1 < c: e.append((q, q + 1))
            if i + 1 < r: e.append((q, q + c))
    return e

ed = lattice_edges(3, 4)
H = SparsePauliOp.from_sparse_list(
    [("ZZ", list(e), 1.0) for e in ed] + [("X", [q], 0.7) for q in range(12)], num_qubits=12)
qc = QuantumCircuit(12)
qc.append(PauliEvolutionGate(H, time=1.0, synthesis=SuzukiTrotter(order=2, reps=3)), range(12))
save("qiskit_tfim_2d_trotter", qc, "PauliEvolutionGate(2D TFIM 3x4 grid J=1 h=0.7, t=1, SuzukiTrotter(order=2, reps=3))")

ed = lattice_edges(3, 3)
H = SparsePauliOp.from_sparse_list(
    [(p, list(e), 1.0) for e in ed for p in ("XX", "YY", "ZZ")]
    + [("Z", [q], 0.3 * ((-1) ** q)) for q in range(9)], num_qubits=9)
qc = QuantumCircuit(9)
qc.append(PauliEvolutionGate(H, time=0.5, synthesis=LieTrotter(reps=4)), range(9))
save("qiskit_heisenberg_2d_trotter", qc, "PauliEvolutionGate(2D Heisenberg 3x3 grid + staggered Z field 0.3, t=0.5, LieTrotter(reps=4))")

# Fermi-Hubbard-like XY + long-range ZZ on ring of 10 (Jordan-Wigner hopping on 1D ring)
n = 10
terms = []
for i in range(n):
    j = (i + 1) % n
    terms += [("XX", [i, j], 0.5), ("YY", [i, j], 0.5)]
for i in range(n):
    for j in range(i + 2, n):
        terms.append(("ZZ", [i, j], 1.0 / (j - i) ** 3))
H = SparsePauliOp.from_sparse_list(terms, num_qubits=n)
qc = QuantumCircuit(n)
qc.append(PauliEvolutionGate(H, time=1.0, synthesis=LieTrotter(reps=2)), range(n))
save("qiskit_xy_dipolar_trotter", qc, "PauliEvolutionGate(XY ring n=10 + dipolar 1/r^3 ZZ, t=1, LieTrotter(reps=2))")

# ---------------- graph state / HLF ----------------
g = rx.undirected_gnp_random_graph(16, 0.25, seed=13)
adj = rx.adjacency_matrix(g).astype(int)
qc = QuantumCircuit(16); qc.append(GraphStateGate(adj), range(16))
save("qiskit_graph_state_gnp", qc, "GraphStateGate(G(n=16, p=0.25) rustworkx seed=13)")

rng = np.random.default_rng(14)
A = np.triu(rng.integers(0, 2, (14, 14)), 0); A = A | A.T
save("qiskit_hidden_linear_function", HiddenLinearFunction(A.tolist()), "HiddenLinearFunction(random symmetric 14x14 0/1 matrix, numpy seed=14)")


# ---------------- hidden shift / Simon (hand-built with qiskit) ----------------
def hidden_shift(m, seed):
    """Inner-product bent function f(x,y)=x.y with a random secret shift s (n=2m)."""
    rng = np.random.default_rng(seed)
    n = 2 * m
    s = rng.integers(0, 2, n)
    qc = QuantumCircuit(n)
    qc.h(range(n))
    # oracle for g(x) = f(x + s)
    for q in np.flatnonzero(s): qc.x(int(q))
    for i in range(m): qc.cz(i, i + m)
    for q in np.flatnonzero(s): qc.x(int(q))
    qc.h(range(n))
    # dual bent function oracle (f is self-dual)
    for i in range(m): qc.cz(i, i + m)
    qc.h(range(n))
    return qc

save("custom_hidden_shift", hidden_shift(8, 15), "hidden shift, inner-product bent function, n=16, secret shift numpy seed=15")


def simon(n, seed):
    rng = np.random.default_rng(seed)
    s = rng.integers(0, 2, n); s[rng.integers(n)] = 1
    qc = QuantumCircuit(2 * n)
    qc.h(range(n))
    for i in range(n): qc.cx(i, n + i)
    k = int(np.flatnonzero(s)[0])
    for j in np.flatnonzero(s): qc.cx(k, n + int(j))
    # scramble the output register with a random reversible CX network (keeps f 2-to-1)
    for _ in range(2 * n):
        a, b = rng.choice(n, 2, replace=False); qc.cx(n + int(a), n + int(b))
    qc.h(range(n))
    return qc

save("custom_simon", simon(8, 16), "Simon's algorithm, n=8 input + 8 output, secret numpy seed=16, output scrambled by 16 random CX")

(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
print(len(meta), "circuits")
