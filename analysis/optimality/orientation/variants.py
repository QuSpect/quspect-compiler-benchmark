"""Supplement: is the Lagrangian gap due to the beam approximation or to the dual method itself?

On the instances proved optimal by the ILP, the same C++ kernel is re-run with beam 64 (chain DP almost exact) x
40 / 400 iterations and beam 4 x 400 iterations, and the Lagrangian solution is improved by greedy single-flip
hill climbing. All are scored by the exact model energy and the actual single-qubit gates at fixed orientation. Output: variants.jsonl.
"""

from __future__ import annotations

import json
import pickle
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIGS = {"b64_i40": (64, 40), "b4_i400": (4, 400), "b64_i400": (64, 400)}


def climb(prob, nat, flip, cache):  # noqa: ANN001, ANN201
    from model import WireModel

    flip = list(flip)
    gw: list[list[int]] = [[] for _ in range(prob.num_gates)]
    for w, gs in enumerate(prob.wire_gates):
        for g in gs:
            gw[g].append(w)

    def wc(w: int) -> int:
        key = (w, tuple(flip[g] for g in prob.wire_gates[w]))
        if key not in cache:
            wm = cache.get(("wm", w))
            if wm is None:
                wm = cache[("wm", w)] = WireModel(prob.wire_runs[w], prob.wire_ctrl[w], nat)
            cache[key] = wm.cost_fixed(list(key[1]))
        return cache[key]

    improved = True
    while improved:
        improved = False
        for g in range(prob.num_gates):
            b = sum(wc(w) for w in gw[g])
            flip[g] ^= 1
            if sum(wc(w) for w in gw[g]) < b:
                improved = True
            else:
                flip[g] ^= 1
    return flip


def run(file: str, idxs: list[int]) -> list[dict]:
    from evaluate import real_counts
    from model import energy_exact, extract, kernel, native_for

    insts = pickle.load(open(HERE / "instances" / f"{file}.pkl", "rb"))
    out = []
    for k in idxs:
        inst = insts[k]
        prob = extract(inst["circuit"])
        nat = native_for(inst["one_qubit"])
        cache: dict = {}
        row = {"file": file, "idx": k}
        for name, (beam, it) in CONFIGS.items():
            flip = [int(f) for f in kernel(prob, nat, beam=beam, iterations=it)[0]]
            row[f"e_{name}"] = energy_exact(prob, nat, flip, cache)
            row[f"r_{name}_fixed"] = real_counts(inst["circuit"], inst["one_qubit"], prob, flip)[0]
        if prob.num_gates <= 1500:
            flip = [int(f) for f in kernel(prob, nat)[0]]
            flip = climb(prob, nat, flip, cache)
            row["e_lagr_climb"] = energy_exact(prob, nat, flip, cache)
            row["r_lagr_climb_fixed"] = real_counts(inst["circuit"], inst["one_qubit"], prob, flip)[0]
        out.append(row)
    return out


def main() -> None:
    rows = [json.loads(line) for line in (HERE / "results.jsonl").read_text().splitlines()]
    todo: dict[str, list[int]] = {}
    for r in rows:
        if r.get("ilp_status") == "optimal":
            todo.setdefault(r["file"], []).append(r["idx"])
    outp = HERE / "variants.jsonl"
    outp.write_text("")
    with ProcessPoolExecutor(5) as ex:
        futs = [ex.submit(run, f, i) for f, i in todo.items()]
        for fut in as_completed(futs):
            with open(outp, "a") as fh:
                for r in fut.result():
                    fh.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main()
