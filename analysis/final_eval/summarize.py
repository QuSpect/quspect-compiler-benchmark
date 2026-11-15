"""Final version (commit be4ecda) against the previous version (commit 8ec73d8): summary of the paper's numbers.

Generate the two data packages and the supplementary summaries first::

    python data_package/make_all.py --version previous
    python data_package/make_all.py --version final
    python -m analysis.competitors.analyze --version previous
    python -m analysis.competitors.analyze --version final
    python analysis/scale/analyze.py --version previous
    python analysis/scale/analyze.py --version final

then run this script::

    python -m analysis.final_eval.summarize          # -> analysis/final_eval/summary.{json,md}

Conventions as in the data package: a case is a (circuit, topology) pair, seeds are reduced to their median,
ratios are geometric means relative to Qiskit O3, win/tie/loss is counted per case.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "compilation" / "results"
OUT = Path(__file__).resolve().parent
DATA_PREVIOUS = ROOT / "data_package" / "data_previous"
DATA_FINAL = ROOT / "data_package" / "data_final"
SUITES = ["arxiv", "qasm_cz", "qasm_cx", "qasm_ibm", "full", "large_std"]
SUITE_NAME = {"arxiv": "arXiv evaluation", "qasm_cz": "Std-42 CZ", "qasm_cx": "Std-42 CX", "qasm_ibm": "Std-42 IBM",
              "full": "Synthetic", "large_std": "Large-20"}
FINAL_RUN = {"arxiv": "final-arxiv-cz", "qasm_cz": "final-std-cz", "qasm_cx": "final-std-cx",
             "qasm_ibm": "final-std-ibm", "full": "final-full", "large_std": "final-large"}
PREVIOUS_RUN = {"arxiv": "20261030-013909_previous-arxiv-cz", "qasm_cz": "20261029-231157_previous-std-cz",
                "qasm_cx": "20261029-224823_previous-std-cx", "qasm_ibm": "20261029-230009_previous-std-ibm",
                "full": "20261029-232736_previous-full", "large_std": "20261029-234009_previous-large"}
RECOMPILE_MAIN_SET = "main_v0.6.0"  # set name of the 6 main-experiment scenarios in hw_recompile.json
OK = {"ok", "ok_unverified"}
CASE = ["circuit", "topology"]


def latest(tag: str) -> Path:
    hits = [d for d in sorted(RES.glob(f"*_{tag}")) if (d / "results.csv").exists()]
    if not hits:
        raise FileNotFoundError(tag)
    return hits[-1]


def gm(x) -> float:
    x = np.asarray(list(x), dtype=float)
    x = x[np.isfinite(x) & (x > 0)]
    return float(np.exp(np.log(x).mean())) if x.size else float("nan")


def f3(x) -> str:
    return "-" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"


def per_case(df: pd.DataFrame, comp: str, metric: str) -> pd.Series:
    d = df[(df.compiler == comp) & df.status.isin(OK)]
    return d.groupby(CASE)[metric].median()


def wtl(a: pd.Series, b: pd.Series) -> tuple[int, int, int]:
    j = pd.concat([a, b], axis=1, join="inner").dropna()
    x, y = j.iloc[:, 0], j.iloc[:, 1]
    return int((x < y).sum()), int((x == y).sum()), int((x > y).sum())


def losses(a: pd.Series, b: pd.Series) -> dict:
    j = pd.concat([a.rename("q"), b.rename("o")], axis=1, join="inner").dropna()
    lo = j[j.q > j.o]
    d = lo.q - lo.o
    return {"n": len(lo), "total": float(d.sum()), "median": float(d.median()) if len(d) else 0.0,
            "max": float(d.max()) if len(d) else 0.0,
            "cases": [{"circuit": c, "topology": t, "quspect": float(r.q), "opp": float(r.o)} for (c, t), r in lo.iterrows()]}


# ---------------------------------------------------------------- 1. main comparison


def main_suites() -> dict:
    cmp_prev = pd.read_csv(DATA_PREVIOUS / "comparison.csv").set_index(["suite", "compiler"])
    cmp_final = pd.read_csv(DATA_FINAL / "comparison.csv").set_index(["suite", "compiler"])
    out = {}
    for s in SUITES:
        dir_final, dir_prev = latest(FINAL_RUN[s]), RES / PREVIOUS_RUN[s]
        a, b = pd.read_csv(dir_final / "results.csv"), pd.read_csv(dir_prev / "results.csv")
        rec: dict = {"final_dir": dir_final.name, "previous_dir": dir_prev.name, "levels": {}}
        for lvl in ("quspect_O3", "quspect_O1", "quspect_O0"):
            if lvl not in set(a.compiler):
                continue
            r = {}
            for v, f in (("previous", cmp_prev), ("final", cmp_final)):
                row = f.loc[(s, lvl)]
                r[v] = {k: float(row[k]) for k in ("geo_2q", "geo_depth", "geo_depth2q", "geo_1q", "compile_s_median",
                                                     "compile_s_p90")}
                r[v].update({k: int(row[k]) for k in ("n_runs", "n_ok", "n_error", "n_timeout", "n_invalid")})
                r[v]["wtl_best_or_qiskit"] = row.get("quspect_vs_2q_wtl")
            # same compiler, final / previous version, case by case
            for m, key in (("n_2q", "2q"), ("depth", "depth"), ("depth_2q", "depth2q")):
                x, y = per_case(a, lvl, m), per_case(b, lvl, m)
                j = pd.concat([x, y], axis=1, join="inner").dropna()
                j = j[(j.iloc[:, 0] > 0) & (j.iloc[:, 1] > 0)]
                r[f"final_over_previous_{key}"] = gm(j.iloc[:, 0] / j.iloc[:, 1])
                r[f"final_vs_previous_{key}_wtl"] = wtl(x, y)
            ta = a[(a.compiler == lvl) & a.status.isin(OK)].groupby(CASE).compile_seconds.median()
            tb = b[(b.compiler == lvl) & b.status.isin(OK)].groupby(CASE).compile_seconds.median()
            idx = ta.index.intersection(tb.index)
            r["time_sum_final"], r["time_sum_previous"] = float(ta[idx].sum()), float(tb[idx].sum())
            r["status_final"] = a[a.compiler == lvl].status.value_counts().to_dict()
            rec["levels"][lvl] = r
        # quspect O3 against every compiler
        rec["wtl_final"] = {c: cmp_final.loc[(s, c)].quspect_vs_2q_wtl for c in cmp_final.loc[s].index if c != "quspect_O0"}
        rec["wtl_previous"] = {c: cmp_prev.loc[(s, c)].quspect_vs_2q_wtl for c in cmp_prev.loc[s].index if c != "quspect_O0"}
        rec["geo_final"] = {c: (float(cmp_final.loc[(s, c)].geo_2q), float(cmp_final.loc[(s, c)].geo_depth)) for c in cmp_final.loc[s].index}
        out[s] = rec
    return out


# ---------------------------------------------------------------- 2. consistency with the pre-release check runs


def consistency() -> dict:
    """quspect O3 of the final runs against the check runs made with the same compiler state before the final runs."""
    out = {}
    for tag, ref in (("final-std-cz", "devcheck-std-cz"), ("final-full", "devcheck-full"),
                     ("final-large", "devcheck-large")):
        try:
            a, b = pd.read_csv(latest(tag) / "results.csv"), pd.read_csv(latest(ref) / "results.csv")
        except FileNotFoundError:
            continue
        a = a[a.compiler == "quspect_O3"].set_index(["circuit", "topology", "seed"])
        b = b[b.compiler == "quspect_O3"].set_index(["circuit", "topology", "seed"])
        idx = a.index.intersection(b.index)
        same = int(((a.loc[idx, "n_2q"] == b.loc[idx, "n_2q"]) & (a.loc[idx, "depth"] == b.loc[idx, "depth"])).sum())
        out[tag] = {"ref": latest(ref).name, "n": len(idx), "identical_2q_and_depth": same}
    return out


# ---------------------------------------------------------------- 3. further opponents


def further_opponents() -> dict:
    import sys

    sys.path.insert(0, str(ROOT))
    from analysis.competitors import analyze as A

    s_prev = json.loads((ROOT / "analysis/competitors/summary_previous.json").read_text())
    s_final = json.loads((ROOT / "analysis/competitors/summary_final.json").read_text())
    out: dict = {}
    for name in A.SUITES:
        res: dict = {"previous": {}, "final": {}}
        for v, src in (("previous", s_prev), ("final", s_final)):
            for c, r in src.get(name, {}).get("compilers", {}).items():
                m = r.get("median", {})
                res[v][c] = {"geo_2q": m.get("geo_2q"), "geo_depth": m.get("geo_depth"), "n": m.get("n_cases"),
                             "wtl": m.get("quspect_vs_2q_wtl"), "status": r.get("status")}
        # per-case best opponent (over all external compilers; over the compilers of the main table only)
        for v in ("previous", "final"):
            df, _ = A.load_suite(A.suite_spec(name, v))
            if df.empty:
                continue
            pc = A.per_case(df).n_2q.unstack("compiler")
            ext = [c for c in pc.columns if not c.startswith("quspect")]
            main_ext = [c for c in ext if c in ("qiskit_O3", "qiskit_O1", "tket_O2", "cirq", "qmap", "qmap_exact", "bqskit_O2")]
            if "quspect_O3" in pc:
                res[f"best_all_{v}"] = wtl(pc["quspect_O3"], pc[ext].min(axis=1, skipna=True))
                res[f"best_main_{v}"] = wtl(pc["quspect_O3"], pc[main_ext].min(axis=1, skipna=True))
                lo = losses(pc["quspect_O3"], pc[ext].min(axis=1, skipna=True))
                res[f"best_all_loss_{v}"] = {k: lo[k] for k in ("n", "total", "median", "max")}
                for opp in ("qiskit_O3_guoq", "bqskit_O2", "qiskit_O3_queso", "qiskit_O3_quartz", "qiskit_ai_O3", "tket_O2"):
                    if opp in pc:
                        res.setdefault(f"loss_{v}", {})[opp] = losses(pc["quspect_O3"], pc[opp])
        out[name] = res
    return out


def arxiv_detail() -> dict:
    """arXiv evaluation set by qubit count: quspect O3 final vs previous, and vs GUOQ / BQSKit."""
    a = pd.read_csv(latest("final-arxiv-cz") / "results.csv")
    b = pd.read_csv(RES / PREVIOUS_RUN["arxiv"] / "results.csv")
    g = pd.read_csv(latest("opponents-guoq-arxiv-cz") / "results.csv")
    q_final, q_prev = per_case(a, "quspect_O3", "n_2q"), per_case(b, "quspect_O3", "n_2q")
    ref, bq = per_case(b, "qiskit_O3", "n_2q"), per_case(b, "bqskit_O2", "n_2q")
    gq = per_case(g, "qiskit_O3_guoq", "n_2q")
    nq = a.drop_duplicates("circuit").set_index("circuit").n_logical
    out = {}
    for lab, sel in (("3", lambda n: n == 3), ("4-5", lambda n: (n >= 4) & (n <= 5)), ("6-8", lambda n: (n >= 6) & (n <= 8)),
                     ("9-16", lambda n: n >= 9)):
        cs = set(nq[sel(nq)].index)
        idx = [i for i in q_final.index if i[0] in cs]
        out[lab] = {
            "cases": len(idx),
            "previous": gm(q_prev.loc[idx] / ref.loc[idx]), "final": gm(q_final.loc[idx] / ref.loc[idx]),
            "guoq": gm((gq.reindex(idx) / ref.loc[idx]).dropna()), "bqskit": gm((bq.reindex(idx) / ref.loc[idx]).dropna()),
            "vs_guoq": wtl(q_final.loc[idx], gq), "vs_bqskit": wtl(q_final.loc[idx], bq),
            "vs_guoq_previous": wtl(q_prev.loc[idx], gq), "vs_bqskit_previous": wtl(q_prev.loc[idx], bq),
        }
    return out


# ---------------------------------------------------------------- 4. large devices


def scale() -> dict:
    s_prev = json.loads((ROOT / "analysis/scale/summary_previous.json").read_text())
    s_final = json.loads((ROOT / "analysis/scale/summary_final.json").read_text())
    keys = ["Large-20 / all topologies", "XL-wide / all topologies", "all / all topologies",
            "Large-20 / ibm_eagle_127", "Large-20 / ibm_heron_156", "Large-20 / grid_12x12",
            "XL-wide / ibm_eagle_127", "XL-wide / ibm_heron_156", "XL-wide / grid_12x12"]
    out = {}
    for basis in ("cz", "ibm"):
        for k in keys:
            if k not in s_final.get(basis, {}):
                continue
            previous, final = s_prev[basis][k], s_final[basis][k]
            out[f"{basis} | {k}"] = {
                "cases_previous": previous["cases"], "cases_final": final["cases"],
                "q_previous": (previous["quspect_O3"]["n_2q"], previous["quspect_O3"]["depth"]),
                "q_final": (final["quspect_O3"]["n_2q"], final["quspect_O3"]["depth"]),
                "tket": (final["tket_O2"]["n_2q"], final["tket_O2"]["depth"]),
                "vs_qiskit_previous": previous.get("wtl_2q_vs_qiskit_O3"), "vs_qiskit_final": final.get("wtl_2q_vs_qiskit_O3"),
                "vs_tket_final": final.get("wtl_2q_vs_tket_O2"), "vs_best_final": final.get("wtl_2q_vs_best"),
            }
        out[f"{basis} | failures_final"] = [f for f in s_final[basis]["failures"] if f["compiler"] == "quspect_O3"]
    out["clifford_check_final"] = s_final.get("clifford_check")
    # compile time on the large devices
    for basis in ("cz", "ibm"):
        try:
            a = pd.read_csv(latest(f"final-xl-{basis}") / "results.csv")
            b = pd.read_csv(latest(f"previous-xl-{basis}-quspect") / "results.csv")
            out[f"{basis} | time"] = {"median_final": float(a.compile_seconds.median()), "median_previous": float(b.compile_seconds.median()),
                                      "max_final": float(a.compile_seconds.max()), "max_previous": float(b.compile_seconds.max()),
                                      "sum_final": float(a.compile_seconds.sum()), "sum_previous": float(b.compile_seconds.sum())}
        except FileNotFoundError:
            pass
    return out


# ---------------------------------------------------------------- 5. recompilation of the hardware circuits


def hardware() -> dict:
    hits = sorted(RES.glob("*_final-hw-recompile/hw_recompile.json"))
    doc = json.loads(hits[-1].read_text())
    rows = doc["rows"]
    out: dict = {"dir": hits[-1].parent.name, "quspect": doc["meta"]["quspect"]["commit"][:7]}
    for st in ("main", "extended"):
        sub = [r for r in rows if (r["set"] == RECOMPILE_MAIN_SET) == (st == "main")]
        scen: dict = {}
        for r in sub:
            scen.setdefault((r["device"], r["workload"]), []).append(r)
        recs = []
        for (dev, wl), rs in scen.items():
            o = np.mean([r["old"]["n_cz"] for r in rs])
            n = np.mean([r["new"]["n_cz"] for r in rs])
            od = np.mean([r["old"]["depth"] for r in rs])
            nd = np.mean([r["new"]["depth"] for r in rs])
            qk = np.mean([r["qiskit_O3"]["n_cz"] for r in rs])
            tk = np.mean([r["tket_O2"]["n_cz"] for r in rs])
            recs.append({"device": dev, "workload": wl, "seeds": len(rs), "cz_old": o, "cz_new": n, "depth_old": od,
                         "depth_new": nd, "cz_rel": n / o - 1 if o else 0.0, "qiskit_cz": qk, "tket_cz": tk,
                         "identical": sum(r["same_circuit"] for r in rs)})
        out[st] = recs
    return out


# ---------------------------------------------------------------- output


def main() -> None:
    res = {"main": main_suites(), "consistency": consistency(), "further_opponents": further_opponents(),
           "arxiv_by_qubits": arxiv_detail()}
    try:
        res["scale"] = scale()
    except (FileNotFoundError, KeyError) as e:
        res["scale"] = {"missing": str(e)}
    res["hardware"] = hardware()
    (OUT / "summary.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n")
    write_md(res)


def write_md(res: dict) -> None:
    L = ["# Final version vs previous version (generated by analysis/final_eval/summarize.py)", ""]
    L += ["## 1. Main comparison: quspect relative to Qiskit O3, geometric mean (2q count / depth / 2q depth)", "",
          "| suite | level | previous | final | final/previous per case (2q) | final/previous per case (depth) | 2q better/same/worse | depth better/same/worse | failures final | median compile time previous -> final (s) | total compile time previous -> final (s) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s, rec in res["main"].items():
        for lvl, r in rec["levels"].items():
            if lvl == "quspect_O0":
                continue
            a, b = r["previous"], r["final"]
            bad = b["n_error"] + b["n_timeout"] + b["n_invalid"]
            L.append(f"| {SUITE_NAME[s]} | {lvl[-2:]} | {f3(a['geo_2q'])} / {f3(a['geo_depth'])} / {f3(a['geo_depth2q'])} | "
                     f"**{f3(b['geo_2q'])}** / **{f3(b['geo_depth'])}** / {f3(b['geo_depth2q'])} | {f3(r['final_over_previous_2q'])} | "
                     f"{f3(r['final_over_previous_depth'])} | {'/'.join(map(str, r['final_vs_previous_2q_wtl']))} | "
                     f"{'/'.join(map(str, r['final_vs_previous_depth_wtl']))} | {bad} | {a['compile_s_median']:.3g} -> {b['compile_s_median']:.3g} | "
                     f"{r['time_sum_previous']:.0f} -> {r['time_sum_final']:.0f} |")
    L += ["", "## 2. quspect O3 two-qubit-count win/tie/loss (previous -> final; row quspect_O3 = against the per-case best opponent)", ""]
    comps = ["quspect_O3", "quspect_O1", "qiskit_O3", "qiskit_O1", "tket_O2", "cirq", "qmap", "qmap_exact", "bqskit_O2"]
    L += ["| opponent | " + " | ".join(SUITE_NAME[s] for s in SUITES) + " |", "|---|" + "---|" * len(SUITES)]
    for c in comps:
        cells = []
        for s in SUITES:
            w_prev, w_final = res["main"][s]["wtl_previous"].get(c), res["main"][s]["wtl_final"].get(c)
            cells.append("-" if w_final is None or (isinstance(w_final, float)) else f"{w_prev} -> **{w_final}**")
        L.append(f"| {c} | " + " | ".join(cells) + " |")
    L += ["", "## 3. All compilers relative to Qiskit O3, final data package (2q count / depth; other compilers reused from the previous-version runs)", ""]
    L += ["| compiler | " + " | ".join(SUITE_NAME[s] for s in SUITES) + " |", "|---|" + "---|" * len(SUITES)]
    for c in comps:
        cells = []
        for s in SUITES:
            g = res["main"][s]["geo_final"].get(c)
            cells.append("-" if g is None else f"{f3(g[0])} / {f3(g[1])}")
        L.append(f"| {c} | " + " | ".join(cells) + " |")
    L += ["", "## 4. Consistency with the pre-release check runs (quspect O3, same (circuit, topology, seed))", ""]
    for k, v in res["consistency"].items():
        L.append(f"- {k} vs {v['ref']}: {v['identical_2q_and_depth']}/{v['n']} identical in two-qubit count and depth")
    L += ["", "## 5. Further opponents (quspect O3 of the previous -> final version)", ""]
    for name, r in res["further_opponents"].items():
        L += [f"### {name}", "", "| compiler | cases | 2q / depth | quspect O3 W/T/L previous -> final |", "|---|---|---|---|"]
        for c, x in r["final"].items():
            w_prev = r["previous"].get(c, {}).get("wtl")
            w_final = x.get("wtl")
            L.append(f"| {c} | {x['n']} | {f3(x['geo_2q'])} / {f3(x['geo_depth'])} | "
                     f"{'/'.join(map(str, w_prev)) if w_prev else '-'} -> {'/'.join(map(str, w_final)) if w_final else '-'} |")
        if "best_all_final" in r:
            L.append("")
            L.append(f"Per-case best opponent (all external compilers): {'/'.join(map(str, r['best_all_previous']))} -> **{'/'.join(map(str, r['best_all_final']))}**; "
                     f"compilers of the main table only: {'/'.join(map(str, r['best_main_previous']))} -> **{'/'.join(map(str, r['best_main_final']))}**; "
                     f"final losses total {r['best_all_loss_final']['total']:.0f} 2q gates (median {r['best_all_loss_final']['median']:.0f}, max {r['best_all_loss_final']['max']:.0f})")
            for opp, lo in r.get("loss_final", {}).items():
                lo_prev = r.get("loss_previous", {}).get(opp, {})
                L.append(f"- losses to {opp}: previous {lo_prev.get('n')} cases / {lo_prev.get('total', 0):.0f} gates -> final {lo['n']} cases / {lo['total']:.0f} gates (median {lo['median']:.0f})")
        L.append("")
    L += ["## 6. arXiv evaluation set by qubit count (2q ratio to Qiskit O3; W/T/L against GUOQ / BQSKit)", "",
          "| qubits | cases | quspect previous | quspect final | GUOQ | BQSKit | vs GUOQ previous -> final | vs BQSKit previous -> final |", "|---|---|---|---|---|---|---|---|"]
    for k, r in res["arxiv_by_qubits"].items():
        L.append(f"| {k} | {r['cases']} | {f3(r['previous'])} | {f3(r['final'])} | {f3(r['guoq'])} | {f3(r['bqskit'])} | "
                 f"{'/'.join(map(str, r['vs_guoq_previous']))} -> {'/'.join(map(str, r['vs_guoq']))} | "
                 f"{'/'.join(map(str, r['vs_bqskit_previous']))} -> {'/'.join(map(str, r['vs_bqskit']))} |")
    sc = res.get("scale", {})
    if "missing" not in sc:
        L += ["", "## 7. Large devices (quspect O3 relative to Qiskit O3, cases where all three compilers succeeded)", "",
              "| scope | cases previous/final | quspect previous | quspect final | tket | vs Qiskit previous -> final | vs tket final | vs best of both final |", "|---|---|---|---|---|---|---|---|"]
        for k, r in sc.items():
            if not isinstance(r, dict) or "q_final" not in r:
                continue
            L.append(f"| {k} | {r['cases_previous']}/{r['cases_final']} | {f3(r['q_previous'][0])} / {f3(r['q_previous'][1])} | **{f3(r['q_final'][0])}** / {f3(r['q_final'][1])} | "
                     f"{f3(r['tket'][0])} / {f3(r['tket'][1])} | {'/'.join(map(str, r['vs_qiskit_previous']))} -> {'/'.join(map(str, r['vs_qiskit_final']))} | "
                     f"{'/'.join(map(str, r['vs_tket_final']))} | {'/'.join(map(str, r['vs_best_final']))} |")
        for b in ("cz", "ibm"):
            t = sc.get(f"{b} | time")
            if t:
                L.append(f"\n{b} compile time (quspect O3): median {t['median_previous']:.1f} -> {t['median_final']:.1f} s, max {t['max_previous']:.0f} -> {t['max_final']:.0f} s, "
                         f"total {t['sum_previous']:.0f} -> {t['sum_final']:.0f} s; quspect failures {len(sc.get(f'{b} | failures_final', []))}")
    hw = res["hardware"]
    L += ["", f"## 8. Hardware circuits recompiled (quspect {hw['quspect']}, compile only)", ""]
    for st, title in (("main", "Main experiment (6 scenarios, seed 0)"), ("extended", "Extended study (36 scenarios, seeds 0-2)")):
        L += [f"### {title}", "", "| chip | scenario | seeds | CZ old -> new (seed mean) | change | depth old -> new | Qiskit O3 CZ | tket O2 CZ | identical circuits |",
              "|---|---|---|---|---|---|---|---|---|"]
        for r in sorted(hw[st], key=lambda x: x["cz_rel"]):
            L.append(f"| {r['device'][5:]} | {r['workload']} | {r['seeds']} | {r['cz_old']:.1f} -> {r['cz_new']:.1f} | {r['cz_rel']:+.0%} | "
                     f"{r['depth_old']:.1f} -> {r['depth_new']:.1f} | {r['qiskit_cz']:.1f} | {r['tket_cz']:.1f} | {r['identical']}/{r['seeds']} |")
        L.append("")
    (OUT / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
