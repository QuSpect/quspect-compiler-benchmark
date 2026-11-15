"""Summarize results/*.jsonl into results/summary.csv and the tables of results/summary_tables.txt.

Usage (repository root)::

    python analysis/optimality/kendall/summarize.py > analysis/optimality/kendall/results/summary_tables.txt
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE / "results"


def load(name):
    p = R / name
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


models = {(r["n"], r["seed"]): r for r in load("models.jsonl")}
twoqan = {(r["n"], r["seed"]): r for r in load("twoqan.jsonl")}
comp = defaultdict(dict)
for r in load("compile.jsonl"):
    comp[(r["n"], r["seed"])][r["compiler"]] = r

rows = []
for key in sorted(models):
    m = models[key]
    B = m["blocks"]
    row = {"n": key[0], "seed": key[1], "blocks": B}
    for c in ("quspect_O3", "qiskit_O3", "tket_O2"):
        r = comp[key].get(c, {})
        row[c] = r.get("n_2q") if str(r.get("status", "")).startswith("ok") else None
    row["quspect_paid_eq"] = row["quspect_O3"] / 3 - B if row["quspect_O3"] else None
    row["quspect_selected"] = comp[key].get("quspect_O3", {}).get("selected", "")
    for k in ("dp_opt", "async_opt", "greedy", "midpoint", "network_ub"):
        row[k] = m.get(k)
    row["twoqan_paid"] = twoqan.get(key, {}).get("twoqan_paid")
    for k in ("dp_opt", "greedy", "midpoint", "twoqan_paid"):
        row[f"cz_{k}"] = 3 * (B + row[k]) if row[k] is not None else None
    rows.append(row)

with (R / "summary.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


def gm(xs):
    xs = [x for x in xs if x]
    return math.exp(sum(map(math.log, xs)) / len(xs)) if xs else float("nan")


print("Quantum-volume circuits on a line, CZ basis. Paid SWAPs are sums over the instances; \"paid equivalent\" of a\n"
      "compiler = two-qubit gates / 3 - blocks. Ratios are geometric means.\n")
print("| n | instances | blocks (mean) | aligned DP optimum, paid SWAPs | quspect O3, paid equivalent | Qiskit O3, paid equivalent | per-layer exact (greedy) | midpoint odd-even network | 2QAN per layer | quspect CZ / DP CZ | Qiskit O3 / quspect | tket O2 / quspect | per-layer exact / DP | 1 - DP / per-layer exact |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
by_n = defaultdict(list)
for r in rows:
    by_n[r["n"]].append(r)
for n, rs in sorted(by_n.items()):
    def s(k):
        v = [r[k] for r in rs]
        return sum(v) if all(x is not None for x in v) else "-"
    dpr = gm([r["quspect_O3"] / r["cz_dp_opt"] for r in rs if r["cz_dp_opt"]]) if rs[0]["cz_dp_opt"] else None
    qk = gm([r["qiskit_O3"] / r["quspect_O3"] for r in rs])
    tk = gm([r["tket_O2"] / r["quspect_O3"] for r in rs])
    print(
        f"| {n} | {len(rs)} | {sum(r['blocks'] for r in rs)/len(rs):.1f} | {s('dp_opt')} | "
        f"{sum(r['quspect_paid_eq'] for r in rs):.0f} | {sum(r['qiskit_O3'] / 3 - r['blocks'] for r in rs):.0f} | {s('greedy')} | {s('midpoint')} | {s('twoqan_paid')} | "
        f"{'-' if dpr is None else f'{dpr:.4f}'} | {qk:.3f} | {tk:.3f} | "
        + ("- | - |" if dpr is None else f"{s('greedy') / s('dp_opt'):.3f} | {100 * (1 - s('dp_opt') / s('greedy')):.1f}% |")
    )
print()
print("Per instance (n <= 10): n seed blocks DP async quspect-paid-equivalent greedy midpoint 2QAN | quspect Qiskit tket CZ | selected candidate")
for r in rows:
    if r["n"] <= 10:
        print(r["n"], r["seed"], r["blocks"], r["dp_opt"], r["async_opt"], f"{r['quspect_paid_eq']:.0f}", r["greedy"], r["midpoint"], r["twoqan_paid"], "|", r["quspect_O3"], r["qiskit_O3"], r["tket_O2"], "|", r["quspect_selected"])

# the Kendall-tau layered candidate itself (layers/..., before LNS refinement) against the DP optimum
cand = {(r["n"], r["seed"]): r for r in load("quspect_candidates.jsonl")}
print()
print("Layered candidate (prefix layers/, unrefined), paid SWAPs against the aligned DP optimum (n <= 10): n seed layered DP difference")
hit = tot = 0
for r in rows:
    key = (r["n"], r["seed"])
    if r["n"] > 10 or key not in cand:
        continue
    lay = [c[1] for c in cand[key]["candidate_scores"] if c[0].startswith("layers/")]
    if not lay:
        continue
    paid = min(lay) / 3 - r["blocks"]
    tot += 1
    hit += paid == r["dp_opt"]
    print(r["n"], r["seed"], f"{paid:.0f}", r["dp_opt"], f"{paid - r['dp_opt']:+.0f}")
print(f"layered candidate at the DP optimum: {hit}/{tot}")

# final output of the compiler against the ASAP-aligned optimum (n = 8, 10)
sub = [r for r in rows if r["n"] in (8, 10) and r["dp_opt"] is not None]
below = sum(r["quspect_paid_eq"] == r["dp_opt"] - 1 for r in sub)
print(f"final quspect output one SWAP below the ASAP-aligned optimum (n = 8, 10): {below}/{len(sub)}")

# asynchronous optimum against the aligned optimum (n = 6: the 5 instances above and 30 further seeds)
pairs = [(r["dp_opt"], r["async_opt"]) for r in rows if r["n"] == 6 and r["async_opt"] is not None]
pairs += [(r["dp_opt"], r["async_opt"]) for r in load("async_check.jsonl")]
print(f"asynchronous optimum equal to the aligned DP optimum (n = 6): {sum(a == b for a, b in pairs)}/{len(pairs)}")
alap = load("alap_dp.jsonl")
if alap:
    print("aligned DP with ASAP / ALAP layering (n seed asap alap): "
          + "; ".join(f"{r['n']} {r['seed']} {r['dp_asap']} {r['dp_alap']}" for r in alap))
