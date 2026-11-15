"""Depth lower bound on the commutation DAG (optimality reference for trace-monoid scheduling).

Gates are (name, qubits, params). Commutation as in quspect's ``_schedule``: two gates commute strictly if on every
shared qubit both belong to the algebra {I, P} of the same Pauli P; maximal runs with the same axis on a qubit form a group.
All gate pairs between consecutive groups on a qubit are ordered; the gates of a group need distinct layers on that qubit.

Lower bound (job = gate or two-qubit block, duration p):
    est(j) = max_{q in j} C(previous group on q)
    C(group) = max_i ( r_(i) + sum_{k >= i} p_(k) )   (sorted by release time r; preemptive single machine with release times)
    LB     = max over all groups of C(group)
The plain critical path CP replaces C(group) by max_i (r_i + p_i) (no qubit resource).
Total depth: every gate has duration 1; two-qubit depth: two-qubit gates 1, single-qubit gates 0.
Block level (LB_block): maximal two-qubit blocks (two-qubit gates on a pair with the single-qubit gates between them,
partitioned as in quspect's ``_schedule._blocks``) are jobs of duration = ASAP depth inside the block (2q mode: number of
two-qubit gates); the axis on each qubit is decided by whether the block unitary commutes with Z / X / Y.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

Z, X, Y, NONE = 0, 1, 2, -1

AXES_1Q = {
    "rz": Z, "z": Z, "s": Z, "sdg": Z, "t": Z, "tdg": Z, "p": Z, "u1": Z,
    "x": X, "sx": X, "sxdg": X, "rx": X,
    "y": Y, "ry": Y,
    "id": None,  # identity: commutes with every axis, treated as Z (does not occur in outputs)
}
AXES_2Q = {"cz": (Z, Z), "cx": (Z, X), "rzz": (Z, Z), "cp": (Z, Z), "crz": (Z, NONE)}

_PAULI = [
    np.diag([1.0, -1.0]).astype(complex),
    np.array([[0, 1], [1, 0]], dtype=complex),
    np.array([[0, -1j], [1j, 0]], dtype=complex),
]

Gate = tuple[str, tuple[int, ...], tuple[float, ...]]


def gate_axes(g: Gate) -> tuple[int, ...]:
    name, qs, _ = g
    if len(qs) == 1:
        ax = AXES_1Q.get(name, NONE)
        return (Z if ax is None else ax,)
    if len(qs) == 2 and name in AXES_2Q:
        return AXES_2Q[name]
    return (NONE,) * len(qs)


def from_qiskit(qc) -> list[Gate]:  # noqa: ANN001
    out = []
    for inst in qc.data:
        name = inst.operation.name
        if name in ("barrier", "measure"):
            continue
        qs = tuple(qc.find_bit(q).index for q in inst.qubits)
        out.append((name, qs, tuple(float(p) for p in inst.operation.params)))
    return out


# ---------------------------------------------------------------------------
# depth (ASAP in the given order, no commutation; equal to qiskit's circuit.depth())
# ---------------------------------------------------------------------------
def asap_depth(gates: Sequence[Gate], two_qubit_only: bool = False) -> int:
    level: dict[int, int] = {}
    deepest = 0
    for _, qs, _ in gates:
        w = 1 if (not two_qubit_only or len(qs) == 2) else 0
        lv = max((level.get(q, 0) for q in qs), default=0) + w
        for q in qs:
            level[q] = lv
        deepest = max(deepest, lv)
    return deepest


# ---------------------------------------------------------------------------
# jobs and lower bounds
# ---------------------------------------------------------------------------
Job = tuple[tuple[int, ...], tuple[int, ...], int]  # (qubits, axes, duration)


def _completion(members: list[tuple[int, int]], resource: bool) -> int:
    if not members:
        return 0
    if not resource:
        return max(r + p for r, p in members)
    ms = sorted(members)
    best = 0
    tail = 0
    for r, p in reversed(ms):
        tail += p
        best = max(best, r + tail)
    return best


def lower_bound(jobs: Sequence[Job], resource: bool = True) -> int:
    prev_c: dict[int, int] = {}
    cur_axis: dict[int, int] = {}
    members: dict[int, list[tuple[int, int]]] = {}
    best = 0

    def close(q: int) -> None:
        nonlocal best
        c = max(prev_c.get(q, 0), _completion(members.pop(q, []), resource))
        prev_c[q] = c
        best = max(best, c)

    for qs, axes, p in jobs:
        for q, ax in zip(qs, axes):
            if q in members and (ax == NONE or cur_axis[q] == NONE or ax != cur_axis[q]):
                close(q)
            if q not in members:
                members[q] = []
                cur_axis[q] = ax
        est = max((prev_c.get(q, 0) for q in qs), default=0)
        for q in qs:
            members[q].append((est, p))
    for q in list(members):
        close(q)
    return best


def gate_jobs(gates: Sequence[Gate], two_qubit_only: bool = False) -> list[Job]:
    return [
        (qs, gate_axes(g), 1 if (not two_qubit_only or len(qs) == 2) else 0)
        for g in gates
        for qs in [g[1]]
    ]


# ---------------------------------------------------------------------------
# block-level jobs
# ---------------------------------------------------------------------------
def blocks(gates: Sequence[Gate]) -> list[list[int]]:
    """Maximal two-qubit blocks and single gates (rule of quspect's ``_schedule._blocks``)."""
    nodes: list[list[int]] = []
    pair: list[tuple[int, int] | None] = []
    open_block: dict[int, int] = {}
    pending: dict[int, list[int]] = {}

    def close(q: int) -> None:
        n = open_block.pop(q, None)
        if n is not None:
            a, b = pair[n]
            other = b if a == q else a
            if open_block.get(other) == n:
                del open_block[other]

    def flush(q: int) -> None:
        for i in pending.pop(q, []):
            nodes.append([i])
            pair.append(None)

    for idx, (_, qs, _) in enumerate(gates):
        if len(qs) == 1:
            pending.setdefault(qs[0], []).append(idx)
            continue
        if len(qs) == 2:
            a, b = qs
            n = open_block.get(a, -1)
            if n >= 0 and open_block.get(b, -1) == n:
                nodes[n] += sorted(pending.pop(a, []) + pending.pop(b, [])) + [idx]
                continue
            for q in qs:
                close(q)
                flush(q)
            nodes.append([idx])
            pair.append((a, b))
            open_block[a] = open_block[b] = len(nodes) - 1
            continue
        for q in qs:
            close(q)
            flush(q)
        nodes.append([idx])
        pair.append(None)
    for q in sorted(pending):
        flush(q)
    return nodes


def _matrix(g: Gate) -> np.ndarray:
    from qiskit.circuit.library import get_standard_gate_name_mapping

    name, qs, params = g
    gate = get_standard_gate_name_mapping()[name]
    if params:
        gate = type(gate)(*params)
    return np.asarray(gate.to_matrix(), dtype=complex)


_MCACHE: dict[tuple, np.ndarray] = {}


def _embed(g: Gate, a: int, b: int) -> np.ndarray:
    """4x4 matrix with qubit a as the high factor (only used to decide commutation)."""
    key = (g[0], g[2], tuple(0 if q == a else 1 for q in g[1]))
    m = _MCACHE.get(key)
    if m is not None:
        return m
    u = _matrix(g)
    if len(g[1]) == 1:
        m = np.kron(u, np.eye(2)) if g[1][0] == a else np.kron(np.eye(2), u)
    else:
        # qiskit is little-endian: matrix basis |q1 q0>, q0 = g[1][0]; convert to |a b> (a high)
        if g[1] == (a, b):  # q0=a, q1=b -> basis |b a>, exchange needed
            perm = [0, 2, 1, 3]
            m = u[np.ix_(perm, perm)]
        else:  # q0=b, q1=a -> basis |a b>
            m = u
    _MCACHE[key] = m
    return m


def block_axes(gates: Sequence[Gate], members: Sequence[int]) -> tuple[int, int]:
    a, b = next(gates[i][1] for i in members if len(gates[i][1]) == 2)
    u = np.eye(4, dtype=complex)
    for i in members:
        u = _embed(gates[i], a, b) @ u
    out = []
    for slot in (0, 1):
        found = NONE
        for code, p in enumerate(_PAULI):
            op = np.kron(p, np.eye(2)) if slot == 0 else np.kron(np.eye(2), p)
            if np.abs(op @ u - u @ op).max() < 1e-9:
                found = code
                break
        out.append(found)
    return out[0], out[1]


def block_jobs(gates: Sequence[Gate], two_qubit_only: bool = False) -> list[Job]:
    jobs: list[Job] = []
    for node in blocks(gates):
        if len(node) == 1:
            g = gates[node[0]]
            jobs.append((g[1], gate_axes(g), 1 if (not two_qubit_only or len(g[1]) == 2) else 0))
            continue
        sub = [gates[i] for i in node]
        a, b = next(g[1] for g in sub if len(g[1]) == 2)
        dur = asap_depth(sub, two_qubit_only)
        jobs.append(((a, b), block_axes(gates, node), dur))
    return jobs


def bounds(gates: Sequence[Gate]) -> dict[str, int]:
    """depth / depth_2q and all lower bounds."""
    out: dict[str, int] = {}
    for tag, two in (("", False), ("_2q", True)):
        out["depth" + tag] = asap_depth(gates, two)
        gj = gate_jobs(gates, two)
        out["cp_gate" + tag] = lower_bound(gj, resource=False)
        out["lb_gate" + tag] = lower_bound(gj, resource=True)
        bj = block_jobs(gates, two)
        out["lb_block" + tag] = lower_bound(bj, resource=True)
        out["lb" + tag] = min(out["lb_gate" + tag], out["lb_block" + tag])
    return out
