"""Generation of quantum-volume circuits and extraction of their block layers."""
from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import QuantumVolume
from qiskit.qasm2 import dumps


def qv_qasm(n: int, seed: int) -> str:
    qc = QuantumVolume(n, depth=n, seed=seed).decompose()
    tr = transpile(qc, basis_gates=["u3", "cx"], optimization_level=0)
    return dumps(tr)


def blocks_from_qasm(qasm: str) -> list[list[tuple[int, int]]]:
    """Two-qubit blocks layered by dependency (adjacent gates on the same pair form one block)."""
    qc = QuantumCircuit.from_qasm_str(qasm)
    last_pair: dict[int, tuple[int, int] | None] = {}
    blocks: list[tuple[int, int]] = []
    level: list[int] = []
    qlevel: dict[int, int] = {}
    cur_block: dict[tuple[int, int], int] = {}
    for ins in qc.data:
        qs = [qc.find_bit(q).index for q in ins.qubits]
        if len(qs) != 2:
            continue
        p = (min(qs), max(qs))
        a, b = p
        if last_pair.get(a) == p and last_pair.get(b) == p:
            continue
        lv = max(qlevel.get(a, -1), qlevel.get(b, -1)) + 1
        blocks.append(p)
        level.append(lv)
        qlevel[a] = qlevel[b] = lv
        last_pair[a] = last_pair[b] = p
    L = max(level) + 1 if level else 0
    layers: list[list[tuple[int, int]]] = [[] for _ in range(L)]
    for p, lv in zip(blocks, level):
        layers[lv].append(p)
    return layers
