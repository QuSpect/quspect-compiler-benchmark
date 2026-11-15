"""Compare five orientations on every instance recorded by capture.py.

(a) no flips, x=0; (b) greedy: first-improvement hill climbing over single CX flips from x=0 (exact model energy);
(c) quspect local only (``_minimize_local`` on the original circuit, with its own local flip sweeps);
(d) quspect Lagrangian (C++ kernel with default parameters: beam 4, 40 iterations); (e) ILP optimum (model.solve_ilp).

Energies: the exact chain DP model (no pruning) and the beam=4 model of the kernel.
Actual single-qubit gates: ``_gauge._minimize_local`` on the flipped circuit, with "fixed orientation" (local flip
sweeps off, ``_SWEEPS=0``) and "default" (local sweeps afterwards); quspect as shipped takes
min(default(c), default(d)).

Usage: tar xzf instances.tar.gz; PYTHONPATH=$QUSPECT_PATH:<repository root>:. python evaluate.py --jobs 5   (in this directory)
"""

from __future__ import annotations

import argparse
import json
import pickle
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
GREEDY_MAX_CX = 1500


def n1q(circ) -> int:  # noqa: ANN001
    return sum(1 for i in circ.instructions if i.is_gate and len(i.qubits) == 1)


def real_counts(c, one_qubit, prob, flip):  # noqa: ANN001, ANN201
    from quspect.transpiler import _gauge as G

    rc = G._reverse_cx(c, {prob.cx_instr[g] for g, f in enumerate(flip) if f}) if any(flip) else c
    old = G._SWEEPS
    try:
        G._SWEEPS = 0
        fixed = n1q(G._minimize_local(rc, frozenset(one_qubit)))
    finally:
        G._SWEEPS = old
    default = n1q(G._minimize_local(rc, frozenset(one_qubit)))
    return fixed, default


def eval_file(path: str, time_limit: float) -> list[dict]:
    from model import energy_exact, extract, greedy, kernel, native_for, solve_ilp
    from quspect.transpiler import _gauge as G

    rows = []
    insts = pickle.load(open(path, "rb"))
    for k, inst in enumerate(insts):
        c = inst["circuit"]
        oq = inst["one_qubit"]
        prob = extract(c)
        row = {"file": Path(path).stem, "idx": k}
        if prob is None or prob.num_gates == 0:
            row["skip"] = "unsupported"
            rows.append(row)
            continue
        nat = native_for(oq)
        m = prob.num_gates
        row.update(n_cx=m, n_wires=len(prob.wires), n_1q_in=n1q(c))
        t0 = time.perf_counter()
        flip_l, e4_l, e4_0, dual4, iters = kernel(prob, nat)
        row["t_lagr"] = round(time.perf_counter() - t0, 4)
        flip_l = [int(f) for f in flip_l]
        row.update(e4_zero=e4_0, e4_lagr=e4_l, dual4=dual4, iters=iters)
        row["capture_match"] = sorted(g for g, f in enumerate(flip_l) if f) == sorted(inst["flipped"])
        cache: dict = {}
        zero = [0] * m
        row["e_zero"] = energy_exact(prob, nat, zero, cache)
        row["e_lagr"] = energy_exact(prob, nat, flip_l, cache)
        if m <= GREEDY_MAX_CX:
            t0 = time.perf_counter()
            flip_g, e_g = greedy(prob, nat, cache)
            row.update(e_greedy=e_g, t_greedy=round(time.perf_counter() - t0, 2))
        else:
            flip_g = None
        try:
            ex = solve_ilp(prob, nat, time_limit)
            row.update(
                ilp_status=ex.status,
                e_opt=ex.opt,
                ilp_bound=ex.bound,
                lp_bound=ex.lp,
                t_ilp=round(ex.seconds, 2),
                ilp_vars=ex.nvars,
            )
            flip_o = ex.flip
            if flip_o is not None:
                row["e_opt_check"] = energy_exact(prob, nat, flip_o, cache)
        except Exception as exc:  # noqa: BLE001
            row["ilp_status"] = "error: " + repr(exc)[:200]
            flip_o = None
        # actual single-qubit gates
        row["r_zero_fixed"], row["r_zero_default"] = real_counts(c, oq, prob, zero)
        row["r_lagr_fixed"], row["r_lagr_default"] = real_counts(c, oq, prob, flip_l)
        if flip_g is not None:
            row["r_greedy_fixed"], row["r_greedy_default"] = real_counts(c, oq, prob, flip_g)
        if flip_o is not None:
            row["r_opt_fixed"], row["r_opt_default"] = real_counts(c, oq, prob, flip_o)
        row["r_quspect"] = min(row["r_zero_default"], row["r_lagr_default"])
        # check against the real quspect call: minimize_single_qubit_gates(global_orientation=True)
        row["r_quspect_api"] = n1q(G.minimize_single_qubit_gates(c, frozenset(oq), global_orientation=True))
        rows.append(row)
    return rows


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--jobs", type=int, default=5)
    p.add_argument("--time-limit", type=float, default=600.0)
    p.add_argument("--only", default=None)
    args = p.parse_args()
    files = sorted(str(f) for f in (HERE / "instances").glob("*.pkl"))
    if args.only:
        files = [f for f in files if args.only in f]
    out = HERE / "results.jsonl"
    done = set()
    if out.exists():
        done = {json.loads(line)["file"] for line in out.read_text().splitlines()}
    files = [f for f in files if Path(f).stem not in done]
    # large files first
    files.sort(key=lambda f: -Path(f).stat().st_size)
    with ProcessPoolExecutor(args.jobs) as ex:
        futs = {ex.submit(eval_file, f, args.time_limit): f for f in files}
        for fut in as_completed(futs):
            f = futs[fut]
            try:
                rows = fut.result()
            except Exception as exc:  # noqa: BLE001
                rows = [{"file": Path(f).stem, "error": repr(exc)[:300]}]
            with open(out, "a") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
            print(Path(f).stem, len(rows), flush=True)


if __name__ == "__main__":
    main()
