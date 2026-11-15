"""Summary of the routing gaps: small circuits against the exact same-layout optimum (small_exact + OLSQ2) and the
known-optimal benchmarks (QUEKO / QUBIKOS).

Usage (repository root)::

    python analysis/optimality/routing/summarize.py > analysis/optimality/routing/summary_tables.md
    python analysis/optimality/routing/summarize.py --version final \\
        > analysis/optimality/routing/summary_tables_final.md

``--version previous`` (default): compiler 8ec73d8, ``results/small_exact.jsonl``, with the OLSQ2 free-layout
comparison and the QUEKO / QUBIKOS tables. ``--version final``: compiler be4ecda run with
``QUSPECT_ABLATE=repass,pp_pre,num3q`` (recompilation, pre-routing second start and whole-circuit instantiation
off), ``results/small_exact_final.jsonl``; only the same-layout comparison (OLSQ2 and the known-optimal benchmarks
were not repeated).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
sys.path.insert(0, str(HERE))

SMALL_EXACT = {"previous": "small_exact.jsonl", "final": "small_exact_final.jsonl"}


def gmean(xs):
    xs = [x for x in xs if x is not None and x > 0]
    return math.exp(sum(map(math.log, xs)) / len(xs)) if xs else float("nan")


def load(name):
    p = RES / name
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def candidate_family(label: str) -> str:
    """Family of the selected routing candidate, from its label."""
    label = label.removeprefix("numeric-blocks/")
    if label.startswith("plain/"):
        return "plain gate-level SABRE"
    if re.match(r"(lnsd?2?/)+plain/", label):
        return "LNS refinement of plain SABRE"
    return "other (block-node, commutation-aware, layered, beam and their LNS refinements)"


def _needs_swaps(r: dict) -> bool:
    return r.get("on_swaps", 0) > 0 or r.get("off_swaps", 0) > 0


def small_exact(version: str) -> None:
    from olsq_run import dag_key

    rows = load(SMALL_EXACT[version])
    olsq = {r["key"]: r for r in load("olsq.jsonl")} if version == "previous" else {}
    print("## 1(b) Small circuits: quspect O3 routing against the exact optimum\n")
    print(f"Instances (circuit x topology): {len(rows)}; errors: {sum('error' in r for r in rows)}.")
    routed = [r for r in rows if _needs_swaps(r)]
    print(f"Instances that need SWAPs: {len(routed)}.\n")
    for mode, title in (("on", "LNS on (default)"), ("off", "LNS off")):
        sub = [r for r in routed if f"{mode}_cost" in r]
        noev = [r for r in routed if r.get(f"{mode}_note")]
        s_ok = [r for r in sub if r.get(f"{mode}_swapopt_optimal")]
        c_found = [r for r in sub if r.get(f"{mode}_costopt_found")]
        c_ok = [r for r in sub if r.get(f"{mode}_costopt_optimal")]
        print(f"### {title}\n")
        print(f"- Selected candidates with a routing event sequence: {len(sub)} "
              f"({len(noev)} of them skipped by the exact search: more than 300 routing nodes)")
        if s_ok:
            ratio = [r[f"{mode}_swaps"] / r[f"{mode}_swapopt_swaps"] for r in s_ok if r[f"{mode}_swapopt_swaps"] > 0]
            eq = sum(r[f"{mode}_swaps"] == r[f"{mode}_swapopt_swaps"] for r in s_ok)
            tot_q = sum(r[f"{mode}_swaps"] for r in s_ok)
            tot_o = sum(r[f"{mode}_swapopt_swaps"] for r in s_ok)
            print(
                f"- SWAP count against the same-layout optimum (A* proved optimal in {len(s_ok)} instances): "
                f"quspect / optimum geometric mean {gmean(ratio):.3f}, max {max(ratio):.2f}, "
                f"equal in {eq}/{len(s_ok)}; total {tot_q} vs {tot_o} (+{100 * (tot_q / tot_o - 1):.1f}%)"
            )
            # cost of the SWAP-minimal routings under the merge-aware model
            other = [r for r in s_ok if r.get(f"{mode}_swapopt_other") is not None]
            if other:
                worse = sum(r[f"{mode}_swapopt_other"] > r[f"{mode}_cost"] for r in other)
                d = sum(r[f"{mode}_swapopt_other"] - r[f"{mode}_cost"] for r in other)
                print(
                    f"  - merge-aware cost of these SWAP-minimal routings: more expensive than the quspect routing "
                    f"in {worse}/{len(other)} instances, {d} CZ more in total"
                )
        if c_found:
            gaps = []
            below = 0
            for r in c_found:
                best = min(r[f"{mode}_cost"], r[f"{mode}_costopt_cost"])
                below += r[f"{mode}_cost"] < r[f"{mode}_costopt_cost"]
                gaps.append(r[f"{mode}_cost"] - best)
            hist = defaultdict(int)
            for g in gaps:
                hist[g if g <= 6 else ">6"] += 1
            tot_q = sum(r[f"{mode}_cost"] for r in c_found)
            tot_b = sum(min(r[f"{mode}_cost"], r[f"{mode}_costopt_cost"]) for r in c_found)
            n2q = sum(r[f"{mode}_n2q"] for r in c_found)
            print(
                f"- Merge-aware SWAP cost (CZ) against the A* solution of the merge-aware model (solution found in "
                f"{len(c_found)} instances, proof completed in {len(c_ok)}): gap (CZ) histogram "
                f"{dict(sorted(hist.items(), key=lambda kv: (isinstance(kv[0], str), kv[0])))}, "
                f"max {max(gaps)}; total {tot_q} vs {tot_b} (+{100 * (tot_q / tot_b - 1) if tot_b else 0:.1f}%); "
                f"quspect below the A* solution (its greedy execution misses merges) in {below} instances"
            )
            print(
                f"  - total gap {sum(gaps)} CZ = {100 * sum(gaps) / n2q:.1f}% of the {n2q} two-qubit gates of these "
                f"outputs; no gap in {sum(g == 0 for g in gaps)}, gap of at most 6 CZ in {sum(g <= 6 for g in gaps)}"
            )
            fam_n: dict[str, int] = defaultdict(int)
            fam_gap: dict[str, int] = defaultdict(int)
            for r, g in zip(c_found, gaps):
                fam = candidate_family(r[f"{mode}_selected"])
                fam_n[fam] += 1
                fam_gap[fam] += g
            for fam in sorted(fam_n):
                print(f"  - selected candidate {fam}: {fam_n[fam]} instances, gap {fam_gap[fam]} CZ")
        # OLSQ2, free layout
        ol = []
        for r in sub:
            d = r.get(f"{mode}_dag")
            if not d:
                continue
            o = olsq.get(dag_key(d))
            if o and o.get("status") == "done" and o.get("swaps") is not None:
                ol.append((r, o))
        if ol:
            # The transition-based mode of OLSQ2 is optimal in its time-step model, not globally: the smaller of
            # its result and the same-layout A* optimum is used as the best known free-layout value.
            best = []
            tb_worse = 0
            for r, o in ol:
                b = o["swaps"]
                if r.get(f"{mode}_swapopt_optimal"):
                    tb_worse += o["swaps"] > r[f"{mode}_swapopt_swaps"]
                    b = min(b, r[f"{mode}_swapopt_swaps"])
                best.append((r, b))
            ratio = [r[f"{mode}_swaps"] / b for r, b in best if b > 0]
            eq = sum(r[f"{mode}_swaps"] <= b for r, b in best)
            tq = sum(r[f"{mode}_swaps"] for r, b in best)
            tb = sum(b for r, b in best)
            print(
                f"- Free-layout SWAP count (OLSQ2, transition-based mode, finished within the limit in {len(ol)} "
                f"instances; in {tb_worse} of them its result is above the same-layout A* optimum, so the smaller "
                f"of the two is the best known value): quspect / best known geometric mean {gmean(ratio):.3f}, "
                f"max {max(ratio):.2f}, equal in {eq}/{len(best)}; total {tq} vs {tb} (+{100 * (tq / tb - 1):.1f}%)"
            )
            fixed = [(r[f"{mode}_swapopt_swaps"], b) for r, b in best if r.get(f"{mode}_swapopt_optimal")]
            print(
                f"  - layout: on the {len(fixed)} instances with both values, the same-layout optimum is "
                f"{sum(a for a, _ in fixed)} SWAPs in total and the best known free-layout value {sum(b for _, b in fixed)}"
            )
        print()
    # final two-qubit count and merge-aware cost with the LNS on / off
    both = [r for r in routed if "on_n2q" in r and "off_n2q" in r]
    w = sum(r["on_n2q"] < r["off_n2q"] for r in both)
    l = sum(r["on_n2q"] > r["off_n2q"] for r in both)
    print("### LNS on / off (end to end)\n")
    print(
        f"- Final two-qubit count: on / off geometric mean {gmean([r['on_n2q'] / r['off_n2q'] for r in both]):.4f} "
        f"(off / on {gmean([r['off_n2q'] / r['on_n2q'] for r in both]):.4f}), "
        f"on better / equal / worse {w}/{len(both) - w - l}/{l}; "
        f"total {sum(r['on_n2q'] for r in both)} vs {sum(r['off_n2q'] for r in both)} ({len(both)} instances)"
    )
    pair = [r for r in both if r.get("on_costopt_found") and r.get("off_costopt_found")]
    if pair:
        g_on = sum(r["on_cost"] - min(r["on_cost"], r["on_costopt_cost"]) for r in pair)
        g_off = sum(r["off_cost"] - min(r["off_cost"], r["off_costopt_cost"]) for r in pair)
        z_on = sum(r["on_cost"] <= r["on_costopt_cost"] for r in pair)
        z_off = sum(r["off_cost"] <= r["off_costopt_cost"] for r in pair)
        print(
            f"- Total gap of the merge-aware SWAP cost to the A* solution from the respective layout: "
            f"on {g_on} CZ (no gap in {z_on}/{len(pair)}), off {g_off} CZ (no gap in {z_off}/{len(pair)})"
        )
    s_pair = [r for r in both if r.get("on_swapopt_optimal") and r.get("off_swapopt_optimal")]
    if s_pair:
        print(
            f"- SWAP count against the optimum from the respective layout: on {sum(r['on_swaps'] for r in s_pair)} "
            f"vs {sum(r['on_swapopt_swaps'] for r in s_pair)}, off {sum(r['off_swaps'] for r in s_pair)} vs "
            f"{sum(r['off_swapopt_swaps'] for r in s_pair)} ({len(s_pair)} instances)"
        )
    fid_bad = [r for r in rows for m in ("on", "off") if r.get(f"{m}_fid") is not None and r[f"{m}_fid"] < 1 - 1e-6]
    print(f"- Failed equivalence checks: {len(fid_bad)}")
    if version == "final":
        prev = {(r["circuit"], r["topology"]): r for r in load(SMALL_EXACT["previous"])}
        cur = {(r["circuit"], r["topology"]): r for r in rows}
        keys = [k for k, r in prev.items() if _needs_swaps(r) and k in cur]
        a = sum(cur[k]["on_n2q"] for k in keys)
        b = sum(prev[k]["on_n2q"] for k in keys)
        print(
            f"- Final two-qubit count against the previous version, on the {len(keys)} instances that need SWAPs "
            f"there: {a} vs {b} ({100 * (a / b - 1):+.1f}%)"
        )
    print()
    print("Per instance (instances that need SWAPs):\n")
    print("| Circuit | Topology | Selected candidate | S | S* same layout | S* free (OLSQ2) | C | C* (A*) | n2q "
          "| LNS off: S / C / C* / n2q |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(routed, key=lambda r: (r["circuit"], r.get("topology", ""))):
        d = r.get("on_dag")
        o = olsq.get(dag_key(d)) if d else None
        os_ = o.get("swaps") if o and o.get("status") == "done" else (f"<={o['best_found']}" if o and o.get("best_found") is not None else "-")
        sfix = r.get("on_swapopt_swaps") if r.get("on_swapopt_optimal") else "-"
        cfix = r.get("on_costopt_cost") if r.get("on_costopt_found") else "-"
        coff = r.get("off_costopt_cost") if r.get("off_costopt_found") else "-"
        print(
            f"| {r['circuit']} | {r.get('topology')} | {r.get('on_selected')} | {r.get('on_swaps')} | {sfix} | {os_} | "
            f"{r.get('on_cost', '-')} | {cfix} | {r.get('on_n2q')} | {r.get('off_swaps')} / {r.get('off_cost', '-')} / {coff} / {r.get('off_n2q')} |"
        )
    print()


def known_optimal() -> None:
    # The run was shared by two machines working from both ends (known_optimal.jsonl and
    # known_optimal_local.jsonl); for a (circuit, compiler) present in both, the latter is used.
    merged = {}
    for name in ("known_optimal.jsonl", "known_optimal_local.jsonl"):
        for r in load(name):
            merged[(r["circuit"], r["compiler"])] = r
    rows = list(merged.values())
    if not rows:
        return
    print("## 1(a) Known-optimal benchmarks\n")
    for bench in ("QUEKO", "QUBIKOS"):
        sub = [r for r in rows if r["bench"] == bench]
        if not sub:
            continue
        print(f"### {bench}\n")
        errs = defaultdict(int)
        for r in sub:
            if "error" in r:
                errs[r["compiler"]] += 1
        bad = sum(1 for r in sub if r.get("bad_edges") or r.get("bad_gates") or (r.get("fidelity") is not None and r["fidelity"] < 1 - 1e-6))
        print(f"Rows {len(sub)}, errors / timeouts {dict(errs)}, failed checks {bad}.\n")
        by = defaultdict(dict)
        for r in sub:
            if "error" not in r:
                by[r["circuit"]][r["compiler"]] = r
        comps = ("quspect_O3", "qiskit_O3", "tket_O2")
        common = [c for c, d in by.items() if all(k in d for k in comps)]
        groups = defaultdict(list)
        for c in common:
            d = by[c]
            key = d["quspect_O3"]["device"]
            if bench == "QUEKO":
                key = f"{c.split('/')[0]} {key}"
            else:
                key = f"{key} S*={d['quspect_O3']['opt_swaps']}"
            groups[key].append(d)
        print("| Group | Cases | Optimal SWAPs | " + " | ".join(f"{k} SWAPs (total / cases at the optimum)" for k in comps) + " | " +
              " | ".join(f"{k} 2q / optimal 2q" for k in comps) + " |")
        print("|---|---|---|" + "---|" * (2 * len(comps)))
        tot = defaultdict(int)
        at_opt = defaultdict(int)
        allg = defaultdict(list)
        for key in sorted(groups, key=lambda s: (s.split()[1] if bench == "QUEKO" else s)):
            ds = groups[key]
            opt = sum(d["quspect_O3"]["opt_swaps"] for d in ds)
            cells = []
            for k in comps:
                s = sum(d[k]["route_swaps"] + 0 * d[k].get("route_bridges", 0) for d in ds)
                eq = sum(d[k]["route_swaps"] <= d[k]["opt_swaps"] and not d[k].get("route_bridges") for d in ds)
                tot[k] += s
                at_opt[k] += eq
                cells.append(f"{s} / {eq}")
            rat = []
            for k in comps:
                vals = [d[k]["n_2q"] / (d[k]["n2q_input"] + 3 * d[k]["opt_swaps"]) for d in ds]
                allg[k] += vals
                rat.append(f"{gmean(vals):.3f}")
            tot["opt"] += opt
            print(f"| {key} | {len(ds)} | {opt} | " + " | ".join(cells) + " | " + " | ".join(rat) + " |")
        print(f"| Total | {len(common)} | {tot['opt']} | " + " | ".join(f"{tot[k]} / {at_opt[k]}" for k in comps) + " | " +
              " | ".join(f"{gmean(allg[k]):.3f}" for k in comps) + " |")
        br = sum(by[c]["tket_O2"].get("route_bridges", 0) for c in common)
        print(f"\n(The tket routing also uses {br} BRIDGE gates, not counted in the SWAP columns. \"Optimal 2q\" = "
              "two-qubit gates of the input + 3 x optimal SWAPs, without gate cancellation or merging, so ratios "
              "below 1 are normal.)\n")
        if tot["opt"]:
            print("- SWAPs / optimal SWAPs: " + ", ".join(f"{k} {tot[k] / tot['opt']:.2f}" for k in comps))
            print("\n| Device | Optimal SWAPs | " + " | ".join(f"{k} SWAPs" for k in comps)
                  + " | quspect / optimum | quspect / qiskit |")
            print("|---|---|---|---|---|---|---|")
            dev = defaultdict(lambda: defaultdict(int))
            for c in common:
                d = by[c]
                name = d["quspect_O3"]["device"]
                dev[name]["opt"] += d["quspect_O3"]["opt_swaps"]
                for k in comps:
                    dev[name][k] += d[k]["route_swaps"]
            for name in sorted(dev):
                v = dev[name]
                print(f"| {name} | {v['opt']} | " + " | ".join(str(v[k]) for k in comps)
                      + f" | {v['quspect_O3'] / v['opt']:.2f} | {v['quspect_O3'] / v['qiskit_O3']:.2f} |")
            print()
        else:
            miss = sorted((d["quspect_O3"]["device"], c, d["quspect_O3"]["route_swaps"])
                          for c, d in by.items() if c in common and d["quspect_O3"]["route_swaps"] > 0)
            print(f"- quspect O3 misses the SWAP-free layout in {len(miss)} circuits: "
                  + "; ".join(f"{c} on {dv} ({s} SWAPs)" for dv, c, s in miss))
        # direct comparison of quspect with Qiskit / tket
        for k in ("qiskit_O3", "tket_O2"):
            v = [by[c]["quspect_O3"]["n_2q"] / by[c][k]["n_2q"] for c in common if by[c][k]["n_2q"] > 0]
            w = sum(by[c]["quspect_O3"]["n_2q"] < by[c][k]["n_2q"] for c in common)
            l = sum(by[c]["quspect_O3"]["n_2q"] > by[c][k]["n_2q"] for c in common)
            print(f"- quspect O3 / {k} two-qubit gates, geometric mean {gmean(v):.3f}, "
                  f"fewer / equal / more {w}/{len(common) - w - l}/{l}")
        print()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--version", choices=sorted(SMALL_EXACT), default="previous")
    a = ap.parse_args()
    if a.version == "previous":
        print("# Routing optimality, previous version of the compiler (quspect 8ec73d8); generated by summarize.py\n")
        known_optimal()
    else:
        print("# Routing-cost diagnostic, final compiler (quspect be4ecda, recompilation, pre-routing second start "
              "and whole-circuit instantiation off); generated by summarize.py\n")
    small_exact(a.version)


if __name__ == "__main__":
    main()
