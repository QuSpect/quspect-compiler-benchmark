"""Contribution-ladder figure: geometric-mean two-qubit count and depth relative to Qiskit O3 as the parts of
the compiler are enabled one at a time, starting from the naive pipeline.

Previous version: the inputs are the per-suite ``ladder_summary.json`` files (output of
``analysis.ablation.ladder --json``); with no arguments the four files under ``compilation/results`` are
used and the figure is written to ``paper/figures/previous/ablation_ladder.pdf``.

Final compiler: ``--final analysis/ablation/final_summary.json`` takes the ladder of each suite from that
file (Large-20 has no ladder) and writes ``paper/figures/final/ablation_ladder.pdf``.

Usage (from the repository root)::

    python -m analysis.ablation.ladder_figure [<suite>=<ladder_summary.json> ...] [--ladder A]
    python -m analysis.ablation.ladder_figure --final analysis/ablation/final_summary.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analysis.ablation import ladder

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 8,
        "axes.labelsize": 8,
        "axes.titlesize": 8.5,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "pdf.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }
)

INK2, MUTED, GRID = "#52514e", "#8a8984", "#e4e3df"
BLUE, LIGHT = "#2a78d6", "#86b6ef"
SUITE = {
    "qasm_cz": "Standard-42 (CZ)",
    "full": "Synthetic (CZ)",
    "large_std": "Large-20 (CZ)",
    "arxiv": "arXiv evaluation (CZ)",
    "devset": "devset (CZ)",
}
REPO = Path(__file__).resolve().parents[2]
RES = REPO / "compilation" / "results"
FIGURES = REPO / "paper" / "figures"
# previous version: suite -> grouped-ablation result directory holding ladder_summary.json
PREVIOUS = {
    "qasm_cz": "20261107-030642_previous-ablation-grp-qasm-cz",
    "full": "20261107-035944_previous-ablation-grp-full",
    "large_std": "20261107-024431_previous-ablation-grp-large",
    "arxiv": "20261107-035944_previous-ablation-grp-arxiv",
}
# final compiler: suite key in final_summary.json -> suite
FINAL = {"Std-42 CZ": "qasm_cz", "Synthetic": "full", "arXiv": "arxiv", "devset": "devset"}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("suites", nargs="*", help="<suite>=<ladder_summary.json>")
    p.add_argument("--ladder", default="A")
    p.add_argument("--out", type=Path, default=None)
    p.add_argument(
        "--final",
        type=Path,
        default=None,
        help="final_summary.json: use the ladder of each suite in it (Large-20 has none)",
    )
    a = p.parse_args()
    data = []
    if a.final is not None:
        final = json.loads(a.final.read_text())
        for k, name in FINAL.items():
            data.append((name, final[k]["ladder"]))
        steps = ladder.LADDERS_FINAL[a.ladder]
        if a.out is None:
            a.out = FIGURES / "final" / "ablation_ladder.pdf"
    else:
        items = a.suites or [f"{k}={RES / d / 'ladder_summary.json'}" for k, d in PREVIOUS.items()]
        for item in items:
            name, path = item.split("=", 1)
            data.append((name, json.loads(Path(path).read_text())))
        steps = ladder.LADDERS[a.ladder]
        if a.out is None:
            a.out = FIGURES / "previous" / "ablation_ladder.pdf"
    # Tick labels come from the ladder definition (matched by configuration name), not from the text stored
    # in the summary files.
    labels = [label for label, _ in steps]
    fig, axes = plt.subplots(
        1, len(data), figsize=(7.0, 2.5), sharey=True, constrained_layout=True
    )
    for ax, (name, s) in zip(axes, data, strict=True):
        rows = s["ladders"][a.ladder]
        two = [r for r in rows if r["metric"] == "n_2q"]
        dep = [r for r in rows if r["metric"] == "depth"]
        assert [r["config"] for r in two] == [cfg for _, cfg in steps], name
        x = range(len(two))
        ax.bar(
            x,
            [r["vs_qiskit"] for r in two],
            width=0.62,
            color=BLUE,
            zorder=2,
            label="two-qubit gates",
        )
        ax.plot(
            x,
            [r["vs_qiskit"] for r in dep],
            color=INK2,
            marker="o",
            ms=2.8,
            lw=0.9,
            zorder=3,
            label="depth",
        )
        ax.axhline(1.0, color=MUTED, lw=0.7, ls="--", zorder=1)
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels, rotation=55, ha="right")
        ax.set_title(f"{SUITE.get(name, name)}\n(n={s['cases']})", fontsize=7)
        ax.yaxis.grid(True, color=GRID, lw=0.5, zorder=0)
        for i, r in enumerate(two):
            ax.text(
                i,
                0.42,
                f"{r['vs_qiskit']:.2f}",
                ha="center",
                va="bottom",
                rotation=90,
                fontsize=5.5,
                color="white",
                zorder=4,
            )
    axes[0].set_ylabel("ratio to Qiskit O3 (geo. mean)")
    axes[0].set_ylim(0.4, None)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncol=2, frameon=False)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, metadata={"CreationDate": None})
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
