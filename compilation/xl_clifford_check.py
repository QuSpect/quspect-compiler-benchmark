"""Device-scale experiment: exact equivalence check of compiled Clifford circuits (> 20 qubits).

The main benchmark records outputs on more than 20 physical qubits as ``ok_unverified``. When the
input U is a Clifford circuit,
the stabiliser formalism gives an **exact** check (same criterion as the state-vector check
``metrics.check_equivalence``,
but covering all input states instead of random samples):

    initial state |psi0>: n reference qubits, reference qubit i forms a Bell pair with physical
    qubit init[i], all other physical qubits in |0>;
    actual state |psi> = C|psi0> (C is the compiled output);
    ideal state |phi> = U (logical qubit i placed at final[i]) applied to "Bell pairs of reference
    qubit i with final[i], all others |0>".

|phi> is a stabiliser state with generators S_k = X_ref_i (x) U X_i U^dag, Z_ref_i (x) U Z_i U^dag,
and Z on the idle physical qubits.
|psi> = |phi> (up to global phase) iff <psi0| C^dag S_k C |psi0> = 1 for all generators. C is
resynthesised by the compiler, and
an individual single-qubit gate need not be Clifford (KAK produces local gates such as Rz(pi/4)
while the whole stays Clifford),
so C^dag S_k C is propagated gate by gate in the Heisenberg picture as a **sparse Pauli sum** (each
gate expanded with its Pauli transfer matrix,
coefficients merged, terms below 1e-12 dropped) and finally evaluated on the initial state. If the
number of terms exceeds the limit the case is recorded as ``inconclusive``.

The script **recompiles** (same compiler, seed, gate set), first checks that the two-qubit gate
count / depth agree with the record in the result directory
(every compiler is deterministic at a fixed seed), then runs the check above.

Usage::

    QBENCH_BASIS=cz PYTHONPATH=<quspect worktree> python -m compilation.xl_clifford_check \\
        <result dir> [<result dir> ...] --out <output csv>
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

from compilation import circuits, run_xl, topologies
from compilation.compilers import REGISTRY
from compilation.config import BASIS_NAME

_GEN = {
    "h": np.array([[1, 1], [1, -1]]) / np.sqrt(2),
    "s": np.diag([1, 1j]),
}


def _canon(m: np.ndarray) -> tuple:
    """Canonical form up to global phase (first non-zero entry made real positive); only used to
    deduplicate while building the table."""
    flat = m.flatten()
    k = int(np.argmax(np.abs(flat) > 1e-6))
    m = m * (abs(flat[k]) / flat[k])
    return tuple(np.round(m.flatten(), 6).tolist())


def _clifford_table() -> list[tuple[np.ndarray, list[str]]]:
    """The 24 single-qubit Cliffords (modulo global phase) with their gate sequences in h / s."""
    seen = {_canon(np.eye(2))}
    table = [(np.eye(2, dtype=complex), [])]
    frontier = list(table)
    while frontier:
        nxt = []
        for m, seq in frontier:
            for g, u in _GEN.items():
                m2 = u @ m
                key = _canon(m2)
                if key not in seen:
                    seen.add(key)
                    table.append((m2, [*seq, g]))
                    nxt.append((m2, [*seq, g]))
        frontier = nxt
    assert len(table) == 24
    return table


_TABLE = _clifford_table()


def _match_clifford(m: np.ndarray) -> list[str] | None:
    """|tr(A^dagger M)| / 2 = 1 iff M and A differ only by a global phase."""
    for a, seq in _TABLE:
        if abs(np.trace(a.conj().T @ m)) / 2 > 1 - 1e-7:
            return seq
    return None


class NonClifford(Exception):
    pass


def to_clifford_circuit(qc, n_total: int | None = None, offset: int = 0):
    """Rewrite the circuit into an equivalent circuit of Clifford generators only.

    KAK resynthesis can make individual single-qubit gates non-Clifford (e.g. Rz(pi/4)) while the
    whole two-qubit block
    is still Clifford. Therefore two-qubit blocks are collected as "consecutive gates on the same
    qubit pair (including the single-qubit gates in between)",
    the 4x4 unitary of each block is identified with ``Clifford.from_operator``, and single-qubit
    runs outside blocks are looked up by their 2x2 matrix
    among the 24 single-qubit Cliffords. :class:`NonClifford` is raised if any block is not Clifford.
    """
    from qiskit import QuantumCircuit
    from qiskit.exceptions import QiskitError
    from qiskit.quantum_info import Clifford, Operator

    out = QuantumCircuit(n_total or qc.num_qubits)
    single: dict[int, np.ndarray] = {}  # single-qubit runs outside blocks
    block_of: dict[int, tuple[int, int]] = {}  # qubit -> the open two-qubit block it belongs to
    blocks: dict[tuple[int, int], QuantumCircuit] = {}

    def flush_single(q: int) -> None:
        m = single.pop(q, None)
        if m is None:
            return
        seq = _match_clifford(m)
        if seq is None:
            raise NonClifford(f"single-qubit run is not Clifford (qubit {q})")
        for g in seq:
            getattr(out, g)(q + offset)

    def close_block(pair: tuple[int, int]) -> None:
        blk = blocks.pop(pair)
        for q in pair:
            block_of.pop(q, None)
        try:
            cl = Clifford.from_operator(Operator(blk))
        except QiskitError as exc:
            raise NonClifford(f"two-qubit block is not Clifford (qubits {pair})") from exc
        out.compose(cl.to_circuit(), qubits=[pair[0] + offset, pair[1] + offset], inplace=True)

    for inst in qc.data:
        qs = [qc.find_bit(b).index for b in inst.qubits]
        if inst.operation.name == "barrier":
            continue
        if len(qs) == 1:
            q = qs[0]
            if q in block_of:
                pair = block_of[q]
                blocks[pair].append(inst.operation, [pair.index(q)])
            else:
                u = Operator(inst.operation).data
                single[q] = u @ single.get(q, np.eye(2, dtype=complex))
            continue
        if len(qs) != 2:
            raise NonClifford(f"{len(qs)}-qubit gate {inst.operation.name}")
        a, b = qs
        pair = block_of.get(a)
        if pair is None or pair != block_of.get(b):
            for q in (a, b):
                if q in block_of:
                    close_block(block_of[q])
                flush_single(q)
            pair = (a, b)
            blocks[pair] = QuantumCircuit(2)
            block_of[a] = block_of[b] = pair
        blocks[pair].append(inst.operation, [pair.index(a), pair.index(b)])
    for pair in list(blocks):
        close_block(pair)
    for q in list(single):
        flush_single(q)
    return out


def is_clifford_qasm(qasm: str) -> bool:
    from qiskit import QuantumCircuit

    try:
        to_clifford_circuit(QuantumCircuit.from_qasm_str(qasm))
    except NonClifford:
        return False
    return True


_PAULI = [
    np.eye(2, dtype=complex),
    np.array([[0, 1], [1, 0]], dtype=complex),
    np.array([[0, -1j], [1j, 0]], dtype=complex),
    np.diag([1, -1]).astype(complex),
]
_BITS = [(0, 0), (1, 0), (1, 1), (0, 1)]  # (x, z) bits of I, X, Y, Z
_IDX = {b: i for i, b in enumerate(_BITS)}
MAX_TERMS = 1 << 14


def _transfer(u: np.ndarray, k: int) -> list[list[tuple[int, complex]]]:
    """Heisenberg transfer of a k-qubit gate u: u^dag s u = sum c t (s, t are indices of k-qubit Paulis).

    For k=2 the index is s_a + 4 s_b and the matrix is kron(s_b, s_a) (qiskit little-endian).
    """
    def mat(idx: int) -> np.ndarray:
        if k == 1:
            return _PAULI[idx]
        return np.kron(_PAULI[idx // 4], _PAULI[idx % 4])

    dim = 2**k
    out = []
    for s in range(4**k):
        conj = u.conj().T @ mat(s) @ u
        terms = []
        for t in range(4**k):
            c = np.trace(mat(t).conj().T @ conj) / dim
            if abs(c) > 1e-12:
                terms.append((t, complex(c)))
        out.append(terms)
    return out


def _ops(qc) -> list[tuple]:
    """Compiled output -> [(qubits, transfer table)]; adjacent single-qubit gates are merged first."""
    from qiskit.quantum_info import Operator

    ops: list[tuple] = []
    pend: dict[int, np.ndarray] = {}
    cache: dict = {}

    def flush(q: int) -> None:
        m = pend.pop(q, None)
        if m is not None:
            ops.append(((q,), _transfer(m, 1)))

    for inst in qc.data:
        qs = tuple(qc.find_bit(b).index for b in inst.qubits)
        op = inst.operation
        if op.name == "barrier":
            continue
        if len(qs) == 1:
            pend[qs[0]] = Operator(op).data @ pend.get(qs[0], np.eye(2, dtype=complex))
            continue
        if len(qs) != 2:
            raise NonClifford(f"{len(qs)}-qubit gate {op.name}")
        for q in qs:
            flush(q)
        key = (op.name, tuple(float(p) for p in op.params))
        if key not in cache:
            cache[key] = _transfer(Operator(op).data, 2)
        ops.append((qs, cache[key]))
    for q in list(pend):
        flush(q)
    return ops


def _get(x: int, z: int, q: int) -> int:
    return _IDX[((x >> q) & 1, (z >> q) & 1)]


def _set(x: int, z: int, q: int, idx: int) -> tuple[int, int]:
    bx, bz = _BITS[idx]
    x = (x & ~(1 << q)) | (bx << q)
    z = (z & ~(1 << q)) | (bz << q)
    return x, z


def _propagate(terms: dict, ops: list[tuple]) -> dict:
    """terms: {(x, z): coef}; applies P -> g^dag P g in reverse circuit order."""
    for qs, table in reversed(ops):
        mask = 0
        for q in qs:
            mask |= 1 << q
        new: dict = {}
        for (x, z), c in terms.items():
            if not ((x | z) & mask):
                new[(x, z)] = new.get((x, z), 0) + c
                continue
            if len(qs) == 1:
                s = _get(x, z, qs[0])
            else:
                s = _get(x, z, qs[0]) + 4 * _get(x, z, qs[1])
            for t, ct in table[s]:
                if len(qs) == 1:
                    key = _set(x, z, qs[0], t)
                else:
                    xx, zz = _set(x, z, qs[0], t % 4)
                    key = _set(xx, zz, qs[1], t // 4)
                new[key] = new.get(key, 0) + c * ct
        terms = {k: v for k, v in new.items() if abs(v) > 1e-12}
        if len(terms) > MAX_TERMS:
            raise OverflowError(f"more than {MAX_TERMS} Pauli terms")
    return terms


def _pauli_terms(pauli, positions: list[int]) -> tuple[int, int, complex]:
    """qiskit Pauli (logical qubits) -> (x, z) masks on physical qubits and coefficient (Y is the
    standard Y matrix)."""
    label = pauli.to_label()
    coef = {"": 1, "-": -1, "i": 1j, "-i": -1j}[label[: len(label) - pauli.num_qubits]]
    body = label[len(label) - pauli.num_qubits :][::-1]  # body[j] belongs to logical qubit j
    x = z = 0
    for j, ch in enumerate(body):
        x, z = _set(x, z, positions[j], "IXYZ".index(ch))
    return x, z, coef


def verify(logical_qasm: str, result, topo) -> bool:
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Clifford, Pauli

    from compilation.metrics import _complete_layout

    logical = to_clifford_circuit(QuantumCircuit.from_qasm_str(logical_qasm))
    cliff = Clifford(logical)
    n, big_n = logical.num_qubits, topo.num_qubits
    init = _complete_layout(result.initial_layout, n, big_n)
    fin = _complete_layout(result.final_layout, n, big_n)
    ops = _ops(result.circuit)
    pos_init = {p: i for i, p in enumerate(init)}

    def expectation(terms: dict, ref: str, i: int | None) -> complex:
        """<psi0| (ref_P on reference qubit i) (x) sum c P |psi0>."""
        total = 0
        for (x, z), c in terms.items():
            val = c
            for q in range(big_n):
                p = _get(x, z, q)
                if q in pos_init:
                    want = "IXYZ".index(ref) if pos_init[q] == i else 0
                    if p != want:
                        val = 0
                        break
                elif p not in (0, 3):  # idle qubit |0>: only I and Z have expectation 1
                    val = 0
                    break
            total += val
        return total

    for i in range(n):
        for ref in ("X", "Z"):
            lab = ["I"] * n
            lab[n - 1 - i] = ref
            u_p = Pauli("".join(lab)).evolve(cliff, frame="s")  # U P U^dag
            x, z, c = _pauli_terms(u_p, fin)
            e = expectation(_propagate({(x, z): c}, ops), ref, i)
            if abs(e - 1) > 1e-6:
                return False
    for q in range(big_n):
        if q in fin:
            continue
        x, z = _set(0, 0, q, 3)
        if abs(expectation(_propagate({(x, z): 1}, ops), "I", None) - 1) > 1e-6:
            return False
    return True


def main() -> None:
    from compilation import metrics

    p = argparse.ArgumentParser()
    p.add_argument("result_dirs", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--compilers", help="only check these compilers (comma-separated)")
    args = p.parse_args()
    run_xl.register()

    df = pd.concat([pd.read_csv(Path(d) / "results.csv") for d in args.result_dirs])
    df = df[df.status.astype(str).str.startswith("ok")]
    if args.compilers:
        df = df[df.compiler.isin(args.compilers.split(","))]
    circs = {
        c.name: c
        for d in (run_xl.LARGE_DIR, run_xl.XL_DIR)
        for c in circuits.load_qasm_dir(d)
    }
    cliff = {name for name in df.circuit.unique() if is_clifford_qasm(circs[name].qasm)}
    print("Clifford circuits:", sorted(cliff), flush=True)

    rows = []
    for r in df[df.circuit.isin(cliff)].itertuples():
        circ = circs[r.circuit]
        topo = topologies.build(r.topology, circ.num_qubits)
        t0 = time.perf_counter()
        res = REGISTRY[r.compiler]().compile(circ.qasm, topo, int(r.seed))
        m = metrics.quality_metrics(res.circuit)
        same = int(m["n_2q"]) == int(r.n_2q) and int(m["depth"]) == int(r.depth)
        try:
            ok = verify(circ.qasm, res, topo)
            status = "equivalent" if ok else "NOT_EQUIVALENT"
        except (NonClifford, OverflowError) as exc:
            status = f"inconclusive: {exc}"
        row = {
            "basis": BASIS_NAME,
            "circuit": r.circuit,
            "topology": r.topology,
            "compiler": r.compiler,
            "seed": r.seed,
            "n_2q_recorded": int(r.n_2q),
            "n_2q_recompiled": int(m["n_2q"]),
            "same_as_recorded": same,
            "status": status,
            "seconds": round(time.perf_counter() - t0, 1),
        }
        print(row, flush=True)
        rows.append(row)
    pd.DataFrame(rows).to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
