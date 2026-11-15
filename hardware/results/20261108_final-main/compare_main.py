"""Main run with the final circuits (2026-11-08) against the main run with the v0.6.0 circuits
(2026-11-02).

Input: ``summary.json`` / ``compiled.json`` / ``run_*.json`` of this directory (``summary.json``
is written by ``hardware.analyze``) and ``hardware/results/v0.6.0/{summary,compiled}.json``.
Output: ``compare.json`` and ``compare.md``.  Runs offline.

Content: compiled circuits (quspect of both runs and the baselines), success probability of each
cell in both runs, pairwise comparisons of both runs (hierarchical bootstrap, and the two-sided
Benjamini-Hochberg procedure over the 12 comparisons), change of the success probability of the
baseline circuits (byte-identical in both runs, i.e. the drift of the device between the two
days), whether the calibration data stayed the same within this run, rank correlation of log p
with depth and CZ count, and the ratio p / ESP.

Usage (from the package root)::

    PYTHONPATH=. python hardware/results/20261108_final-main/compare_main.py
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, spearmanr

from hardware.analyze import bh_reject, two_sided

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[0] / "v0.6.0"
DEV = {"QZ01-repetition_code": "chain", "QZ01-surface_code": "grid"}
WL = {"bv_ones_10": "BV-10", "iqft_6": "IQFT-6", "adder_8": "Adder-8"}
CN = {"quspect_O3": "quspect O3", "qiskit_O3": "Qiskit O3", "tket_O2": "tket O2"}


def verdict(c):
    return "+" if c["boot_lo"] > 0 else "−" if c["boot_hi"] < 0 else "0"


def main() -> None:
    new, old = (json.loads((d / "summary.json").read_text()) for d in (HERE, OLD))
    cn, co = (json.loads((d / "compiled.json").read_text()) for d in (HERE, OLD))
    en = {(e["device"], e["workload"], e["compiler"]): e for e in cn["entries"]}
    eo = {(e["device"], e["workload"], e["compiler"]): e for e in co["entries"]}
    celln = {(x["device"], x["workload"], x["compiler"]): x for x in new["cells"]}
    cello = {(x["device"], x["workload"], x["compiler"]): x for x in old["cells"]}
    out: dict = {}

    # calibration snapshots taken at the 6 submissions of this run
    # (not published; only the derived summary in derived_calibration.json is shipped)
    dpath = HERE / "derived_calibration.json"
    out["calibration"] = json.loads(dpath.read_text())["calibration_summary"] if dpath.exists() else None
    times = [j["submitted_at"] for x in new["jobs"] for j in [x]] + [x["completed_at"] for x in new["jobs"] if x.get("completed_at")]
    out["time_window_utc"] = [min(times), max(times)]
    out["n_jobs"] = new["n_jobs"]

    # compiled circuits
    comp_rows = []
    for (d, w, c), e in en.items():
        comp_rows.append({"device": d, "workload": w, "compiler": c, "new": e["native"], "old": eo[(d, w, c)]["native"],
                          "same_circuit": e["qasm_hw"] == eo[(d, w, c)]["qasm_hw"]})
    out["compile"] = comp_rows
    red = {b: [] for b in ("qiskit_O3", "tket_O2")}
    lowest = {k: True for k in ("n_cz", "depth_cz", "n_su2", "depth")}
    for d in DEV:
        for w in WL:
            q = en[(d, w, "quspect_O3")]["native"]
            for b in red:
                nb = en[(d, w, b)]["native"]
                red[b].append(1 - q["n_cz"] / nb["n_cz"])
                for k in lowest:
                    lowest[k] &= q[k] <= nb[k]
    out["cz_reduction"] = {b: {"min": min(v), "max": max(v), "mean": float(np.mean(v))} for b, v in red.items()}
    out["quspect_lowest_everywhere"] = lowest

    # pairwise comparisons
    pairs = []
    for x in new["comparisons"]:
        y = next(o for o in old["comparisons"] if (o["device"], o["workload"], o["baseline"]) == (x["device"], x["workload"], x["baseline"]))
        pairs.append({"device": x["device"], "workload": x["workload"], "baseline": x["baseline"],
                      "new": {k: x[k] for k in ("delta", "ratio", "boot_lo", "boot_hi", "boot_p", "z_p", "rep_wins")} | {"verdict": verdict(x)},
                      "old": {k: y[k] for k in ("delta", "ratio", "boot_lo", "boot_hi", "boot_p", "z_p", "rep_wins")} | {"verdict": verdict(y)}})
    for tag in ("new", "old"):
        # Benjamini-Hochberg on the two-sided bootstrap tail probabilities, one family of 12
        rej = bh_reject([two_sided(p[tag]["boot_p"]) for p in pairs])
        win = rej & np.array([p[tag]["delta"] > 0 for p in pairs])
        loss = rej & np.array([p[tag]["delta"] < 0 for p in pairs])
        for p, a, b in zip(pairs, win, loss, strict=True):
            p[tag]["p_two_sided"] = two_sided(p[tag]["boot_p"])
            p[tag]["bh"] = "+" if a else "−" if b else "0"
        out[f"tally_{tag}"] = {"higher": sum(p[tag]["delta"] > 0 for p in pairs),
                               "sig_plus": sum(p[tag]["verdict"] == "+" for p in pairs),
                               "sig_minus": sum(p[tag]["verdict"] == "−" for p in pairs),
                               "bh_plus": int(win.sum()), "bh_minus": int(loss.sum())}
    out["pairs"] = pairs

    # drift: change of the success probability of the baseline circuits (byte-identical in both runs)
    drift = []
    for (d, w, c), x in celln.items():
        if c == "quspect_O3":
            continue
        same = en[(d, w, c)]["qasm_hw"] == eo[(d, w, c)]["qasm_hw"]
        drift.append({"device": d, "workload": w, "compiler": c, "same_circuit": same, "p_old": cello[(d, w, c)]["p"],
                      "p_new": x["p"], "change": x["p"] - cello[(d, w, c)]["p"]})
    out["baseline_drift"] = drift
    out["baseline_drift_abs_max"] = max(abs(x["change"]) for x in drift)
    out["round_sd_mean"] = float(np.mean([x["rep_sd"] for x in new["cells"]]))
    out["round_sd_mean_old"] = float(np.mean([x["rep_sd"] for x in old["cells"]]))

    # correlations and ESP
    lp = np.log([x["p"] for x in new["cells"]])
    corr = {}
    for k in ("depth", "n_cz"):
        v = [x[k] for x in new["cells"]]
        corr[k] = {"pearson": float(pearsonr(v, lp)[0]), "spearman": float(spearmanr(v, lp)[0])}
    out["correlation"] = corr
    lpo = np.log([x["p"] for x in old["cells"]])
    out["correlation_old"] = {k: {"pearson": float(pearsonr([x[k] for x in old["cells"]], lpo)[0]),
                                  "spearman": float(spearmanr([x[k] for x in old["cells"]], lpo)[0])}
                              for k in ("depth", "n_cz")}
    red_old = {b: [1 - eo[(d, w, "quspect_O3")]["native"]["n_cz"] / eo[(d, w, b)]["native"]["n_cz"]
                   for d in DEV for w in WL] for b in ("qiskit_O3", "tket_O2")}
    out["cz_reduction_old"] = {b: {"min": min(v), "max": max(v), "mean": float(np.mean(v))} for b, v in red_old.items()}
    ratio = [x["p"] / x["esp"] for x in new["cells"] if x.get("esp")]  # ESP: derived, see derived_calibration.json
    out["p_over_esp"] = {"min": min(ratio), "max": max(ratio)} if ratio else None

    (HERE / "compare.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    cal = out["calibration"] or {}
    L = ["# Main run with the final circuits (2026-11-08) against the v0.6.0 main run (2026-11-02)", ""]
    L.append(f"{out['n_jobs']} jobs (including one bit-order probe), UTC {out['time_window_utc'][0][11:19]}-{out['time_window_utc'][1][11:19]} "
             f"({out['time_window_utc'][0][:10]}); distinct calibration updates / distinct sets of calibration metrics over the 6 submissions: "
             f"{cal.get('distinct_calibration_updates', 'n/a')} / {cal.get('distinct_metric_sets_per_device', 'n/a')} "
             "(from derived_calibration.json; the calibration snapshots are not published). ESP and p / ESP below are "
             "derived from the same unpublished calibration data.")
    L += ["", "## Cells (3 rounds x 4000 shots, 95% Wilson)", "",
          "| Graph | Circuit | Compiler | CZ v0.6.0 -> final | depth v0.6.0 -> final | p (11-02) | p (11-08) [95% Wilson] | per round | ESP (11-08) |",
          "|---|---|---|---|---|--:|---|---|--:|"]
    for d in DEV:
        for w in WL:
            for c in CN:
                x, y = celln[(d, w, c)], cello[(d, w, c)]
                no, nn = eo[(d, w, c)]["native"], en[(d, w, c)]["native"]
                L.append(f"| {DEV[d]} | {WL[w]} | {CN[c]} | {no['n_cz']} -> {nn['n_cz']} | {no['depth']} -> {nn['depth']} | {y['p']:.3f} | "
                         f"**{x['p']:.3f}** [{x['wilson_lo']:.3f}, {x['wilson_hi']:.3f}] | {' / '.join(f'{v:.3f}' for v in x['rep_p'])} | {'n/a' if x['esp'] is None else format(x['esp'], '.3f')} |")
    L += ["", "## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% CI, B = 20000; BH: two-sided "
          "Benjamini-Hochberg over the 12 comparisons, q = 0.05)", "",
          "| Graph | Circuit | Baseline | 11-02 delta [CI] | 11-02 | 11-08 delta [CI] | 11-08 p_boot | 11-08 | 11-08 BH | rounds won |",
          "|---|---|---|---|:-:|---|--:|:-:|:-:|--:|"]
    for p in pairs:
        a, b = p["old"], p["new"]
        pb = "<5e-05" if b["boot_p"] == 0 else f"{b['boot_p']:.3f}"
        L.append(f"| {DEV[p['device']]} | {WL[p['workload']]} | {CN[p['baseline']]} | {a['delta']:+.3f} [{a['boot_lo']:+.3f}, {a['boot_hi']:+.3f}] | {a['verdict']} | "
                 f"{b['delta']:+.3f} [{b['boot_lo']:+.3f}, {b['boot_hi']:+.3f}] | {pb} | {b['verdict']} | {b['bh']} | {b['rep_wins']} |")
    to, tn = out["tally_old"], out["tally_new"]
    L += ["", f"Tally: 11-02 {to['higher']}/12 higher, {to['sig_plus']} significantly higher, {to['sig_minus']} significantly lower "
          f"(BH {to['bh_plus']}/{to['bh_minus']}); 11-08 {tn['higher']}/12 higher, {tn['sig_plus']} significantly higher, "
          f"{tn['sig_minus']} significantly lower (BH {tn['bh_plus']}/{tn['bh_minus']}).", ""]
    r = out["cz_reduction"]
    L.append(f"CZ count: {r['qiskit_O3']['min']:.0%}-{r['qiskit_O3']['max']:.0%} fewer than Qiskit O3 (mean {r['qiskit_O3']['mean']:.0%}), "
             f"{r['tket_O2']['min']:.0%}-{r['tket_O2']['max']:.0%} fewer than tket O2 (mean {r['tket_O2']['mean']:.0%}); "
             f"lowest (<=) in every scenario: {out['quspect_lowest_everywhere']}.")
    L.append(f"The baseline circuits are byte-identical in both runs; their success probability changed by at most "
             f"{out['baseline_drift_abs_max']:.3f} from 11-02 to 11-08 (device drift). Mean standard deviation of one circuit "
             f"between rounds: {out['round_sd_mean']:.3f} (11-02: {out['round_sd_mean_old']:.3f}).")
    L.append(f"log p against total depth: Spearman {corr['depth']['spearman']:.2f} (Pearson {corr['depth']['pearson']:.2f}); against CZ count: "
             f"Spearman {corr['n_cz']['spearman']:.2f} (Pearson {corr['n_cz']['pearson']:.2f}); 11-02: Spearman "
             f"{out['correlation_old']['depth']['spearman']:.2f} and {out['correlation_old']['n_cz']['spearman']:.2f}; "
             f"p / ESP = " + (f"{out['p_over_esp']['min']:.2f}-{out['p_over_esp']['max']:.2f}." if out['p_over_esp'] else 'n/a.'))
    L += ["", "## Baseline drift (identical baseline circuits)", "", "| Graph | Circuit | Compiler | p 11-02 | p 11-08 | change |", "|---|---|---|--:|--:|--:|"]
    for x in drift:
        L.append(f"| {DEV[x['device']]} | {WL[x['workload']]} | {CN[x['compiler']]} | {x['p_old']:.3f} | {x['p_new']:.3f} | {x['change']:+.3f} |")
    (HERE / "compare.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
