"""Further opponents: align the results of the additional compilers with the main-comparison runs, case by case.

Conventions (identical to the data package, ``data_package/lib/common.py``):

- a case is a (circuit, topology instance) pair; the seeds of one (case, compiler) are reduced to the median over
  the successful seeds (``ok`` / ``ok_unverified``);
- ratio = compiler / Qiskit O3, geometric mean over the cases where that compiler and Qiskit O3 both succeeded
  (ratios <= 0 are dropped);
- win / tie / loss = quspect O3 against the compiler, two-qubit gate count per case (exact equality is a tie);
- failures are counted per compilation.

Each suite also has a ``common_cases`` block (the cases on which every compiler of the suite succeeded; used for the
Benchpress numbers) and, per compiler, a seed-0-only variant: the two-stage superoptimizer pipelines (GUOQ, QUESO, Quartz) ran on
seed 0 only, and their input is the seed-0 output of Qiskit O3.

Usage (from the repository root)::

    python -m analysis.competitors.analyze --version final      # -> analysis/competitors/summary_final.{json,md}
    python -m analysis.competitors.analyze --version previous   # -> analysis/competitors/summary_previous.{json,md}

``--version final`` appends the quspect-only runs of the final version (``*_final-*``) to every suite.  When the same
(circuit, topology, compiler, seed) occurs in several runs the last one is kept, so the quspect rows are replaced by
those of the final version and all other compilers are unchanged.  ``--version previous`` uses the quspect rows of
the previous version.

The convergence traces under ``traces/`` (two-qubit count of the superoptimizers at 60 s, 300 s, ... of search)
are summarized under the key ``_traces``.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "compilation" / "results"
OUT = Path(__file__).resolve().parent

OK = {"ok", "ok_unverified"}

# suite -> main-comparison runs ("base") and runs of the additional opponents ("new").  A run directory may hold
# only results.partial.jsonl (a run that was stopped before it wrote results.csv).
SUITES: dict[str, dict[str, list[str]]] = {
    "arxiv_cz": {
        "base": ["20261030-013909_previous-arxiv-cz"],
        "new": ["*_opponents-guoq-arxiv-cz", "*_opponents-queso-arxiv-cz", "*_opponents-quartz-arxiv-cz",
                "*_opponents-aitp-arxiv-cz"],
    },
    "qasm_cz": {
        "base": ["20261029-231157_previous-std-cz", "20261030-031712_previous-qasm-cz-ext"],
        "new": ["*_opponents-aitp-qasm-cz"],
    },
    "qasm_cx": {
        "base": ["20261029-224823_previous-std-cx"],
        "new": ["*_opponents-bqskit-qasm-cx"],
    },
    "qasm_ibm": {
        "base": ["20261029-230009_previous-std-ibm", "20261030-174739_previous-qasm-ibm-ext"],
        # BQSKit, IBM basis: one run over all circuits (largest first) on a Linux node, plus separate runs of the
        # circuits with at most 12 qubits on the main machine (these override the node results)
        "new": ["*_opponents-bqskit-qasm-ibm", "*_opponents-bqskit-qasm-ibm-le12", "*_opponents-bqskit-qasm-ibm-le12s12",
                "*_opponents-bqskit-qasm-ibm-local3",
                "*_opponents-aitp-qasm-ibm"],
    },
    "benchpress_cz": {
        "base": [],
        "new": ["*_opponents-benchpress-cz"],
    },
}
# quspect-only runs of the final version (appended to each suite for --version final)
FINAL_QUSPECT = {
    "arxiv_cz": ["*_final-arxiv-cz"],
    "qasm_cz": ["*_final-std-cz"],
    "qasm_cx": ["*_final-std-cx"],
    "qasm_ibm": ["*_final-std-ibm"],
    "benchpress_cz": ["*_final-benchpress-cz"],
}


def suite_spec(name: str, version: str) -> dict[str, list[str]]:
    spec = SUITES[name]
    if version == "final":
        return {"base": spec["base"], "new": spec["new"] + FINAL_QUSPECT.get(name, [])}
    return spec


def _load_dir(d: Path) -> pd.DataFrame:
    if (d / "results.csv").exists():
        return pd.read_csv(d / "results.csv")
    p = d / "results.partial.jsonl"
    if p.exists():
        return pd.DataFrame([json.loads(x) for x in p.read_text().splitlines() if x.strip()])
    return pd.DataFrame()


def _resolve(pattern: str) -> list[Path]:
    if "*" in pattern:
        return sorted(RES.glob(pattern))[-1:]  # latest run of the tag
    p = RES / pattern
    return [p] if p.exists() else []


def load_suite(spec: dict[str, list[str]]) -> tuple[pd.DataFrame, list[str]]:
    frames, used = [], []
    for key in ("base", "new"):
        for pat in spec[key]:
            for d in _resolve(pat):
                df = _load_dir(d)
                if df.empty:
                    continue
                if key == "base":
                    # the superoptimizer rows come from the opponent runs only
                    df = df[~df.compiler.isin(["qiskit_O3_guoq"])]
                df = df.assign(source=d.name)
                frames.append(df)
                used.append(d.name)
    if not frames:
        return pd.DataFrame(), used
    df = pd.concat(frames, ignore_index=True)
    # the same (circuit, topology, compiler, seed) in several runs: keep the last one (later runs come last)
    df = df.drop_duplicates(["circuit", "topology", "compiler", "seed"], keep="last")
    return df, used


def per_case(df: pd.DataFrame, seeds: list[int] | None = None) -> pd.DataFrame:
    d = df[df.status.isin(OK)]
    if seeds is not None:
        d = d[d.seed.isin(seeds)]
    return d.groupby(["circuit", "topology", "compiler"])[["n_2q", "depth", "depth_2q"]].median()


def geo(a: pd.Series, b: pd.Series) -> tuple[float, int]:
    r = (a / b).replace([np.inf, -np.inf], np.nan).dropna()
    r = r[r > 0]
    if r.empty:
        return float("nan"), 0
    return float(np.exp(np.log(r).mean())), int(len(r))


def wtl(q: pd.Series, o: pd.Series) -> tuple[int, int, int]:
    j = pd.concat([q, o], axis=1, join="inner").dropna()
    a, b = j.iloc[:, 0], j.iloc[:, 1]
    return int((a < b).sum()), int((a == b).sum()), int((a > b).sum())


def summarize(name: str, df: pd.DataFrame) -> dict:
    out: dict = {"suite": name, "compilers": {}}
    comps = sorted(df.compiler.unique())
    pcs = {"median": per_case(df), "seed0": per_case(df, [0])}
    for c in comps:
        rec: dict = {}
        sub = df[df.compiler == c]
        rec["runs"] = int(len(sub))
        rec["status"] = sub.status.value_counts().to_dict()
        rec["cases"] = int(sub.groupby(["circuit", "topology"]).ngroups)
        for tag, pc in pcs.items():
            m = pc.reset_index().pivot_table(
                index=["circuit", "topology"], columns="compiler",
                values=["n_2q", "depth", "depth_2q"],
            )
            if c not in m["n_2q"] or "qiskit_O3" not in m["n_2q"]:
                continue
            g2, n = geo(m["n_2q"][c], m["n_2q"]["qiskit_O3"])
            gd, _ = geo(m["depth"][c], m["depth"]["qiskit_O3"])
            gd2, _ = geo(m["depth_2q"][c], m["depth_2q"]["qiskit_O3"])
            r = {"geo_2q": g2, "geo_depth": gd, "geo_depth2q": gd2, "n_cases": n}
            if "quspect_O3" in m["n_2q"] and c != "quspect_O3":
                r["quspect_vs_2q_wtl"] = wtl(m["n_2q"]["quspect_O3"], m["n_2q"][c])
                r["quspect_vs_depth_wtl"] = wtl(m["depth"]["quspect_O3"], m["depth"][c])
                # ratio of quspect O3 on the same cases as this compiler, for a side-by-side comparison
                both = m["n_2q"][list(dict.fromkeys([c, "quspect_O3", "qiskit_O3"]))].dropna()
                r["quspect_geo_2q_same_cases"] = geo(both["quspect_O3"], both["qiskit_O3"])[0]
            rec[tag] = r
        out["compilers"][c] = rec
    out["common_cases"] = common_cases(pcs["median"], comps)
    return out


def common_cases(pc: pd.DataFrame, comps: list[str]) -> dict:
    """Ratios and win/tie/loss restricted to the cases on which every compiler of the suite succeeded."""
    m = pc.reset_index().pivot_table(index=["circuit", "topology"], columns="compiler", values=["n_2q", "depth"])
    if "qiskit_O3" not in m["n_2q"]:
        return {}
    idx = m["n_2q"][comps].dropna().index
    n2, dp = m["n_2q"].loc[idx], m["depth"].loc[idx]
    out: dict = {"n_cases": int(len(idx)), "compilers": {}}
    for c in comps:
        r = {"geo_2q": geo(n2[c], n2["qiskit_O3"])[0], "geo_depth": geo(dp[c], dp["qiskit_O3"])[0]}
        if "quspect_O3" in n2 and c != "quspect_O3":
            r["quspect_vs_2q_wtl"] = wtl(n2["quspect_O3"], n2[c])
        out["compilers"][c] = r
    return out


def guoq_trace(trace_file: Path) -> dict:
    """Convergence trace of a superoptimizer: geometric mean of (CX count at time t) / (input CX count)."""
    if not trace_file.exists():
        return {}
    recs = [json.loads(x) for x in trace_file.read_text().splitlines() if x.strip()]
    pts: dict[str, list[float]] = {}
    for r in recs:
        tr = r.get("trace_cx") or {}
        if not tr:
            continue
        final = list(tr.values())[-1]
        inp = r.get("input_cx") or 0
        if not final or not inp:
            continue
        for t, v in tr.items():
            if v is None:
                v = inp
            pts.setdefault(t, []).append(v / inp)
    return {
        t: {"geo_vs_input": float(np.exp(np.mean(np.log(v)))), "n": len(v)}
        for t, v in sorted(pts.items(), key=lambda kv: float(kv[0]))
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", choices=["final", "previous"], default="final")
    a = ap.parse_args(argv)
    allres = {}
    for name in SUITES:
        df, used = load_suite(suite_spec(name, a.version))
        if df.empty:
            continue
        s = summarize(name, df)
        s["sources"] = used
        allres[name] = s
    traces = {}
    for t in sorted(OUT.glob("traces/*/*.jsonl")):
        traces[f"{t.parent.name}/{t.stem}"] = guoq_trace(t)
    allres["_traces"] = traces
    (OUT / f"summary_{a.version}.json").write_text(
        json.dumps(allres, ensure_ascii=False, indent=1, default=lambda x: None) + "\n"
    )
    lines = [f"# Further opponents: quspect O3 of the {a.version} version (generated by analysis/competitors/analyze.py)", ""]
    for name, s in allres.items():
        if name.startswith("_"):
            continue
        lines.append(f"## {name}\n\nSources: {', '.join(s['sources'])}\n")
        lines.append("| compiler | cases | 2q ratio | depth ratio | 2q-depth ratio | quspect O3 W/T/L | quspect 2q ratio, same cases | seed 0: 2q ratio | status |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for c, r in s["compilers"].items():
            m = r.get("median", {})
            s0 = r.get("seed0", {})
            f = lambda x: "-" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"  # noqa: E731
            w = m.get("quspect_vs_2q_wtl")
            lines.append(
                f"| {c} | {m.get('n_cases', '-')} | {f(m.get('geo_2q'))} | {f(m.get('geo_depth'))} | "
                f"{f(m.get('geo_depth2q'))} | {'/'.join(map(str, w)) if w else '-'} | "
                f"{f(m.get('quspect_geo_2q_same_cases'))} | {f(s0.get('geo_2q'))} | {r['status']} |"
            )
        cc = s.get("common_cases") or {}
        if cc:
            lines.append("")
            lines.append(f"Cases on which all compilers of the suite succeeded ({cc['n_cases']}): " + "; ".join(
                f"{c} {r['geo_2q']:.3f} / {r['geo_depth']:.3f}"
                + (f" (quspect O3 W/T/L {'/'.join(map(str, r['quspect_vs_2q_wtl']))})" if "quspect_vs_2q_wtl" in r else "")
                for c, r in cc["compilers"].items()))
        lines.append("")
    if traces:
        lines.append("## Convergence traces (geometric mean of CX count / input CX count)\n")
        for k, v in traces.items():
            lines.append(f"- {k}: " + ", ".join(f"{t}s {x['geo_vs_input']:.3f} (n={x['n']})" for t, x in v.items()))
    (OUT / f"summary_{a.version}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
