"""Exact model of the CX orientation problem: state graphs of the per-wire chain DP + integer program.

The cost model is that of quspect's C++ kernel ``_cx_orientation`` (cpp/src/transpiler/cx_orientation.cpp):
the cost f_w(x|_w) of wire w is a shortest path along the wire with state = (orientation of the CX on the left,
carried rotation axis, carried angle); the options of every run are those of the kernel's ``RunOptions``, and the
run score is 2 x gates + 1 x [non-empty] (gate count from ``FastLength``). The only difference is that nothing is
pruned here (the kernel keeps beam=4 states per orientation), so f_w is the exact minimum of the model; carried
angles are deduplicated mod 2 pi (Rot(phi + 2 pi) = -Rot(phi), same score).
min_x sum_w f_w(x|_w) as an ILP: the state graph of every wire is a DAG with a unit flow from source to sink;
the binary variable x_g of a CX equals the flow on the edges "this CX reversed" on each of its two wires.
The flow polytope of a wire is integral, so the LP relaxation equals the optimal Lagrangian dual of the exact chain DP.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np

SQ = math.sqrt(0.5)
H = np.array([[SQ, SQ], [SQ, -SQ]], dtype=complex)
I2 = np.eye(2, dtype=complex)
AX_Z, AX_X, AX_NONE = 0, 1, -1
FALLBACK_LEN = 5
ANGLE_TOL = 1e-9
TWO_PI = 2 * math.pi


def native_for(one_qubit):  # noqa: ANN001, ANN202
    from quspect.transpiler._gauge import _LengthModel, _native_kernels

    length = _LengthModel(frozenset(one_qubit))
    native = _native_kernels(length)
    assert native is not None
    return native


@dataclass
class Problem:
    """Preparation of the input of ``orient_cx_gates`` (same extraction logic)."""

    num_gates: int
    wires: list[int]
    wire_gates: list[list[int]]
    wire_ctrl: list[list[int]]
    wire_runs: list[list[np.ndarray]]
    cx_instr: list[int]


def extract(circuit) -> Problem | None:  # noqa: ANN001
    from quspect.gates._matrix_utils import gate_matrix

    cx_instr: list[int] = []
    wg: dict[int, list[int]] = {}
    wc: dict[int, list[int]] = {}
    wr: dict[int, list[np.ndarray]] = {}
    cur: dict[int, np.ndarray] = {}
    for idx, ins in enumerate(circuit.instructions):
        if not ins.is_gate or ins.gate is None:
            return None
        if len(ins.qubits) == 1:
            m = np.asarray(gate_matrix(ins.gate), dtype=complex)
            q = ins.qubits[0]
            cur[q] = m @ cur[q] if q in cur else m
            continue
        if ins.gate.name != "cx":
            return None
        g = len(cx_instr)
        cx_instr.append(idx)
        for pos, q in enumerate(ins.qubits):
            wr.setdefault(q, []).append(cur.pop(q, I2))
            wg.setdefault(q, []).append(g)
            wc.setdefault(q, []).append(1 if pos == 0 else 0)
    wires = sorted(wg)
    for q in wires:
        wr[q].append(cur.pop(q, I2))
    return Problem(
        len(cx_instr),
        wires,
        [wg[q] for q in wires],
        [wc[q] for q in wires],
        [wr[q] for q in wires],
        cx_instr,
    )


def kernel(prob: Problem, native, beam: int = 4, iterations: int = 40):  # noqa: ANN001, ANN201
    """Call quspect's C++ kernel: (flip, energy, initial_energy, dual, iterations)."""
    runs = np.array([m for rs in prob.wire_runs for m in rs], dtype=complex)
    return native.core._cx_orientation(
        native.model,
        prob.num_gates,
        prob.wire_gates,
        [list(c) for c in prob.wire_ctrl],
        runs.reshape(-1, 2, 2),
        beam,
        2,
        1,
        iterations,
    )


class WireModel:
    """Chain DP of one wire (no pruning)."""

    def __init__(self, runs: list[np.ndarray], ctrl: list[int], native) -> None:  # noqa: ANN001
        self.runs = runs
        self.ctrl = ctrl
        self.n = len(ctrl)
        self.native = native
        self.memo: dict = {}
        self.rot_cache: dict = {}

    def score(self, m: np.ndarray) -> int:
        n = int(self.native.core._gauge_lengths(self.native.model, m.reshape(1, 2, 2))[0])
        if n < 0:
            n = FALLBACK_LEN
        return 2 * n + (1 if n > 0 else 0)

    def rot(self, axis: int, phi: float) -> np.ndarray:
        return np.asarray(self.native.core._gauge_rotations([axis], [phi])[0])

    def options(self, j: int, flip: int, axis: int, phi: float, right: int) -> list[tuple[float, int]]:
        key = (j, flip, axis, phi, right)
        hit = self.memo.get(key)
        if hit is not None:
            return hit
        axis_out = AX_NONE if right < 0 else (AX_Z if (self.ctrl[j] == 1) != (right == 1) else AX_X)
        base = self.runs[j]
        if flip == 1:
            base = base @ H
        if axis != AX_NONE and phi != 0.0:
            base = base @ self.rot(axis, phi)
        if right == 1:
            base = H @ base
        opts = [(0.0, self.score(base))]
        if axis_out != AX_NONE:
            z = base if axis_out == AX_Z else H @ base @ H
            counts, angles = self.native.core._gauge_leading_angles(z.reshape(1, 2, 2))
            for k in range(int(counts[0])):
                a = float(angles[0, k])
                if not math.isfinite(a) or abs(a) < ANGLE_TOL:
                    continue
                rest = self.rot(axis_out, -a) @ base
                opts.append((a, self.score(rest)))
        self.memo[key] = opts
        return opts

    @staticmethod
    def _pkey(phi: float) -> int:
        if phi == 0.0:
            return 0
        t = phi % TWO_PI
        k = round(t / ANGLE_TOL)
        if k >= round(TWO_PI / ANGLE_TOL):
            k = 0
        return k

    def _axis_out(self, j: int, right: int) -> int:
        if right < 0:
            return AX_NONE
        return AX_Z if (self.ctrl[j] == 1) != (right == 1) else AX_X

    def cost_fixed(self, bits: list[int]) -> int:
        """Exact minimum cost for a fixed orientation (one bit per CX along the wire)."""
        states = {(-1, AX_NONE, 0): (0, 0.0)}  # key -> (cost, phi)
        for j in range(self.n + 1):
            right = bits[j] if j < self.n else -1
            ax = self._axis_out(j, right)
            nxt: dict = {}
            for (flip, axis, _), (c, phi) in states.items():
                for a, s in self.options(j, flip, axis, phi, right):
                    k = (right, ax, self._pkey(a))
                    if k not in nxt or c + s < nxt[k][0]:
                        nxt[k] = (c + s, a)
            states = nxt
        return min(c for c, _ in states.values())

    def graph(self, cap: int = 20000):  # noqa: ANN201
        """Full state graph with free orientations: nodes of layer j and edges (src, dst, cost, right)."""
        layers = [{(-1, AX_NONE, 0): 0.0}]  # key -> phi (first representative)
        edges: list[list[tuple[int, int, int, int]]] = []
        for j in range(self.n + 1):
            rights = (0, 1) if j < self.n else (-1,)
            cur = layers[-1]
            keys = list(cur)
            index_next: dict = {}
            e: list[tuple[int, int, int, int]] = []
            for si, key in enumerate(keys):
                flip, axis, _ = key
                phi = cur[key]
                for right in rights:
                    ax = self._axis_out(j, right)
                    for a, s in self.options(j, flip, axis, phi, right):
                        k = (right, ax, self._pkey(a))
                        if k not in index_next:
                            index_next[k] = a
                        e.append((si, k, s, right))
            order = {k: i for i, k in enumerate(index_next)}
            e = [(si, order[k], s, r) for si, k, s, r in e]
            if len(order) > cap:
                raise RuntimeError(f"state cap exceeded: {len(order)}")
            layers.append(index_next)
            edges.append(e)
        return [len(L) for L in layers], edges


@dataclass
class ExactResult:
    status: str
    opt: float | None
    bound: float | None
    lp: float | None
    flip: list[int] | None
    seconds: float
    nvars: int = 0
    extra: dict = field(default_factory=dict)


def solve_ilp(prob: Problem, native, time_limit: float = 600.0) -> ExactResult:  # noqa: ANN001
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix

    t0 = time.perf_counter()
    ng = prob.num_gates
    costs: list[float] = []
    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    rhs: list[float] = []
    nrow = 0
    var = ng  # the first ng variables are x_g
    for w in range(len(prob.wires)):
        wm = WireModel(prob.wire_runs[w], prob.wire_ctrl[w], native)
        sizes, edges = wm.graph()
        # node rows: supply 1 at the source of layer 0; conservation at the inner nodes of layers 1..n; the last layer flows to the (implicit) sink
        node_row: list[list[int]] = []
        for L, sz in enumerate(sizes):
            if L == len(sizes) - 1:
                node_row.append([-1] * sz)
                continue
            node_row.append(list(range(nrow, nrow + sz)))
            for _ in range(sz):
                rhs.append(1.0 if L == 0 else 0.0)
            nrow += sz
        # linking rows, one per CX position: sum y(right=1) - x_g = 0
        link_row = list(range(nrow, nrow + wm.n))
        for j in range(wm.n):
            rows.append(link_row[j])
            cols.append(prob.wire_gates[w][j])
            vals.append(-1.0)
            rhs.append(0.0)
        nrow += wm.n
        for j, e in enumerate(edges):
            for si, di, s, r in e:
                v = var
                var += 1
                costs.append(float(s))
                rows.append(node_row[j][si])  # out of the source node: +1
                cols.append(v)
                vals.append(1.0)
                if node_row[j + 1][di] >= 0:  # into the target node: -1
                    rows.append(node_row[j + 1][di])
                    cols.append(v)
                    vals.append(-1.0)
                if r == 1:
                    rows.append(link_row[j])
                    cols.append(v)
                    vals.append(1.0)
    nvar = var
    c = np.zeros(nvar)
    c[ng:] = costs
    A = coo_matrix((vals, (rows, cols)), shape=(nrow, nvar)).tocsr()
    b = np.array(rhs)
    cons = LinearConstraint(A, b, b)
    integrality = np.zeros(nvar)
    integrality[:ng] = 1
    bounds = Bounds(np.zeros(nvar), np.ones(nvar))
    build = time.perf_counter() - t0
    lp = milp(c, constraints=cons, bounds=bounds, options={"time_limit": time_limit})
    lp_val = float(lp.fun) if lp.x is not None else None
    left = max(1.0, time_limit - (time.perf_counter() - t0))
    res = milp(
        c,
        constraints=cons,
        integrality=integrality,
        bounds=bounds,
        options={"time_limit": left, "mip_rel_gap": 0.0},
    )
    sec = time.perf_counter() - t0
    flip = None
    if res.x is not None:
        flip = [int(round(v)) for v in res.x[:ng]]
    bound = getattr(res, "mip_dual_bound", None)
    status = "optimal" if res.status == 0 else ("time_limit" if res.status == 1 else f"status{res.status}")
    return ExactResult(
        status,
        float(res.fun) if res.x is not None else None,
        float(bound) if bound is not None else None,
        lp_val,
        flip,
        sec,
        nvar,
        {"build_s": round(build, 2), "rows": nrow},
    )


def energy_exact(prob: Problem, native, flip: list[int], cache: dict | None = None) -> int:  # noqa: ANN001
    total = 0
    for w in range(len(prob.wires)):
        bits = tuple(flip[g] for g in prob.wire_gates[w])
        key = (w, bits)
        if cache is not None and key in cache:
            total += cache[key]
            continue
        wm = cache.get(("wm", w)) if cache is not None else None
        if wm is None:
            wm = WireModel(prob.wire_runs[w], prob.wire_ctrl[w], native)
            if cache is not None:
                cache[("wm", w)] = wm
        v = wm.cost_fixed(list(bits))
        if cache is not None:
            cache[key] = v
        total += v
    return total


def greedy(prob: Problem, native, cache: dict) -> tuple[list[int], int]:  # noqa: ANN001
    """First-improvement hill climbing over single CX flips, from no flips, until no improvement."""
    flip = [0] * prob.num_gates
    gate_wires: list[list[int]] = [[] for _ in range(prob.num_gates)]
    for w, gs in enumerate(prob.wire_gates):
        for g in gs:
            gate_wires[g].append(w)

    def wcost(w: int) -> int:
        bits = tuple(flip[g] for g in prob.wire_gates[w])
        key = (w, bits)
        if key not in cache:
            wm = cache.get(("wm", w))
            if wm is None:
                wm = cache[("wm", w)] = WireModel(prob.wire_runs[w], prob.wire_ctrl[w], native)
            cache[key] = wm.cost_fixed(list(bits))
        return cache[key]

    cur = sum(wcost(w) for w in range(len(prob.wires)))
    improved = True
    while improved:
        improved = False
        for g in range(prob.num_gates):
            before = sum(wcost(w) for w in gate_wires[g])
            flip[g] ^= 1
            after = sum(wcost(w) for w in gate_wires[g])
            if after < before:
                cur += after - before
                improved = True
            else:
                flip[g] ^= 1
    return flip, cur
