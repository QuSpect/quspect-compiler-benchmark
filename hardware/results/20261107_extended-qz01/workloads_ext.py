"""Logical circuits of the extended study (OpenQASM 2.0, without measurements, using only gates of the
benchmark's ``INPUT_GATES``).

9 workloads x 2 inputs = 18 logical circuits. Each circuit comes with a success criterion:

- ``support``: the support of the ideal output distribution (the single bit string for a
  deterministic output; 0...0 and 1...1 for GHZ; all strings of Hamming weight 1 for the W state).
  Success probability = fraction of shots inside the support; the ideal value is 1;
- ``marked``: the marked string of Grover search; the ideal value is below 1 (0.945 for 3 qubits and
  2 iterations);
- ``hellinger``: QAOA, whose output is not deterministic; the main metric is the Hellinger fidelity
  between the measured and the ideal distribution.

The first three workloads are those of the main hardware run (their first input is exactly the main
run's circuit); the others are new.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

import networkx as nx
import numpy as np

from compilation.circuits import _Builder, cuccaro_adder
from hardware.workloads import bv_secret, iqft_readout


@dataclass
class Workload:
    key: str          # workload input, e.g. bv10_a
    family: str       # workload, e.g. BV-10
    label: str        # description of the input
    qasm: str
    kind: str         # support / marked / hellinger
    marked: list[str] = field(default_factory=list)  # success strings when kind=marked (qiskit bit order)
    note: str = ""


# ---------------------------------------------------------------- GHZ (tree)

def ghz_tree(n: int, parents: list[int]) -> str:
    """GHZ: H on q0, then a CNOT from parent to child along the tree ``parents[i]`` (i >= 1). The interaction graph is that tree."""
    b = _Builder(n)
    b.g("h", 0)
    for i in range(1, n):
        b.g("cx", parents[i], i)
    return b.qasm()


def random_tree_parents(n: int, seed: int, max_children: int | None = None) -> list[int]:
    rng = random.Random(seed)
    parents = [-1]
    kids = [0] * n
    for i in range(1, n):
        cand = [j for j in range(i) if max_children is None or kids[j] < max_children]
        p = rng.choice(cand)
        parents.append(p)
        kids[p] += 1
    return parents


# ---------------------------------------------------------------- W state (log-depth binary tree)

def w_tree(n: int) -> str:
    """W state: start from |10...0> and split the excitation along a binary tree (one controlled Ry
    and one CNOT per split).

    split(i->j, theta): cry(theta)(i->j) followed by cx(j->i) maps |1>_i|0>_j to
    cos(theta/2)|10> + sin(theta/2)|01>. cry is written as ry(theta/2) cx ry(-theta/2) cx.
    The interaction graph is a binary tree, not a chain.
    """
    b = _Builder(n)
    b.g("x", 0)

    def split(i: int, j: int, frac: float) -> None:
        theta = 2 * math.acos(math.sqrt(frac))  # fraction that stays on i = frac
        b.g("ry", j, params=(theta / 2,))
        b.g("cx", i, j)
        b.g("ry", j, params=(-theta / 2,))
        b.g("cx", i, j)
        b.g("cx", j, i)

    def rec(lo: int, size: int) -> None:
        if size <= 1:
            return
        left = size // 2
        split(lo, lo + left, left / size)
        rec(lo, left)
        rec(lo + left, size - left)

    rec(0, n)
    return b.qasm()


# ---------------------------------------------------------------- Grover

def grover3(marked: str, iterations: int = 2) -> str:
    """3-qubit Grover search; ``marked`` is in qiskit bit order (rightmost = q0). CCZ is written as h ccx h."""
    n = 3
    bits = [int(marked[n - 1 - q]) for q in range(n)]
    b = _Builder(n)
    for q in range(n):
        b.g("h", q)

    def ccz() -> None:
        b.g("h", 2)
        b.g("ccx", 0, 1, 2)
        b.g("h", 2)

    for _ in range(iterations):
        for q in range(n):
            if not bits[q]:
                b.g("x", q)
        ccz()
        for q in range(n):
            if not bits[q]:
                b.g("x", q)
        for q in range(n):
            b.g("h", q)
            b.g("x", q)
        ccz()
        for q in range(n):
            b.g("x", q)
            b.g("h", q)
    return b.qasm()


# ---------------------------------------------------------------- Draper QFT adder

def draper_adder(k: int, a: int, bval: int) -> str:
    """b <- a + b mod 2^k (Draper, quantum-quantum). a_i = q[i], b_i = q[k+i] (least significant bit first).

    QFT(b) (without the final SWAPs) -> controlled phases a_j -> b_i -> inverse QFT(b). The output is
    deterministic: a is unchanged and b = a+b mod 2^k.
    """
    n = 2 * k
    A = list(range(k))
    B = [k + i for i in range(k)]
    g = _Builder(n)
    for i in range(k):
        if (a >> i) & 1:
            g.g("x", A[i])
        if (bval >> i) & 1:
            g.g("x", B[i])
    # QFT (most to least significant bit, no SWAPs): the phase of qubit B[i] is 2*pi*b / 2^(i+1)
    for i in reversed(range(k)):
        g.g("h", B[i])
        for j in reversed(range(i)):
            g.g("cp", B[j], B[i], params=(math.pi / 2 ** (i - j),))
    # add a: add the phase 2*pi*a / 2^(i+1) on B[i]
    for i in reversed(range(k)):
        for j in range(i + 1):
            g.g("cp", A[j], B[i], params=(math.pi / 2 ** (i - j),))
    # inverse QFT
    for i in range(k):
        for j in range(i):
            g.g("cp", B[j], B[i], params=(-math.pi / 2 ** (i - j),))
        g.g("h", B[i])
    return g.qasm()


# ---------------------------------------------------------------- QAOA

_QAOA_N = 8


def _cut_table(edges) -> np.ndarray:
    """cut[x] = cut value of bit string x (bit i = vertex i)."""
    xs = np.arange(1 << _QAOA_N)
    bits = (xs[:, None] >> np.arange(_QAOA_N)) & 1
    return sum((bits[:, u] ^ bits[:, v]) for u, v in edges).astype(float)


def _qaoa_state(edges, gamma: float, beta: float) -> np.ndarray:
    """p=1 QAOA state (same convention as the circuit built in ``qaoa8``); bit i of index x = qubit i."""
    n = _QAOA_N
    xs = np.arange(1 << n)
    z = 1 - 2 * ((xs[:, None] >> np.arange(n)) & 1)          # +-1
    zz = sum(z[:, u] * z[:, v] for u, v in edges)
    psi = np.exp(-1j * gamma * zz) / math.sqrt(1 << n)
    c, s = math.cos(beta), -1j * math.sin(beta)              # rx(2*beta) = exp(-i*beta*X)
    psi = psi.reshape([2] * n)                                # axis k belongs to qubit n-1-k
    for q in range(n):
        ax = n - 1 - q
        a0, a1 = np.take(psi, 0, axis=ax), np.take(psi, 1, axis=ax)
        psi = np.stack([c * a0 + s * a1, s * a0 + c * a1], axis=ax)
    return psi.reshape(-1)


def _best_angles(edges, cut) -> tuple[float, float, float]:
    """Grid search for (gamma, beta) maximising the ideal expected cut; returns (gamma, beta, expected cut)."""
    best = (-1.0, 0.0, 0.0)
    for gamma in np.linspace(0, math.pi, 181):
        for beta in np.linspace(0, math.pi / 2, 91):
            e = float(np.abs(_qaoa_state(edges, gamma, beta)) ** 2 @ cut)
            if e > best[0]:
                best = (e, float(gamma), float(beta))
    return best[1], best[2], best[0]


def qaoa8(graph_seed: int) -> tuple[str, dict]:
    """MaxCut on a random 3-regular graph with 8 vertices, p=1; (gamma, beta) is the grid point with
    the largest ideal expected cut."""
    g = nx.random_regular_graph(3, 8, seed=graph_seed)
    edges = sorted((min(u, v), max(u, v)) for u, v in g.edges())
    cut = _cut_table(edges)
    gamma, beta, e_ideal = _best_angles(edges, cut)
    b = _Builder(8)
    for q in range(8):
        b.g("h", q)
    for u, v in edges:
        b.g("cx", u, v)
        b.g("rz", v, params=(2 * gamma,))
        b.g("cx", u, v)
    for q in range(8):
        b.g("rx", q, params=(2 * beta,))
    return b.qasm(), {"edges": edges, "gamma": gamma, "beta": beta, "ideal_mean_cut": e_ideal,
                      "max_cut": float(cut.max())}


# ---------------------------------------------------------------- mirror Clifford circuits

_C1 = ["h", "s", "sdg", "x", "y", "z"]
_INV = {"h": "h", "s": "sdg", "sdg": "s", "x": "x", "y": "y", "z": "z", "cx": "cx", "cz": "cz"}


def mirror_clifford(n: int, depth: int, seed: int) -> str:
    """Mirror random Clifford circuit: random input string x -> U -> random Pauli layer P -> U^-1.
    The whole circuit is a Pauli operator, so the output is deterministic.

    U has ``depth`` layers; each layer applies 1-2 random single-qubit Cliffords to every qubit and
    then one CZ or CX on each of floor(n/2) random qubit pairs (pairs are random, not restricted to
    neighbours).
    """
    rng = random.Random(seed)
    b = _Builder(n)
    for q in range(n):
        if rng.random() < 0.5:
            b.g("x", q)
    ops: list[tuple[str, tuple[int, ...]]] = []
    for _ in range(depth):
        for q in range(n):
            for _k in range(rng.choice((1, 2))):
                ops.append((rng.choice(_C1), (q,)))
        perm = list(range(n))
        rng.shuffle(perm)
        for i in range(n // 2):
            ops.append((rng.choice(("cz", "cx")), (perm[2 * i], perm[2 * i + 1])))
    for name, qs in ops:
        b.g(name, *qs)
    for q in range(n):
        p = rng.choice(("id", "x", "y", "z"))
        if p != "id":
            b.g(p, q)
    for name, qs in reversed(ops):
        b.g(_INV[name], *qs)
    return b.qasm()


# ---------------------------------------------------------------- Hidden shift

def hidden_shift6(shift: int) -> str:
    """6-qubit hidden shift (Roetteler) with a Maiorana-McFarland bent function; ideal output = shift.

    x = q0-q2, y = q3-q5. f(x, y) = sum_i x_i * y_sigma(i) XOR y0*y1*y2 with sigma = (1, 2, 0); the
    dual function has the cubic term on x. Circuit: H^6 -> X^s O_f X^s -> H^6 -> O_dual -> H^6.
    The interaction graph is two triangles joined by a perfect matching (a triangular prism); it has
    to be routed on both the chain and the grid.
    """
    sig = (1, 2, 0)
    b = _Builder(6)
    A, B = (0, 1, 2), (3, 4, 5)

    def oracle(cubic: tuple[int, int, int]) -> None:
        for i in range(3):
            b.g("cz", A[i], B[sig[i]])
        b.g("h", cubic[2])
        b.g("ccx", cubic[0], cubic[1], cubic[2])
        b.g("h", cubic[2])

    for q in range(6):
        b.g("h", q)
    for q in range(6):
        if (shift >> q) & 1:
            b.g("x", q)
    oracle(B)
    for q in range(6):
        if (shift >> q) & 1:
            b.g("x", q)
    for q in range(6):
        b.g("h", q)
    oracle(A)
    for q in range(6):
        b.g("h", q)
    return b.qasm()


# ---------------------------------------------------------------- all workload inputs

def all_workloads() -> list[Workload]:
    W: list[Workload] = []
    # 1. BV-10 (main run: all-ones secret) + a second secret
    W.append(Workload("bv10_a", "BV-10", "secret 111111111", bv_secret(10, "111111111"), "support"))
    W.append(Workload("bv10_b", "BV-10", "secret 110101111", bv_secret(10, "110101111"), "support"))
    # 2. IQFT-6 (main run: x = 101101) + a second input
    W.append(Workload("iqft6_a", "IQFT-6", "x = 101101", iqft_readout(6, 0b101101), "support"))
    W.append(Workload("iqft6_b", "IQFT-6", "x = 110010", iqft_readout(6, 0b110010), "support"))
    # 3. Adder-8 (main run: cuccaro_adder(8, seed=1)) + another random input
    W.append(Workload("adder8_a", "Adder-8", "inputs seed 1", cuccaro_adder(8, seed=1), "support"))
    W.append(Workload("adder8_b", "Adder-8", "inputs seed 3", cuccaro_adder(8, seed=3), "support"))
    # 4. QAOA-8 p=1 (two random 3-regular graphs)
    for tag, gs in (("a", 0), ("b", 1)):
        q, meta = qaoa8(gs)
        W.append(Workload(f"qaoa8_{tag}", "QAOA-8", f"3-regular graph seed {gs}", q, "hellinger",
                          note=str(meta)))
    # 5. GHZ (not a chain: two random trees)
    for tag, (n, s) in (("a", (10, 3)), ("b", (10, 11))):
        par = random_tree_parents(n, s)
        W.append(Workload(f"ghz10_{tag}", "GHZ-10 (tree)", f"random tree seed {s}", ghz_tree(n, par),
                          "support", note=f"parents={par}"))
    # 6. Grover-3 (two iterations, two marked strings)
    for tag, m in (("a", "101"), ("b", "110")):
        W.append(Workload(f"grover3_{tag}", "Grover-3", f"marked {m}", grover3(m), "marked", marked=[m]))
    # 7. Draper QFT adder 3+3
    for tag, (a, bv) in (("a", (3, 6)), ("b", (5, 7))):
        W.append(Workload(f"draper6_{tag}", "QFT-adder-6", f"a = {a}, b = {bv}", draper_adder(3, a, bv),
                          "support"))
    # 8. W state (binary-tree preparation)
    W.append(Workload("w8_a", "W-8 (tree)", "n = 8", w_tree(8), "support"))
    W.append(Workload("w8_b", "W-8 (tree)", "n = 7", w_tree(7), "support"))
    # 9. Hidden shift (replaces the mirror circuits: tket O2 reduces the mirror Clifford circuits to 0 CZ,
    #    see the ``excluded`` block of compiled.json)
    for tag, sh in (("a", 0b101101), ("b", 0b011010)):
        W.append(Workload(f"hshift6_{tag}", "Hidden-shift-6", f"shift {sh:06b}", hidden_shift6(sh),
                          "support"))
    return W


def excluded_workloads() -> list[Workload]:
    """Candidates excluded after the compilation scan (kept only to record the scan; not run on hardware)."""
    W: list[Workload] = []
    for tag, s in (("a", 1), ("b", 2)):
        W.append(Workload(f"mirror6_{tag}", "Mirror-6", f"random seed {s}", mirror_clifford(6, 4, s),
                          "support"))
    return W


def ideal_probs(qasm: str) -> np.ndarray:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    return Statevector(QuantumCircuit.from_qasm_str(qasm)).probabilities()
