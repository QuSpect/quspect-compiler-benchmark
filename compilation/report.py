"""Generate a Markdown report and plots from results.csv.

Usage::

    python -m compilation.report compilation/results/<directory>
    python -m compilation.report compilation/results/<directory> --reference qiskit_O3
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

OK_STATUSES = ("ok", "ok_unverified")

# compiler -> fixed colour (the colour follows the compiler, not the order of appearance)
COMPILER_COLORS = {
    "quspect_O3": "#6250d6",
    "quspect_O1": "#2a78d6",
    "quspect_O0": "#eb6834",
    "qiskit_O3": "#1baf7a",
    "qiskit_O1": "#eda100",
    "tket_O2": "#e87ba4",
    "tket_O1": "#008300",
}
COMPILER_ORDER = list(COMPILER_COLORS)

TOPOLOGY_ORDER = ["line", "ring", "grid", "heavy_hex", "full"]

METRIC_LABELS = {
    "n_2q": "two-qubit gate count",
    "depth": "depth",
    "depth_2q": "two-qubit depth",
    "n_1q_runs": "non-trivial single-qubit runs",
}


def _geomean(values: pd.Series) -> float:
    values = values[values > 0]
    if values.empty:
        return float("nan")
    return math.exp(sum(math.log(v) for v in values) / len(values))


def _ordered(names: list[str], order: list[str]) -> list[str]:
    known = [n for n in order if n in names]
    return known + sorted(n for n in names if n not in order)


def per_case_median(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Median over seeds for every (circuit, topology, compiler); keeps only the cases on which
    all compilers succeeded."""
    ok = df[df["status"].isin(OK_STATUSES)]
    table = ok.pivot_table(
        index=["circuit", "topology_kind", "topology"],
        columns="compiler",
        values=metric,
        aggfunc="median",
    )
    compilers = df["compiler"].unique()
    return table.dropna(subset=[c for c in compilers if c in table.columns])


def ratio_summary(df: pd.DataFrame, metric: str, reference: str) -> pd.DataFrame:
    """Geometric-mean ratio compiler/reference per topology (< 1 means better than the reference)."""
    table = per_case_median(df, metric)
    if reference not in table.columns:
        return pd.DataFrame()
    table = table[table[reference] > 0]
    ratios = table.div(table[reference], axis=0)
    summary = ratios.groupby(level="topology_kind").agg(_geomean)
    summary.loc["all"] = ratios.agg(_geomean)
    cols = _ordered(list(summary.columns), COMPILER_ORDER)
    rows = _ordered(list(summary.index), [*TOPOLOGY_ORDER, "all"])
    return summary.loc[rows, cols]


def routing_overhead(df: pd.DataFrame) -> pd.DataFrame:
    """Geometric-mean two-qubit gate count per topology relative to full (no routing needed)."""
    table = per_case_median(df, "n_2q").reset_index()
    if "full" not in set(table["topology_kind"]):
        return pd.DataFrame()
    compilers = [c for c in table.columns if c not in ("circuit", "topology_kind", "topology")]
    base = table[table["topology_kind"] == "full"].set_index("circuit")[compilers]
    out = {}
    for kind, group in table[table["topology_kind"] != "full"].groupby("topology_kind"):
        g = group.set_index("circuit")[compilers]
        common = g.index.intersection(base.index)
        r = g.loc[common] / base.loc[common].where(base.loc[common] > 0)
        out[kind] = r.agg(_geomean)
    res = pd.DataFrame(out).T
    cols = _ordered(list(res.columns), COMPILER_ORDER)
    rows = _ordered(list(res.index), TOPOLOGY_ORDER)
    return res.loc[rows, cols]


def _fmt_ratio_table(t: pd.DataFrame) -> str:
    return t.to_markdown(floatfmt=".3f") if not t.empty else "_(no data)_"


def _detail_table(df: pd.DataFrame, kind: str, metric: str) -> str:
    table = per_case_median(df, metric)
    if kind not in table.index.get_level_values("topology_kind"):
        return ""
    t = table.xs(kind, level="topology_kind").droplevel("topology")
    t = t[_ordered(list(t.columns), COMPILER_ORDER)]
    ref = df.drop_duplicates("circuit").set_index("circuit")[f"input_{metric}"]
    lines = ["| circuit | input | " + " | ".join(t.columns) + " |"]
    lines.append("|---|---:|" + "---:|" * len(t.columns))
    for circuit, row in t.iterrows():
        best = row.min()
        cells = [f"**{v:g}**" if v == best else f"{v:g}" for v in row]
        inp = ref.get(circuit)
        inp_s = f"{inp:g}" if pd.notna(inp) else "-"
        lines.append(f"| {circuit} | {inp_s} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def plot_ratio(summary: pd.DataFrame, reference: str, path: Path, label: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.sans-serif"] = [
        "PingFang SC",
        "Heiti SC",
        "Arial Unicode MS",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False

    compilers = [c for c in summary.columns if c != reference]
    groups = list(summary.index)
    n = len(compilers)
    width = 0.8 / max(n, 1)

    fig, ax = plt.subplots(figsize=(1.6 + 1.5 * len(groups), 4.2), dpi=150)
    for k, comp in enumerate(compilers):
        xs = [g + (k - (n - 1) / 2) * width for g in range(len(groups))]
        ax.bar(
            xs,
            summary[comp].tolist(),
            width=width * 0.9,  # gap between bars
            color=COMPILER_COLORS.get(comp, "#6250d6"),
            label=comp,
            zorder=2,
        )
    ax.axhline(1.0, color="#52514c", linewidth=1, zorder=3)
    ax.text(
        -0.5,
        1.0,
        f"{reference} = 1",
        va="bottom",
        ha="left",
        fontsize=8,
        color="#52514c",
    )
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(groups)
    ax.set_ylabel(f"{label} (relative to {reference}, lower is better)")
    ax.grid(axis="y", color="#e4e3de", linewidth=0.8, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#b5b4ab")
    ax.spines["bottom"].set_color("#b5b4ab")
    ax.tick_params(colors="#52514c", labelsize=9)
    ax.legend(frameon=False, fontsize=8, ncol=min(n, 5), loc="upper left",
              bbox_to_anchor=(0, 1.12))
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def build_report(result_dir: Path, reference: str) -> str:
    df = pd.read_csv(result_dir / "results.csv")
    meta = json.loads((result_dir / "meta.json").read_text())
    compilers = _ordered(list(df["compiler"].unique()), COMPILER_ORDER)
    if reference not in compilers:
        reference = compilers[0]

    md: list[str] = ["# Compilation-quality benchmark report", ""]
    pk = meta.get("packages", {})
    md += [
        f"- Time: {meta.get('timestamp')}; machine: {meta.get('platform')}",
        "- Versions: " + ", ".join(f"{k} {v}" for k, v in pk.items()),
        f"- Target gate set: `{{{', '.join(meta.get('basis_gates', []))}}}`",
        f"- Size: {df['circuit'].nunique()} circuits x {df['topology'].nunique()} topology instances"
        f" x {len(compilers)} compilers x {df['seed'].nunique()} seeds = {len(df)} compilations",
        "- Median over seeds; the summaries only count the cases on which **all compilers succeeded**.",
        "",
    ]

    md += ["## 1. Validity and correctness", ""]
    status = df.pivot_table(
        index="compiler", columns="status", values="seed", aggfunc="count", fill_value=0
    )
    md += [status.loc[compilers].to_markdown(), ""]
    md += [
        "`ok` = gate set valid + connectivity valid + state-vector equivalent; `ok_unverified` = too many qubits for the equivalence check.",
        "",
    ]
    bad = df[~df["status"].isin(OK_STATUSES)]
    if not bad.empty:
        md += ["Failures:", ""]
        cols = ["compiler", "circuit", "topology", "seed", "status", "error"]
        md += [bad[cols].to_markdown(index=False), ""]

    md += ["## 2. Summary (geometric-mean ratio relative to " + reference + "; < 1 is better)", ""]
    for metric in ("n_2q", "depth_2q", "depth", "n_1q_runs"):
        summary = ratio_summary(df, metric, reference)
        md += [f"### {METRIC_LABELS[metric]}", "", _fmt_ratio_table(summary), ""]
        if metric in ("n_2q", "depth") and not summary.empty:
            png = f"ratio_{metric}.png"
            plot_ratio(summary, reference, result_dir / png, METRIC_LABELS[metric])
            md += [f"![{METRIC_LABELS[metric]}]({png})", ""]

    md += ["## 3. Routing overhead (two-qubit gate count relative to the full topology)", ""]
    md += [_fmt_ratio_table(routing_overhead(df)), ""]

    md += ["## 4. Details: two-qubit gate count (median over seeds, best in bold)", ""]
    kinds = _ordered(list(df["topology_kind"].unique()), TOPOLOGY_ORDER)
    for kind in kinds:
        t = _detail_table(df, kind, "n_2q")
        if t:
            md += [f"### {kind}", "", t, ""]

    md += ["## 5. Details: depth (median over seeds, best in bold)", ""]
    for kind in kinds:
        t = _detail_table(df, kind, "depth")
        if t:
            md += [f"### {kind}", "", t, ""]

    return "\n".join(md)


def main(argv: list[str] | None = None) -> Path:
    p = argparse.ArgumentParser(description="generate the compilation benchmark report")
    p.add_argument("result_dir")
    p.add_argument("--reference", default="qiskit_O3", help="reference compiler for the ratios")
    args = p.parse_args(argv)
    result_dir = Path(args.result_dir)
    out = result_dir / "report.md"
    out.write_text(build_report(result_dir, args.reference))
    print(f"report: {out}")
    return out


if __name__ == "__main__":
    main()
