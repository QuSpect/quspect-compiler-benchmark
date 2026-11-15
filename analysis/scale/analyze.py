"""Device-scale experiment: Large-20 and the wide XL circuits on 127- to 156-qubit devices.

Reads ``compilation/results/*_previous-xl-*`` (quspect, Qiskit, tket and BQSKit; the runs are merged per basis) and
writes ``analysis/scale/summary_<version>.json`` and ``summary_<version>.md`` (the markdown is also printed).

Usage (from the repository root)::

    python analysis/scale/analyze.py --version final      # -> summary_final.{json,md}
    python analysis/scale/analyze.py --version previous   # -> summary_previous.{json,md}

``--version final``: the quspect O3 rows come from the runs of the final version (``*_final-xl-{cz,ibm}``; for the
comparison with the small Large-20 topologies, ``*_final-large``); Qiskit / tket / BQSKit are reused from the
``previous-xl`` runs.  ``--version previous``: quspect O3 of the previous version.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "compilation" / "results"
OUT = Path(__file__).resolve().parent
LARGE_PREVIOUS = RES / "20261029-234009_previous-large"
LARGE_EXT = RES / "20261030-015806_previous-large-ext"
MAIN = ["quspect_O3", "qiskit_O3", "tket_O2"]
REF = "qiskit_O3"
METRICS = ["n_2q", "depth", "depth_2q"]
TOPO_ORDER = ["ibm_eagle_127", "ibm_heron_156", "grid_12x12"]
VERSION = "final"


def _latest(pattern: str) -> list[Path]:
    hits = [d for d in sorted(RES.glob(pattern)) if (d / "results.csv").exists()]
    return hits[-1:]


def load(basis: str) -> pd.DataFrame:
    dirs = sorted(RES.glob(f"*_previous-xl-{basis}-*"))
    if VERSION == "final":
        dirs = [d for d in dirs if not d.name.endswith("-quspect")] + _latest(f"*_final-xl-{basis}")
    frames = []
    for d in dirs:
        f = d / "results.csv"
        if f.exists():
            df = pd.read_csv(f)
            df["run"] = d.name
            frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["suite"] = np.where(df.circuit.str.startswith("xl_"), "XL-wide", "Large-20")
    df["ok"] = df.status.astype(str).str.startswith("ok")
    return df


def gm(x: pd.Series) -> float:
    x = x.dropna()
    return float(np.exp(np.log(x).mean())) if len(x) else float("nan")


def wtl(a: pd.Series, b: pd.Series) -> tuple[int, int, int]:
    return int((a < b).sum()), int((a == b).sum()), int((a > b).sum())


def compare(df: pd.DataFrame, compilers: list[str]) -> dict:
    """Geometric-mean ratios to REF and win/tie/loss on the (circuit, topology) cases where all ``compilers`` succeeded."""
    ok = df[df.ok & df.compiler.isin(compilers)]
    piv = {m: ok.pivot_table(index=["circuit", "topology"], columns="compiler", values=m) for m in METRICS}
    common = piv["n_2q"].dropna(subset=compilers).index
    out: dict = {"cases": len(common)}
    for c in compilers:
        out[c] = {m: gm(piv[m].loc[common, c] / piv[m].loc[common, REF]) for m in METRICS}
    q = piv["n_2q"].loc[common]
    if "quspect_O3" in compilers:
        for c in compilers:
            if c != "quspect_O3":
                out[f"wtl_2q_vs_{c}"] = wtl(q["quspect_O3"], q[c])
        others = [c for c in compilers if c != "quspect_O3"]
        out["wtl_2q_vs_best"] = wtl(q["quspect_O3"], q[others].min(axis=1))
        d = piv["depth"].loc[common]
        out["wtl_depth_vs_qiskit"] = wtl(d["quspect_O3"], d[REF])
    return out


def _error_text(status: str, error) -> str:
    """Short English description of a failure (the raw message of the result file is not copied verbatim)."""
    text = "" if pd.isna(error) else str(error)
    if status == "invalid_coupling":
        m = re.match(r"\s*(\d+)", text)
        return f"{m.group(1)} two-qubit gates not on a coupling edge" if m else "two-qubit gates not on a coupling edge"
    return text if text.isascii() else ""


def failures(df: pd.DataFrame) -> list[dict]:
    bad = df[~df.ok]
    recs = bad[["circuit", "topology", "compiler", "status", "error"]].to_dict("records")
    for r in recs:
        r["error"] = _error_text(r["status"], r["error"])
    return recs


def fmt(x: float) -> str:
    return "-" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"


def table(rows: list[tuple[str, dict]], compilers: list[str]) -> str:
    head = "| scope | cases | " + " | ".join(f"{c} 2q / depth" for c in compilers) + " | quspect W/T/L vs Qiskit | vs tket | vs best of the others |"
    sep = "|" + "---|" * (2 + len(compilers) + 3)
    lines = [head, sep]
    for name, r in rows:
        cells = [f"{fmt(r[c]['n_2q'])} / {fmt(r[c]['depth'])}" for c in compilers]
        w = [r.get("wtl_2q_vs_qiskit_O3"), r.get("wtl_2q_vs_tket_O2"), r.get("wtl_2q_vs_best")]
        ws = ["/".join(map(str, x)) if x else "-" for x in w]
        lines.append(f"| {name} | {r['cases']} | " + " | ".join(cells) + " | " + " | ".join(ws) + " |")
    return "\n".join(lines)


def main(argv=None) -> None:
    global VERSION
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", choices=["final", "previous"], default="final")
    VERSION = ap.parse_args(argv).version
    summary: dict = {"version": VERSION}
    md: list[str] = []
    for basis in ("cz", "ibm"):
        df = load(basis)
        summary[basis] = {"runs": sorted(df.run.unique().tolist())}
        rows = []
        topos = [t for t in TOPO_ORDER if t in set(df.topology)]
        for suite in ("Large-20", "XL-wide", None):
            for topo in [*topos, None]:
                sub = df
                if suite:
                    sub = sub[sub.suite == suite]
                if topo:
                    sub = sub[sub.topology == topo]
                r = compare(sub, MAIN)
                name = f"{suite or 'all'} / {topo or 'all topologies'}"
                summary[basis][name] = r
                rows.append((name, r))
        md.append(f"## Basis {basis}: quspect O3 / Qiskit O3 / tket O2 (geometric-mean ratio to Qiskit O3)\n")
        md.append(table(rows, MAIN))
        r_all = summary[basis]["all / all topologies"]
        md.append(f"\nDepth: quspect vs Qiskit O3 W/T/L = {r_all['wtl_depth_vs_qiskit']}\n")
        md.append(
            "Two-qubit depth ratio (all cases): quspect "
            f"{fmt(r_all['quspect_O3']['depth_2q'])}, tket {fmt(r_all['tket_O2']['depth_2q'])}\n"
        )
        if "bqskit_O2" in set(df.compiler):
            comps = [*MAIN, "bqskit_O2"]
            rows_b = []
            for topo in [*topos, None]:
                sub = df if topo is None else df[df.topology == topo]
                r = compare(sub, comps)
                rows_b.append((f"cases BQSKit finished / {topo or 'all topologies'}", r))
                summary[basis][f"bqskit / {topo or 'all topologies'}"] = r
            md.append("\n### With BQSKit O2 (only the cases it finished)\n")
            md.append(table(rows_b, comps))
            b = df[df.compiler == "bqskit_O2"]
            md.append(f"\nBQSKit: {len(b)} cases attempted, {int(b.ok.sum())} finished, status: {b.status.value_counts().to_dict()}\n")
            q = df[df.ok].pivot_table(index=["circuit", "topology"], columns="compiler", values="n_2q").dropna(
                subset=["quspect_O3", "bqskit_O2"]
            )
            summary[basis]["wtl_quspect_vs_bqskit"] = wtl(q["quspect_O3"], q["bqskit_O2"])
            md.append(f"quspect O3 vs BQSKit O2 (two-qubit count) W/T/L = {summary[basis]['wtl_quspect_vs_bqskit']}\n")
        fails = failures(df)
        summary[basis]["failures"] = fails
        md.append(f"\n### Non-successful compilations ({len(fails)})\n")
        for f in fails:
            md.append(f"- {f['compiler']} / {f['circuit']} / {f['topology']}: {f['status']} {f['error']}")
        # per-case detail (two-qubit count)
        piv = df[df.ok].pivot_table(index=["circuit", "topology"], columns="compiler", values="n_2q")
        dep = df[df.ok].pivot_table(index=["circuit", "topology"], columns="compiler", values="depth")
        summary[basis]["per_case_n_2q"] = {f"{a}|{b}": v for (a, b), v in piv.to_dict("index").items()}
        summary[basis]["per_case_depth"] = {f"{a}|{b}": v for (a, b), v in dep.to_dict("index").items()}
        md.append(f"\n### Two-qubit count per case ({basis})\n")
        cols = [c for c in [*MAIN, "bqskit_O2"] if c in piv.columns]
        md.append("| circuit | topology | " + " | ".join(cols) + " |")
        md.append("|" + "---|" * (2 + len(cols)))
        for (c, t), row in piv[cols].iterrows():
            md.append(f"| {c} | {t} | " + " | ".join("-" if pd.isna(row[x]) else str(int(row[x])) for x in cols) + " |")
        md.append("")

    # comparison with the small ("just large enough") topologies of the Large-20 suite
    old = pd.read_csv(LARGE_PREVIOUS / "results.csv")
    if VERSION == "final":
        qf = pd.read_csv(_latest("*_final-large")[0] / "results.csv")
        old = pd.concat([qf[qf.compiler == "quspect_O3"], old[old.compiler != "quspect_O3"]], ignore_index=True)
    old["ok"] = old.status.astype(str).str.startswith("ok")
    md.append("## Large-20: smallest topologies that fit (main comparison) vs large devices (this experiment), CZ\n")
    md.append("| topology | cases | quspect 2q / depth | tket 2q / depth | quspect W/T/L vs Qiskit |")
    md.append("|---|---|---|---|---|")
    cmp_old = {}
    for kind in ("line", "grid", "heavy_hex", "full"):
        r = compare(old[old.topology_kind == kind], MAIN)
        cmp_old[kind] = r
        md.append(
            f"| {kind} (smallest that fits) | {r['cases']} | {fmt(r['quspect_O3']['n_2q'])} / {fmt(r['quspect_O3']['depth'])} | "
            f"{fmt(r['tket_O2']['n_2q'])} / {fmt(r['tket_O2']['depth'])} | {'/'.join(map(str, r['wtl_2q_vs_qiskit_O3']))} |"
        )
    new = load("cz")
    new = new[new.suite == "Large-20"]
    for topo in TOPO_ORDER:
        r = compare(new[new.topology == topo], MAIN)
        md.append(
            f"| {topo} | {r['cases']} | {fmt(r['quspect_O3']['n_2q'])} / {fmt(r['quspect_O3']['depth'])} | "
            f"{fmt(r['tket_O2']['n_2q'])} / {fmt(r['tket_O2']['depth'])} | {'/'.join(map(str, r['wtl_2q_vs_qiskit_O3']))} |"
        )
    summary["large20_small_topologies"] = cmp_old
    # same compiler: two-qubit count on the large device relative to the smallest heavy-hex / grid that fits
    # (does the extra embedding freedom help?)
    md.append("\nSame compiler, geometric-mean two-qubit ratio large device / smallest topology (<1: fewer gates on the large device):\n")
    md.append("| compiler | Eagle-127 / smallest heavy-hex | Heron-156 / smallest heavy-hex | grid 12x12 / smallest grid |")
    md.append("|---|---|---|---|")
    emb = {}
    for c in MAIN:
        o = old[(old.compiler == c) & old.ok]
        n_ = new[(new.compiler == c) & new.ok]
        vals = []
        for topo, kind in (("ibm_eagle_127", "heavy_hex"), ("ibm_heron_156", "heavy_hex"), ("grid_12x12", "grid")):
            a = n_[n_.topology == topo].set_index("circuit").n_2q
            b = o[o.topology_kind == kind].set_index("circuit").n_2q
            idx = a.index.intersection(b.index)
            vals.append(gm(a[idx] / b[idx]))
        emb[c] = vals
        md.append(f"| {c} | " + " | ".join(fmt(v) for v in vals) + " |")
    summary["embedding_ratio_vs_min_topology"] = emb

    # exact verification of the Clifford circuits
    cl = sorted(RES.glob("*_previous-xl-*/clifford_check*.csv"))
    if VERSION == "final":
        cl = [f for f in cl if "quspect" not in f.name] + sorted(RES.glob("*_final-xl-*/clifford_check*.csv"))
    if cl:
        cdf = pd.concat([pd.read_csv(f) for f in cl], ignore_index=True)
        md.append("\n## Exact verification of the Clifford circuits\n")
        g = cdf.groupby(["basis", "compiler", "status"]).size().reset_index(name="n")
        md.append(g.to_markdown(index=False))
        md.append(f"\nRecompilation identical to the recorded result: {int(cdf.same_as_recorded.sum())}/{len(cdf)}\n")
        summary["clifford_check"] = g.to_dict("records")
    md.insert(0, f"# Device-scale experiment: quspect O3 of the {VERSION} version (generated by analysis/scale/analyze.py)\n")
    (OUT / f"summary_{VERSION}.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, default=str) + "\n")
    (OUT / f"summary_{VERSION}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
