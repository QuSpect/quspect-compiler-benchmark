"""Logical circuits considered for the hardware experiment (OpenQASM 2.0, without measurements).

Measurements are added after compilation according to ``final_layout`` (see
:mod:`hardware.lq_convert`), so only the unitary part is given here. All circuits use only gates of
the benchmark's ``INPUT_GATES``.
"""

from __future__ import annotations

import math
import random

import numpy as np
from collections.abc import Callable

from compilation.circuits import _Builder, cuccaro_adder, qaoa_maxcut, qft, random_circuit


def ghz_star(n: int) -> str:
    """Fan-out GHZ: H on q0, then a CNOT from q0 to every other qubit (the interaction graph is a star)."""
    b = _Builder(n)
    b.g("h", 0)
    for i in range(1, n):
        b.g("cx", 0, i)
    return b.qasm()


def ghz_chain(n: int) -> str:
    b = _Builder(n)
    b.g("h", 0)
    for i in range(n - 1):
        b.g("cx", i, i + 1)
    return b.qasm()


def bv_ones(n: int) -> str:
    """Bernstein-Vazirani with the all-ones secret (n-1 data qubits + 1 ancilla; the ancilla is the last qubit).

    Ideal output: all data qubits 1; the ancilla is in |-> and reads |1> after the final H.
    """
    b = _Builder(n)
    anc = n - 1
    b.g("x", anc)
    for q in range(n):
        b.g("h", q)
    for q in range(n - 1):
        b.g("cx", q, anc)
    for q in range(n):
        b.g("h", q)
    return b.qasm()


def bv_secret(n: int, secret: str) -> str:
    """BV with secret string ``secret`` (length n-1; secret[i] belongs to data qubit i)."""
    b = _Builder(n)
    anc = n - 1
    b.g("x", anc)
    for q in range(n):
        b.g("h", q)
    for q in range(n - 1):
        if secret[q] == "1":
            b.g("cx", q, anc)
    for q in range(n):
        b.g("h", q)
    return b.qasm()


def qaoa_p1(n: int, seed: int = 0) -> str:
    return qaoa_maxcut(n, seed=seed, p=1)


def qaoa_p2(n: int, seed: int = 0) -> str:
    return qaoa_maxcut(n, seed=seed, p=2)


def graph_state_k(n: int) -> str:
    """Graph state on the complete graph (a CZ on every qubit pair); the interaction graph is far from the chip topology."""
    b = _Builder(n)
    for q in range(n):
        b.g("h", q)
    for i in range(n):
        for j in range(i + 1, n):
            b.g("cz", i, j)
    return b.qasm()


def iqft_readout(n: int, x: int) -> str:
    """Phase readout (the last step of QPE): prepare the Fourier basis state QFT|x> (a product state,
    single-qubit gates only), then apply the inverse QFT (including the final SWAP block; the inverse
    of the structure of the benchmark's ``qft``). The ideal output is |x>.

    The controlled-phase gates of the inverse QFT form a fully connected interaction graph, which
    must be routed on a sparse chip.
    """
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    fwd = QuantumCircuit.from_qasm_str(qft(n))
    init = QuantumCircuit(n)
    for q in range(n):
        if (x >> q) & 1:
            init.x(q)
    amps = Statevector(init.compose(fwd)).data
    b = _Builder(n)
    for q in range(n):
        phi = float(np.angle(amps[1 << q] / amps[0]))
        b.g("h", q)
        if abs(phi) > 1e-12:
            b.g("p", q, params=(phi,))
    # inverse QFT: reverse the gate order of qft(n) and negate the angles
    gates = []
    for i in range(n):
        gates.append(("h", (i,), ()))
        for j in range(i + 1, n):
            gates.append(("cp", (j, i), (math.pi / 2 ** (j - i),)))
    for i in range(n // 2):
        gates.append(("swap", (i, n - 1 - i), ()))
    for name, qs, ps in reversed(gates):
        b.g(name, *qs, params=tuple(-p for p in ps))
    return b.qasm()


WORKLOADS: dict[str, Callable[[], str]] = {
    "ghz_star_8": lambda: ghz_star(8),
    "ghz_star_10": lambda: ghz_star(10),
    "ghz_star_12": lambda: ghz_star(12),
    "ghz_chain_10": lambda: ghz_chain(10),
    "bv_ones_8": lambda: bv_ones(8),
    "bv_ones_10": lambda: bv_ones(10),
    "qaoa_p1_6": lambda: qaoa_p1(6),
    "qaoa_p1_8": lambda: qaoa_p1(8),
    "qaoa_p2_6": lambda: qaoa_p2(6),
    "iqft_6": lambda: iqft_readout(6, 0b101101),
    "iqft_5": lambda: iqft_readout(5, 0b10110),
    "qft_5": lambda: qft(5),
    "qft_6": lambda: qft(6),
    "adder_6": lambda: cuccaro_adder(6, seed=1),
    "adder_8": lambda: cuccaro_adder(8, seed=1),
    "random_6": lambda: random_circuit(6, seed=0),
    "graph_k5": lambda: graph_state_k(5),
    "graph_k6": lambda: graph_state_k(6),
}
