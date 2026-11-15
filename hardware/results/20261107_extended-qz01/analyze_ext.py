"""Analysis of the extended hardware study and of its re-run with the final circuits: success
probability / Hellinger fidelity, Wilson intervals, hierarchical bootstrap, multiple-comparison
correction, seed stability and correlations.

Input: ``compiled.json`` and ``run_r*.json`` of the run directory.  Output in the same directory:
``summary<suffix>.json`` and ``tables<suffix>.md``.  Runs offline.

Usage (from the package root; the run directory defaults to the directory of this script)::

    PYTHONPATH=. python hardware/results/20261107_extended-qz01/analyze_ext.py [run_dir] \\
        [--rounds 1,2,3] [--suffix _A]

The paper uses ``--rounds 1,2,3 --suffix _A`` (planned rounds), ``--rounds 4,5,6 --suffix _B``
(replication rounds) and ``--suffix _all`` (all six rounds), for both
``20261107_extended-qz01`` and ``20261108_final-extended-subset``.  If ``compiled.json`` has a
``scenarios`` list (the re-run), only these scenarios are analysed.

Statistics
----------
- Every submitted circuit (after removing duplicates) pools its rounds of 4000 shots.  For
  circuits scored by success, the metric is the fraction of shots in the success set, with a 95%
  Wilson interval; for QAOA it is the Hellinger fidelity between the measured and the ideal
  distribution.
- Each (graph, scenario, compiler) has the compilations of seeds 0-2 (seeds with identical output
  share the data of one circuit).  The main comparison averages the metric over the three seeds
  ("avg"); "seed0" uses seed 0 only, as in the main run.
- Significance: hierarchical bootstrap (rounds are resampled with replacement, with the same
  rounds for all circuits of a scenario so that the back-to-back pairing is kept; then the shots
  of each (circuit, round) are resampled binomially or multinomially).  It gives the 95% interval
  of delta = quspect - baseline and the one-sided probability p = P(delta <= 0).  An interval
  above zero counts as significantly higher, below zero as significantly lower.
- Multiple comparisons: Benjamini-Hochberg at q = 0.05 on the two-sided tail probabilities
  2 * min(p, 1 - p) of all comparisons of the analysed set taken as one family
  (``bh_two_sided_*``; this is what the paper reports).  The one-sided variants (``win_bh``,
  ``loss_bh``) and a pooled one-sided two-proportion z test (shot noise only) are kept as well.
- Correlations: Pearson and Spearman coefficients of log p (circuits scored by success, p > 0)
  with total depth, CZ count and CZ depth, also after centring within each scenario (which
  removes the difference in difficulty between circuits).
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent  # run directory; replaced by the command-line argument
ROUNDS: set[int] | None = None  # subset of rounds; None = all
SUFFIX = ""  # suffix of the output file names
COMPILERS = ["quspect_O3", "qiskit_O3", "tket_O2"]
BASES = ["qiskit_O3", "tket_O2"]
CNAME = {"quspect_O3": "quspect O3", "qiskit_O3": "Qiskit O3", "tket_O2": "tket O2"}
DEVICES = ["QZ01-repetition_code", "QZ01-surface_code"]
DNAME = {"QZ01-repetition_code": "chain", "QZ01-surface_code": "grid"}
DEN = DNAME
SEEDS = [0, 1, 2]
RNG = np.random.default_rng(20261107)
B_BIN = 20000
B_HEL = 4000


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def ztest(k1, n1, k2, n2):
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (k1 / n1 - k2 / n2) / se if se > 0 else math.inf
    return z, 0.5 * math.erfc(z / math.sqrt(2))


def spearman(x, y):
    from scipy.stats import pearsonr, spearmanr

    return float(pearsonr(x, y)[0]), float(spearmanr(x, y)[0])


def load():
    doc = json.loads((HERE / "compiled.json").read_text())
    runs = [json.loads(p.read_text()) for p in sorted(HERE.glob("run_r*.json"))]
    return doc, runs


def bit_order(runs):
    for run in runs:
        for j in run["jobs"]:
            if j["circuit_id"] == "probe_bitorder" and j.get("counts"):
                top = max(j["counts"], key=j["counts"].get)
                return {"0011": "qiskit", "1100": "reversed"}[top], j
    raise RuntimeError("no probe result")


def main() -> None:
    doc, runs = load()
    order, probe = bit_order(runs)  # the probe is in round 1; search all rounds
    runs = [r for r in runs if ROUNDS is None or r["round"] in ROUNDS]
    wls = {w["key"]: w for w in doc["workloads"]}
    # the re-run lists its scenarios; the full study analyses every (graph, input)
    scen = {tuple(x) for x in doc["scenarios"]} if "scenarios" in doc else None
    circ = doc["circuits"]
    n_rounds = len({run["round"] for run in runs})

    # hist[cid][round] = np.array over 2^n outcomes (index = integer value of the qiskit bit string)
    hist: dict[str, dict[int, np.ndarray]] = defaultdict(dict)
    joblog = []
    # calibration-derived values (calibration snapshots are not published): whether the calibration
    # changed during the run, and the ESP of circuits with a single ideal string; read, not recomputed
    dpath = HERE / "derived_calibration.json"
    derived = json.loads(dpath.read_text()) if dpath.exists() else {}
    # Retake (run_r3_retake.json): all versions of these scenarios were re-submitted back to back in
    # that round; the data of the same scenarios in the original round (some of whose results could
    # no longer be retrieved) are dropped as a whole, so all versions of a scenario come from the
    # same time window
    retake = {}
    for run in runs:
        if run.get("tag"):
            retake[run["round"]] = {circ[j["circuit_id"]]["workload"] for j in run["jobs"]
                                    if j["circuit_id"] != "probe_bitorder"}
    for run in runs:
        r = run["round"]
        name = f"{r}{run.get('tag', '')}"
        for j in run["jobs"]:
            joblog.append({k: j.get(k) for k in ("circuit_id", "job_id", "submitted_at", "collected_at", "status")}
                          | {"round": name})
            if j["circuit_id"] == "probe_bitorder" or j.get("status") != "completed":
                continue
            if not run.get("tag") and circ[j["circuit_id"]]["workload"] in retake.get(r, ()):
                continue
            e = circ[j["circuit_id"]]
            n = wls[e["workload"]]["n_logical"]
            h = np.zeros(2 ** n)
            for s, v in j["counts"].items():
                s = s if order == "qiskit" else s[::-1]
                h[int(s, 2)] += v
            hist[j["circuit_id"]][r] = h

    def ideal_vec(wk):
        n = wls[wk]["n_logical"]
        v = np.zeros(2 ** n)
        for s, p in wls[wk]["ideal"].items():
            v[int(s, 2)] = p
        return v

    def succ_mask(wk):
        n = wls[wk]["n_logical"]
        m = np.zeros(2 ** n, bool)
        for s in wls[wk]["success_set"]:
            m[int(s, 2)] = True
        return m

    IDEAL = {wk: ideal_vec(wk) for wk in wls}
    MASK = {wk: succ_mask(wk) for wk in wls}

    def metric(wk, h):
        """h: (..., 2^n) counts -> metric."""
        tot = h.sum(-1)
        if wls[wk]["kind"] == "hellinger":
            return (np.sqrt(h / tot[..., None] * IDEAL[wk]).sum(-1)) ** 2
        return h[..., MASK[wk]].sum(-1) / tot

    def hellinger(wk, h):
        return float((np.sqrt(h / h.sum() * IDEAL[wk]).sum()) ** 2)

    # ---- every circuit ----
    cells = {}
    for cid, e in circ.items():
        wk = e["workload"]
        rs = sorted(hist[cid])
        if not rs:
            continue
        H = sum(hist[cid][r] for r in rs)
        N = int(H.sum())
        m = float(metric(wk, H))
        x = {"circuit_id": cid, "device": e["device"], "workload": wk, "compiler": e["compiler"],
             "seeds": e["seeds"], "rounds": rs, "shots": N, "metric": m,
             "rep_metric": [float(metric(wk, hist[cid][r])) for r in rs],
             "hellinger": hellinger(wk, H), "tvd": float(0.5 * np.abs(H / N - IDEAL[wk]).sum()),
             "n_cz": e["native"]["n_cz"], "n_su2": e["native"]["n_su2"], "depth": e["native"]["depth"],
             "depth_cz": e["native"]["depth_cz"], "qubits": e["native"]["physical_qubits_used"]}
        if cid in derived.get("circuits", {}):
            x["esp"] = derived["circuits"][cid]["esp"]  # from derived_calibration.json
        if wls[wk]["kind"] != "hellinger":
            k = int(round(m * N))
            x["k"] = k
            x["wilson"] = wilson(k, N)
        cells[cid] = x

    seed_cid = {}
    for e in doc["entries"]:
        seed_cid[(e["device"], e["workload"], e["compiler"], e["seed"])] = e["circuit_id"]

    # ---- hierarchical bootstrap ----
    def boot(dev, wk, cids_a, cids_b, B):
        """cids_a / cids_b: circuit ids ordered by seed (repetitions allowed).  Returns samples of delta."""
        uniq = sorted(set(cids_a) | set(cids_b))
        rs = sorted(set.intersection(*[set(hist[c]) for c in uniq]))
        R = len(rs)
        idx = RNG.integers(0, R, size=(B, R))
        val = {}
        hel = wls[wk]["kind"] == "hellinger"
        for c in uniq:
            arr = np.stack([hist[c][r] for r in rs]).astype(np.int64)  # (R, K)
            n = arr.sum(1)
            if not hel:
                kk = arr[:, MASK[wk]].sum(1)
                sim = RNG.binomial(n[idx], kk[idx] / n[idx])  # (B, R)
                val[c] = sim.sum(1) / n[idx].sum(1)
            else:
                pv = arr / n[:, None]
                tot = np.zeros((B, arr.shape[1]))
                for j in range(R):
                    for r in range(R):
                        sel = idx[:, j] == r
                        if sel.any():
                            tot[sel] += RNG.multinomial(int(n[r]), pv[r], size=int(sel.sum()))
                val[c] = metric(wk, tot)
        a = np.mean([val[c] for c in cids_a], axis=0)
        b = np.mean([val[c] for c in cids_b], axis=0)
        return a - b

    def pointval(cids):
        return float(np.mean([cells[c]["metric"] for c in cids]))

    comps = []
    for dev in DEVICES:
        for wk in wls:
            if scen is not None and (dev, wk) not in scen:
                continue
            hel = wls[wk]["kind"] == "hellinger"
            B = B_HEL if hel else B_BIN
            q_all = [seed_cid[(dev, wk, "quspect_O3", s)] for s in SEEDS]
            for base in BASES:
                b_all = [seed_cid[(dev, wk, base, s)] for s in SEEDS]
                if any(c not in cells for c in q_all + b_all):
                    print("missing data, skipped", dev, wk, base)
                    continue
                row = {"device": dev, "workload": wk, "family": wls[wk]["family"], "baseline": base,
                       "kind": wls[wk]["kind"]}
                for tag, qa, ba in (("avg", q_all, b_all), ("seed0", q_all[:1], b_all[:1])):
                    d = boot(dev, wk, qa, ba, B)
                    delta = pointval(qa) - pointval(ba)
                    row[tag] = {"q": pointval(qa), "b": pointval(ba), "delta": delta,
                                "ratio": pointval(qa) / pointval(ba) if pointval(ba) > 0 else None,
                                "lo": float(np.percentile(d, 2.5)), "hi": float(np.percentile(d, 97.5)),
                                "p_boot": float((d <= 0).mean()), "p_boot_less": float((d >= 0).mean()),
                                "B": B}
                    if not hel and tag == "seed0":
                        ca, cb = cells[qa[0]], cells[ba[0]]
                        row[tag]["z_p"] = ztest(ca["k"], ca["shots"], cb["k"], cb["shots"])[1]
                # pairs within a round: difference of the seed-averaged metric in each round
                rs_common = sorted(set.intersection(*[set(hist[c]) for c in set(q_all + b_all)]))

                def _rm(cids, r, wk=wk):
                    return float(np.mean([metric(wk, hist[c][r]) for c in cids]))

                row["round_delta"] = {str(r): _rm(q_all, r) - _rm(b_all, r) for r in rs_common}
                row["round_wins"] = sum(v > 0 for v in row["round_delta"].values())
                # per-seed comparison (quspect seed s against baseline seed s)
                row["per_seed_delta"] = [cells[q_all[s]]["metric"] - cells[b_all[s]]["metric"] for s in SEEDS]
                row["cz_q"] = [cells[c]["n_cz"] for c in q_all]
                row["cz_b"] = [cells[c]["n_cz"] for c in b_all]
                row["depth_q"] = [cells[c]["depth"] for c in q_all]
                row["depth_b"] = [cells[c]["depth"] for c in b_all]
                comps.append(row)
                print(f"{DEN[dev]:5s} {wk:10s} vs {base:9s} avg delta={row['avg']['delta']:+.3f} "
                      f"[{row['avg']['lo']:+.3f},{row['avg']['hi']:+.3f}]  seed0 delta={row['seed0']['delta']:+.3f} "
                      f"[{row['seed0']['lo']:+.3f},{row['seed0']['hi']:+.3f}]", flush=True)

    def verdict(x):
        return "win" if x["lo"] > 0 else "loss" if x["hi"] < 0 else "tie"

    def bh(ps, q=0.05):
        ps = np.asarray(ps)
        o = np.argsort(ps)
        m = len(ps)
        thr = q * np.arange(1, m + 1) / m
        ok = ps[o] <= thr
        kmax = np.max(np.nonzero(ok)[0]) + 1 if ok.any() else 0
        res = np.zeros(m, bool)
        res[o[:kmax]] = True
        return res

    def two_sided(x):
        return 2 * min(x["p_boot"], 1 - x["p_boot"])

    tally = {}
    for tag in ("avg", "seed0"):
        # two-sided Benjamini-Hochberg over all comparisons of the analysed set as one family
        for c, r in zip(comps, bh([two_sided(c[tag]) for c in comps]), strict=True):
            c[tag]["p_two_sided"] = two_sided(c[tag])
            c[tag]["bh_two_sided"] = bool(r)
        for base in BASES + ["all"]:
            rows = [c for c in comps if base == "all" or c["baseline"] == base]
            v = [verdict(c[tag]) for c in rows]
            higher = sum(c[tag]["delta"] > 0 for c in rows)
            ps_w = [c[tag]["p_boot"] for c in rows]
            ps_l = [c[tag]["p_boot_less"] for c in rows]
            tally[f"{tag}|{base}"] = {"n": len(rows), "higher": higher, "win_sig": v.count("win"),
                                     "loss_sig": v.count("loss"), "tie": v.count("tie"),
                                     "win_bh": int(bh(ps_w).sum()), "loss_bh": int(bh(ps_l).sum()),
                                     "bh_two_sided_higher": sum(c[tag]["bh_two_sided"] and c[tag]["delta"] > 0 for c in rows),
                                     "bh_two_sided_lower": sum(c[tag]["bh_two_sided"] and c[tag]["delta"] < 0 for c in rows)}
    tally["round_pairs"] = {base: {"n": sum(len(c["round_delta"]) for c in comps if c["baseline"] == base),
                                   "quspect_higher": sum(c["round_wins"] for c in comps if c["baseline"] == base)}
                            for base in BASES}
    for c in comps:
        c["verdict_avg"] = verdict(c["avg"])
        c["verdict_seed0"] = verdict(c["seed0"])

    # ---- verdicts by circuit family ----
    fam = defaultdict(lambda: defaultdict(list))
    for c in comps:
        fam[c["family"]][c["baseline"]].append(c["verdict_avg"])

    # ---- correlations ----
    pts = [x for x in cells.values() if wls[x["workload"]]["kind"] != "hellinger" and x["metric"] > 0]
    lp = np.log([x["metric"] for x in pts])
    corr = {}
    for key in ("depth", "n_cz", "depth_cz", "n_su2"):
        v = np.array([x[key] for x in pts], float)
        corr[key] = dict(zip(("pearson", "spearman"), spearman(v, lp), strict=True))
        # centring within each scenario
        grp = defaultdict(list)
        for i, x in enumerate(pts):
            grp[(x["device"], x["workload"])].append(i)
        lc, vc = lp.copy(), v.copy()
        for ids in grp.values():
            lc[ids] -= lp[ids].mean()
            vc[ids] -= v[ids].mean()
        keep = [i for ids in grp.values() if len(ids) > 1 for i in ids]
        corr[key]["within_pearson"], corr[key]["within_spearman"] = spearman(vc[keep], lc[keep])
    corr["n_points"] = len(pts)
    if scen is None:
        # the 18 configurations of the main run: its three circuits, seed 0, first input
        main_pts = [cells[seed_cid[(d, w, c, 0)]] for d in DEVICES for w in ("bv10_a", "iqft6_a", "adder8_a")
                    for c in COMPILERS]
        main_pts = [x for x in main_pts if x["metric"] > 0]  # the logarithm needs p > 0
        corr["paper_subset_n"] = len(main_pts)
        lpp = np.log([x["metric"] for x in main_pts])
        corr["paper_subset"] = {k: dict(zip(("pearson", "spearman"),
                                            spearman(np.array([x[k] for x in main_pts], float), lpp), strict=True))
                                for k in ("depth", "n_cz")}

    # ---- seed stability ----
    stab = []
    for dev in DEVICES:
        for wk in wls:
            if scen is not None and (dev, wk) not in scen:
                continue
            for c in COMPILERS:
                cs = [seed_cid[(dev, wk, c, s)] for s in SEEDS]
                if any(x not in cells for x in cs):
                    continue
                ms = [cells[x]["metric"] for x in cs]
                stab.append({"device": dev, "workload": wk, "compiler": c, "distinct": len(set(cs)),
                             "cz": [cells[x]["n_cz"] for x in cs], "depth": [cells[x]["depth"] for x in cs],
                             "metric": ms, "spread": max(ms) - min(ms)})
    seed_summary = {}
    for c in COMPILERS:
        rows = [s for s in stab if s["compiler"] == c]
        seed_summary[c] = {"scenarios_seed_dependent": sum(s["distinct"] > 1 for s in rows),
                           "scenarios_cz_varies": sum(len(set(s["cz"])) > 1 for s in rows),
                           "mean_metric_spread": float(np.mean([s["spread"] for s in rows])),
                           "max_metric_spread": float(np.max([s["spread"] for s in rows]))}
    # per-seed record: quspect seed s against baseline seed s (point estimates)
    per_seed_wins = {base: [sum(c["per_seed_delta"][s] > 0 for c in comps if c["baseline"] == base)
                            for s in SEEDS] for base in BASES}

    # ---- drift: standard deviation of one circuit between rounds ----
    rep_sd = [float(np.std(x["rep_metric"], ddof=1)) for x in cells.values() if len(x["rep_metric"]) > 1]

    # ---- compiled circuits: CZ count and depth of quspect against each baseline ----
    def _sgn(a, b):
        return "fewer" if a < b else "same" if a == b else "more"

    ctally = {"distinct_circuits": len(circ), "scenarios": len({(c["device"], c["workload"]) for c in comps})}
    for base in BASES:
        rows = [c for c in comps if c["baseline"] == base]
        per_seed = [_sgn(a, b) for c in rows for a, b in zip(c["cz_q"], c["cz_b"], strict=True)]
        seed_avg = [_sgn(sum(c["cz_q"]), sum(c["cz_b"])) for c in rows]
        ctally[base] = {"cz_per_seed": {k: per_seed.count(k) for k in ("fewer", "same", "more")},
                        "cz_seed_avg": {k: seed_avg.count(k) for k in ("fewer", "same", "more")},
                        "cz_reduction_mean": float(np.mean([1 - sum(c["cz_q"]) / sum(c["cz_b"]) for c in rows])),
                        "depth_per_seed_quspect_deeper": sum(a > b for c in rows
                                                            for a, b in zip(c["depth_q"], c["depth_b"], strict=True)),
                        "depth_per_seed_max_excess": max(a - b for c in rows
                                                         for a, b in zip(c["depth_q"], c["depth_b"], strict=True))}

    summary = {"bit_order": order, "probe": {"job_id": probe["job_id"], "counts": probe["counts"]},
               "n_jobs": len(joblog), "n_completed": sum(j["status"] == "completed" for j in joblog),
               "rounds": n_rounds, "calibration_summary": derived.get("calibration_summary"), "jobs": joblog,
               "cells": list(cells.values()), "comparisons": comps, "tally": tally,
               "family_verdicts": {f: dict(v) for f, v in fam.items()}, "correlation": corr,
               "seed_stability": stab, "seed_summary": seed_summary, "per_seed_wins": per_seed_wins,
               "compile_tally": ctally,
               "round_sd_mean": float(np.mean(rep_sd)), "round_sd_max": float(np.max(rep_sd))}
    (HERE / f"summary{SUFFIX}.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    tables(summary, wls, seed_cid, cells, scen)
    print(json.dumps(ctally, indent=1))
    print(json.dumps(tally, indent=1))
    print(json.dumps(corr, indent=1))
    print(json.dumps(seed_summary, indent=1), per_seed_wins)


def _p(p, B):
    return f"<{1 / B:.0e}" if p == 0 else f"{p:.1e}" if p < 0.01 else f"{p:.3f}"


def tables(s, wls, seed_cid, cells, scen):
    L = []
    L.append("## Compiled circuits and success metric of each scenario (seed 0 / seed average)\n")
    L.append("| Graph | Circuit | Input | Compiler | CZ (s0/s1/s2) | depth (s0/s1/s2) | metric seed 0 [95% Wilson] | metric seed average |")
    L.append("|---|---|---|---|---|---|---|---|")
    for dev in DEVICES:
        for wk, w in wls.items():
            if scen is not None and (dev, wk) not in scen:
                continue
            for c in COMPILERS:
                cs = [cells[seed_cid[(dev, wk, c, sd)]] for sd in SEEDS]
                x0 = cs[0]
                ci = f" [{x0['wilson'][0]:.3f}, {x0['wilson'][1]:.3f}]" if "wilson" in x0 else " (Hellinger)"
                L.append(f"| {DNAME[dev]} | {w['family']} | {w['label']} | {CNAME[c]} | "
                         f"{'/'.join(str(x['n_cz']) for x in cs)} | {'/'.join(str(x['depth']) for x in cs)} | "
                         f"{x0['metric']:.3f}{ci} | {np.mean([x['metric'] for x in cs]):.3f} |")
    L.append("\n## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% interval, one-sided p, "
             "two-sided BH at q = 0.05)\n")
    L.append("| Graph | Circuit | Input | Baseline | seed-average delta | 95% CI | p | verdict | BH | seed-0 delta | 95% CI | p | verdict | BH |")
    L.append("|---|---|---|---|--:|---|--:|---|---|--:|---|--:|---|---|")
    vz = {"win": "**higher**", "loss": "lower", "tie": "n.s."}
    yn = {True: "yes", False: "no"}
    for c in s["comparisons"]:
        a, z = c["avg"], c["seed0"]
        L.append(f"| {DNAME[c['device']]} | {c['family']} | {wls[c['workload']]['label']} | {CNAME[c['baseline']]} | "
                 f"{a['delta']:+.3f} | [{a['lo']:+.3f}, {a['hi']:+.3f}] | {_p(a['p_boot'], a['B'])} | {vz[c['verdict_avg']]} | {yn[a['bh_two_sided']]} | "
                 f"{z['delta']:+.3f} | [{z['lo']:+.3f}, {z['hi']:+.3f}] | {_p(z['p_boot'], z['B'])} | {vz[c['verdict_seed0']]} | {yn[z['bh_two_sided']]} |")
    (HERE / f"tables{SUFFIX}.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    import argparse

    _ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    _ap.add_argument("run_dir", nargs="?", type=Path, default=HERE)
    _ap.add_argument("--rounds", default=None, help="comma-separated rounds to analyse (default: all)")
    _ap.add_argument("--suffix", default="", help="suffix of the output file names, e.g. _A")
    _args = _ap.parse_args()
    HERE = _args.run_dir.resolve()
    ROUNDS = {int(x) for x in _args.rounds.split(",")} if _args.rounds else None
    SUFFIX = _args.suffix
    main()
