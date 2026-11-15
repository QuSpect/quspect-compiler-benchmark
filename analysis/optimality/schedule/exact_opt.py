"""Exact minimum depth of the gate-level commutation class on small instances (time-indexed MILP, scipy.optimize.milp / HiGHS).

Object: the input of quspect's scheduler (quspect_O3_presched: same gates, order before scheduling). Feasible solutions =
all orders reachable by exchanging strictly commuting gates (linear extensions of the gate-level trace monoid). Block-level
commutation is outside the model, so the quspect output can be below this optimum. Variables x[g,t] (gate g starts in layer t);
precedence between gates of consecutive groups on a qubit, S_j >= S_i + p_i; resource: at most one gate of duration 1 per qubit
and layer; objective: makespan. Total depth: p = 1; two-qubit depth: p = [gate is a two-qubit gate]. The upper bound is the depth
before scheduling; time windows come from forward and backward critical paths. Limit per case: --time-limit seconds.

Usage (repository root): python analysis/optimality/schedule/exact_opt.py   (reads bounds.csv, writes exact_opt.csv)
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import lower_bound as L  # noqa: E402


def dependencies(gates):  # noqa: ANN001, ANN201
    """All gate pairs (i, j) between consecutive groups on a qubit; i must precede j."""
    edges = set()
    groups: dict[int, list[list[int]]] = {}
    axis: dict[int, int] = {}
    for idx, g in enumerate(gates):
        for q, ax in zip(g[1], L.gate_axes(g)):
            gs = groups.setdefault(q, [])
            if gs and ax != L.NONE and axis[q] == ax:
                gs[-1].append(idx)
            else:
                gs.append([idx])
                axis[q] = ax
    for gs in groups.values():
        for a, b in zip(gs, gs[1:]):
            for i in a:
                for j in b:
                    edges.add((i, j))
    return sorted(edges)


def solve(gates, two: bool, time_limit: float):  # noqa: ANN001, ANN201
    n = len(gates)
    p = [1 if (not two or len(g[1]) == 2) else 0 for g in gates]
    edges = dependencies(gates)
    succ = [[] for _ in range(n)]
    pred = [[] for _ in range(n)]
    for i, j in edges:
        succ[i].append(j)
        pred[j].append(i)
    est = [0] * n
    for j in range(n):  # all precedence edges have i < j (original order)
        for i in pred[j]:
            est[j] = max(est[j], est[i] + p[i])
    tail = [0] * n
    for i in range(n - 1, -1, -1):
        for j in succ[i]:
            tail[i] = max(tail[i], p[j] + tail[j])
    ub = L.asap_depth(gates, two)
    lb = L.lower_bound(L.gate_jobs(gates, two))
    if lb == ub:
        return ub, ub, "trivial", 0.0
    win = [(est[g], ub - p[g] - tail[g]) for g in range(n)]
    var = {}
    for g, (a, b) in enumerate(win):
        for t in range(a, b + 1):
            var[g, t] = len(var)
    C = len(var)
    nv = C + 1
    rows, cols, vals, lo, hi = [], [], [], [], []
    r = 0

    def add(entries, lo_, hi_):  # noqa: ANN001
        nonlocal r
        for c, v in entries:
            rows.append(r)
            cols.append(c)
            vals.append(v)
        lo.append(lo_)
        hi.append(hi_)
        r += 1

    for g, (a, b) in enumerate(win):
        add([(var[g, t], 1.0) for t in range(a, b + 1)], 1, 1)
        add([(var[g, t], float(t)) for t in range(a, b + 1)] + [(C, -1.0)], -np.inf, -p[g])
    for i, j in edges:
        e = [(var[j, t], float(t)) for t in range(win[j][0], win[j][1] + 1)]
        e += [(var[i, t], -float(t)) for t in range(win[i][0], win[i][1] + 1)]
        add(e, p[i], np.inf)
    byq: dict[tuple[int, int], list[int]] = {}
    for g in range(n):
        if p[g] == 0:
            continue
        for q in gates[g][1]:
            for t in range(win[g][0], win[g][1] + 1):
                byq.setdefault((q, t), []).append(var[g, t])
    for cs in byq.values():
        if len(cs) > 1:
            add([(c, 1.0) for c in cs], -np.inf, 1)
    A = coo_matrix((vals, (rows, cols)), shape=(r, nv)).tocsr()
    cost = np.zeros(nv)
    cost[C] = 1
    integ = np.ones(nv)
    integ[C] = 0
    t0 = time.perf_counter()
    res = milp(
        cost,
        constraints=LinearConstraint(A, lo, hi),
        integrality=integ,
        bounds=Bounds(np.zeros(nv), np.r_[np.ones(C), ub]),
        options={"time_limit": time_limit, "disp": False},
    )
    sec = time.perf_counter() - t0
    if res.x is None:
        return None, lb, f"no_solution({res.status})", sec
    best = int(round(res.fun))
    bound = getattr(res, "mip_dual_bound", None)
    dual = int(np.ceil(bound - 1e-6)) if bound is not None and np.isfinite(bound) else lb
    status = "optimal" if res.status == 0 else f"limit({res.status})"
    return best, max(dual, lb), status, sec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-gates", type=int, default=400)
    ap.add_argument("--time-limit", type=float, default=120)
    args = ap.parse_args()
    rows = list(csv.DictReader((HERE / "bounds.csv").open()))
    out = []
    for r in sorted(rows, key=lambda r: int(r["quspect_O3_presched.n_gates"])):
        if int(r["quspect_O3_presched.n_gates"]) > args.max_gates:
            continue
        with gzip.open(HERE / "qasm" / "quspect_O3_presched" / f"{r['case']}.qasm.gz", "rt") as f:
            gates = L.from_qiskit(QuantumCircuit.from_qasm_str(f.read()))
        rec = {"case": r["case"], "suite": r["suite"], "kind": r["kind"], "n_gates": len(gates)}
        for tag, two in (("", False), ("_2q", True)):
            best, dual, status, sec = solve(gates, two, args.time_limit)
            rec.update({f"opt{tag}": best, f"dual{tag}": dual, f"status{tag}": status, f"sec{tag}": round(sec, 1),
                        f"quspect{tag}": int(r[f"quspect_O3.depth{tag}"]),
                        f"lb_gate{tag}": int(r[f"quspect_O3_presched.lb_gate{tag}"]),
                        f"presched{tag}": int(r[f"quspect_O3_presched.depth{tag}"])})
        out.append(rec)
        print(json.dumps(rec), file=sys.stderr, flush=True)
    keys = list(out[0])
    with (HERE / "exact_opt.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
