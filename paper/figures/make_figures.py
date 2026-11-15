"""Generate the vector (PDF) figures of the paper from the data package.

Usage (from the repository root)::

    python paper/figures/make_figures.py --version final      # -> paper/figures/final/
    python paper/figures/make_figures.py --version previous   # -> paper/figures/previous/ (same figures, previous version)

Inputs are read from ``data_package/data_<version>/`` (written by ``data_package/make_all.py --version <version>``)
and, for panel (d) of the dataset figure, from the result directories located by ``data_package/lib/common.py``.
Every number drawn is computed from those files.  Numbers quoted in the text of the paper that are not printed in a
table are written to ``derived.json`` next to the figures.

Figures written: ``arxiv_dataset``, ``arxiv_forest``, ``arxiv_distribution``, ``heatmap``, ``scatter_best_opponent``,
``hw_success``, ``hw_depth``.  (The ablation figures ``ablation_ladder.pdf`` are produced by
``analysis/ablation/ladder_figure.py``.)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA = REPO / "data_package" / "data_final"  # main() redirects it
sys.path.insert(0, str(REPO))
from data_package.lib import common as C  # noqa: E402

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

INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
COL = {
    "quspect_O3": "#2a78d6",
    "quspect_O1": "#86b6ef",
    "qiskit_O3": "#1baf7a",
    "qiskit_O1": "#eda100",
    "tket_O2": "#e34948",
    "cirq": "#eb6834",
    "qmap": "#008300",
    "qmap_exact": "#8a8984",
    "bqskit_O2": "#6250d6",
}
LABEL = {
    "quspect_O3": "quspect O3",
    "quspect_O1": "quspect O1",
    "quspect_O0": "quspect O0",
    "qiskit_O3": "Qiskit O3",
    "qiskit_O1": "Qiskit O1",
    "tket_O2": "tket O2",
    "cirq": "Cirq",
    "qmap": "QMAP (heur.)",
    "qmap_exact": "QMAP (exact)",
    "bqskit_O2": "BQSKit O2",
}
SUITE = {
    "arxiv": "arXiv evaluation (CZ)",
    "qasm_cz": "Standard-42 (CZ)",
    "qasm_cx": "Standard-42 (CX)",
    "qasm_ibm": "Standard-42 (IBM)",
    "full": "Synthetic (CZ)",
    "large_std": "Large-20 (CZ)",
}
DERIVED: dict = {}


def style(ax, grid="y"):
    ax.tick_params(colors=INK2, length=2.5)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.5, zorder=0)
        ax.set_axisbelow(True)


OUT = HERE / "final"  # output directory; main() redirects it


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)


def load():
    fin = pd.read_csv(DATA / "comparison.csv")
    cases = pd.read_csv(DATA / "per_case.csv")
    st = json.loads((DATA / "arxiv_dataset_stats.json").read_text())
    hw = json.loads((DATA / "hardware.json").read_text())
    return fin, cases, st, hw


def pair_ratios(cases, suite, comp, metric, ref="qiskit_O3"):
    s = cases[cases.suite == suite]
    a, b = f"{comp}__{metric}", f"{ref}__{metric}"
    if a not in s or b not in s:
        return np.array([])
    sub = s[[a, b]].dropna()
    sub = sub[(sub[a] > 0) & (sub[b] > 0)]
    return (sub[a] / sub[b]).to_numpy()


def pair_ratios_grouped(cases, suite, comp, metric, ref="qiskit_O3"):
    """Per-case ratios with their circuit names (for the circuit-cluster bootstrap)."""
    s = cases[cases.suite == suite]
    a, b = f"{comp}__{metric}", f"{ref}__{metric}"
    if a not in s or b not in s:
        return np.array([]), np.array([])
    sub = s[["circuit", a] if a == b else ["circuit", a, b]].dropna()
    sub = sub[(sub[a] > 0) & (sub[b] > 0)]
    return (sub[a] / sub[b]).to_numpy(), sub["circuit"].to_numpy()


def cluster_boot_ci(r, groups, n=2000, seed=0):
    """Geometric mean of ``r`` with a 95% bootstrap interval that resamples whole clusters
    (circuits), so that the topologies of one circuit are not treated as independent."""
    lr = np.log(r)
    keys, inv = np.unique(groups, return_inverse=True)
    sums = np.bincount(inv, weights=lr, minlength=len(keys))
    cnts = np.bincount(inv, minlength=len(keys)).astype(float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), size=(n, len(keys)))
    m = sums[idx].sum(axis=1) / cnts[idx].sum(axis=1)
    return float(np.exp(lr.mean())), float(np.exp(np.percentile(m, 2.5))), float(np.exp(np.percentile(m, 97.5)))


def boot_ci(r, n=2000, seed=0):
    lr = np.log(r)
    rng = np.random.default_rng(seed)
    m = lr[rng.integers(0, len(lr), size=(n, len(lr)))].mean(axis=1)
    return float(np.exp(lr.mean())), float(np.exp(np.percentile(m, 2.5))), float(np.exp(np.percentile(m, 97.5)))


# ---------------------------------------------------------------- main comparison


def fig_arxiv_forest(fin, cases):
    f = fin[fin.suite == "arxiv"].set_index("compiler")
    comps = [c for c in C.COMPILER_ORDER if c in f.index and c != "quspect_O0"]
    order = sorted(comps, key=lambda c: f.loc[c, "geo_2q"])
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.4), sharey=True)
    ci = {}
    for ax, (m, name) in zip(axes, [("2q", "(a) 2q count"), ("depth", "(b) depth"), ("depth2q", "(c) 2q depth")]):
        style(ax, grid="x")
        for i, c in enumerate(order):
            r, grp = pair_ratios_grouped(cases, "arxiv", c, m)
            g, lo, hi = (1.0, 1.0, 1.0) if c == "qiskit_O3" else cluster_boot_ci(r, grp)
            ci[f"{c}__{m}"] = [round(g, 4), round(lo, 4), round(hi, 4), int(len(r))]
            ax.plot([lo, hi], [i, i], color=COL[c], lw=1.0, solid_capstyle="butt", zorder=3)
            ax.plot([lo, lo], [i - 0.22, i + 0.22], color=COL[c], lw=1.0, zorder=3)
            ax.plot([hi, hi], [i - 0.22, i + 0.22], color=COL[c], lw=1.0, zorder=3)
            ax.scatter([g], [i], s=14 if c.startswith("quspect") else 9, color=COL[c], edgecolor="white", lw=0.5, zorder=4)
            ax.text(max(hi, g) * 1.04, i, f"{round(g, 4):.3f}", va="center", fontsize=6.3,  # same rounding as the tables
                    color=INK if c == "quspect_O3" else INK2, fontweight="bold" if c == "quspect_O3" else None)
        ax.axvline(1, color=INK2, lw=0.8)
        ax.set_xscale("log")
        ax.set_xticks([0.6, 0.8, 1, 1.5, 2])
        ax.set_xticklabels(["0.6", "0.8", "1", "1.5", "2"])
        ax.minorticks_off()
        ax.set_xlim(0.55, 2.9)
        ax.set_title(name, loc="left")
        ax.set_xlabel("ratio to Qiskit O3 (log)")
    axes[0].set_yticks(range(len(order)))
    axes[0].set_yticklabels([LABEL[c] for c in order])
    axes[0].invert_yaxis()
    DERIVED["arxiv_bootstrap_ci"] = ci  # circuit-cluster bootstrap (55 clusters)
    save(fig, "arxiv_forest")


def fig_arxiv_distribution(fin, cases):
    f = fin[fin.suite == "arxiv"].set_index("compiler")
    comps = [c for c in C.COMPILER_ORDER if c in f.index and c not in ("quspect_O0", "qiskit_O3")]
    order = sorted(comps, key=lambda c: f.loc[c, "geo_2q"])
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    style(ax, grid="x")
    rng = np.random.default_rng(1)
    frac = {}
    for i, c in enumerate(order):
        r = pair_ratios(cases, "arxiv", c, "2q")
        ax.scatter(r, i + rng.uniform(-0.27, 0.27, len(r)), s=3, color=COL[c], alpha=0.5, lw=0, zorder=2)
        q1, med, q3 = np.percentile(r, [25, 50, 75])
        ax.plot([q1, q3], [i, i], color=INK, lw=2.4, solid_capstyle="butt", zorder=3)
        ax.scatter([med], [i], marker="|", s=90, color="white", lw=1.4, zorder=4)
        frac[c] = [round(float((r < 1).mean()), 4), round(float((r > 1).mean()), 4), int(len(r))]
        ax.text(3.45, i, f"{(r < 1).mean():.0%} / {(r > 1).mean():.0%}", va="center", fontsize=6.2, color=INK2)
    ax.text(3.45, -0.95, "fewer / more", fontsize=6.2, color=INK2)
    ax.axvline(1, color=INK2, lw=0.8)
    ax.set_xscale("log")
    ax.set_xlim(0.2, 3.3)
    ax.set_xticks([0.25, 0.5, 1, 2, 3])
    ax.set_xticklabels(["0.25", "0.5", "1", "2", "3"])
    ax.minorticks_off()
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([LABEL[c] for c in order])
    ax.set_ylim(len(order) - 0.5, -1.3)
    ax.set_xlabel("per-case 2q count / Qiskit O3 (log)")
    DERIVED["arxiv_fraction_fewer_more_than_qiskitO3"] = frac
    save(fig, "arxiv_distribution")


def fig_heatmap(fin):
    comps = [c for c in C.COMPILER_ORDER if c in set(fin.compiler) and c not in ("quspect_O0",)]
    suites = list(SUITE)
    fig, axes = plt.subplots(2, 1, figsize=(7.0, 3.9))
    cmap = LinearSegmentedColormap.from_list("div", ["#2a78d6", "#f3f2ee", "#eb6834"])
    piv_all = fin.set_index(["suite", "compiler"])
    for ax, (m, name) in zip(axes, [("2q", "(a) two-qubit gate count"), ("depth", "(b) circuit depth")]):
        M = np.full((len(suites), len(comps)), np.nan)
        for i, s in enumerate(suites):
            for j, c in enumerate(comps):
                if (s, c) in piv_all.index:
                    M[i, j] = piv_all.loc[(s, c), f"geo_{m}"]
        lm = np.log(M)
        lim = np.nanmax(np.abs(lm))
        cm = cmap.copy()
        cm.set_bad("#ffffff")
        ax.imshow(np.ma.masked_invalid(lm), cmap=cm, norm=TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim), aspect="auto")
        for i in range(len(suites)):
            for j in range(len(comps)):
                v = M[i, j]
                if np.isnan(v):
                    ax.text(j, i, "n/a", ha="center", va="center", fontsize=6.2,
                            color=MUTED, style="italic")
                    continue
                strong = abs(np.log(v)) > lim * 0.65
                ax.text(j, i, f"{v:.3f}", ha="center", va="center", fontsize=6.8,
                        color="white" if strong else INK, fontweight="bold" if comps[j] == "quspect_O3" else None)
        ax.set_xticks(range(len(comps)))
        ax.set_xticklabels([LABEL[c] for c in comps])
        ax.set_yticks(range(len(suites)))
        ax.set_yticklabels([SUITE[s] for s in suites])
        ax.xaxis.tick_top()
        ax.tick_params(length=0, colors=INK2)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_xticks(np.arange(-0.5, len(comps)), minor=True)
        ax.set_yticks(np.arange(-0.5, len(suites)), minor=True)
        ax.grid(which="minor", color="white", lw=1.5)
        ax.tick_params(which="minor", length=0)
        ax.set_title(name, loc="left", pad=16)
    fig.subplots_adjust(hspace=0.45)
    save(fig, "heatmap")


def fig_scatter(cases):
    suites = list(SUITE)
    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.5))
    counts = {}
    for ax, s in zip(axes.flat, suites):
        style(ax, grid="both")
        sub = cases[cases.suite == s]
        opp = [c for c in sub.columns if c.endswith("__2q") and not c.startswith("quspect") and "qmap_exact" not in c
               and sub[c].notna().any()]
        best = sub[opp].min(axis=1, skipna=True)
        q = sub["quspect_O3__2q"]
        ok = best.notna() & q.notna() & (best > 0) & (q > 0)
        x, y = best[ok], q[ok]
        cat = np.sign(y - x)
        for v, col, mk in ((0, MUTED, "o"), (1, "#eb6834", "^"), (-1, "#2a78d6", "o")):
            mm = cat == v
            ax.scatter(x[mm], y[mm], s=5, color=col, marker=mk, alpha=0.8, lw=0, zorder=3 if v else 2)
        lo, hi = min(x.min(), y.min()) * 0.8, max(x.max(), y.max()) * 1.25
        ax.plot([lo, hi], [lo, hi], color=INK2, lw=0.6)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        nb, nt, nw = int((cat < 0).sum()), int((cat == 0).sum()), int((cat > 0).sum())
        counts[s] = [nb, nt, nw]
        ax.set_title(SUITE[s], loc="left")
        ax.text(0.04, 0.96, f"fewer {nb} / tie {nt} / more {nw}", transform=ax.transAxes, va="top", fontsize=6.2, color=INK2)
        names = [LABEL[c.split('__')[0]] for c in opp]
        ax.text(0.04, 0.87, f"{len(names)} opponents", transform=ax.transAxes, va="top", fontsize=5.8, color=MUTED)
        ax.set_xlabel("best opponent 2q count", fontsize=7)
        ax.set_ylabel("quspect O3 2q count", fontsize=7)
    h = [Line2D([], [], ls="", marker="o", ms=3, color="#2a78d6", label="quspect fewer"),
         Line2D([], [], ls="", marker="o", ms=3, color=MUTED, label="tie"),
         Line2D([], [], ls="", marker="^", ms=3, color="#eb6834", label="quspect more")]
    fig.legend(handles=h, frameon=False, ncol=3, loc="upper right", bbox_to_anchor=(0.99, 1.03))
    fig.subplots_adjust(wspace=0.38, hspace=0.5)
    DERIVED["best_opponent_wtl_by_suite"] = counts
    save(fig, "scatter_best_opponent")


# ---------------------------------------------------------------- dataset


def fig_dataset(st):
    fig, axes = plt.subplots(1, 4, figsize=(7.0, 1.9), gridspec_kw={"width_ratios": [1, 1, 0.9, 1.3]})
    c1 = "#2a78d6"
    ax = axes[0]
    style(ax)
    d = st["n_qubits"]["distribution"]
    ks = [int(k) for k in d]
    ax.bar(ks, list(d.values()), color=c1, width=0.75, zorder=2)
    ax.set_xticks([3, 5, 7, 10, 16])
    ax.set_xlabel("qubits")
    ax.set_ylabel("circuits")
    ax.set_title("(a) width", loc="left")
    ax = axes[1]
    style(ax)
    v = [r["input_n_2q"] for r in st["per_circuit"] if r.get("input_n_2q") == r.get("input_n_2q")]
    ax.hist(v, bins=np.geomspace(4, 200, 12), color=c1, rwidth=0.85, zorder=2)
    ax.set_xscale("log")
    ax.set_xticks([5, 10, 20, 50])
    ax.set_xticklabels(["5", "10", "20", "50"])
    ax.minorticks_off()
    ax.axvline(np.median(v), color=INK2, lw=0.8, ls=(0, (3, 2)))
    ax.set_xlabel("CZ count (unoptimized)")
    ax.set_title("(b) size", loc="left")
    ax = axes[2]
    style(ax, grid="x")
    en = {"simulation": "physics simulation", "algorithm": "algorithm", "arithmetic": "arithmetic/reversible",
          "ansatz": "variational ansatz", "other": "other", "decomposition": "gate decomposition",
          "state_prep": "state preparation"}
    tc = sorted(st["topic_category"].items(), key=lambda kv: kv[1]["n_circuits"])
    ax.barh([en[k] for k, _ in tc], [x["n_circuits"] for _, x in tc], color=c1, height=0.65, zorder=2)
    for i, (_, x) in enumerate(tc):
        ax.text(x["n_circuits"] + 0.3, i, str(x["n_circuits"]), va="center", fontsize=6.2, color=INK2)
    ax.tick_params(axis="y", labelsize=6.3)
    ax.set_title("(c) topic", loc="left")
    ax = axes[3]
    style(ax, grid="both")
    tags = (("previous-arxiv-cz", "arXiv evaluation (55)", "#2a78d6", "o"), ("previous-std-cz", "Standard-42", "#eda100", "s"),
            ("previous-large", "Large-20", "#6250d6", "^"))
    for tag, lab, col, mk in tags:
        dd = C.find_run(tag)
        if dd is None:
            continue
        df = C.load_run(dd).drop_duplicates("circuit")
        ax.scatter(df["n_logical"], df["input_n_2q"], s=9, color=col, marker=mk, alpha=0.85, lw=0.3, edgecolor="white", label=lab, zorder=3)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([3, 10, 30, 100])
    ax.set_xticklabels(["3", "10", "30", "100"])
    ax.minorticks_off()
    ax.set_xlabel("qubits")
    ax.set_ylabel("CZ count")
    ax.legend(frameon=False, fontsize=5.8, loc="upper left", handletextpad=0.2)
    ax.set_title("(d) vs. tuning suites", loc="left")
    fig.subplots_adjust(wspace=0.95)
    save(fig, "arxiv_dataset")


# ---------------------------------------------------------------- hardware

HW = ["quspect_O3", "qiskit_O3", "tket_O2"]
WL = {"bv_ones_10": "BV-10", "iqft_6": "IQFT-6", "adder_8": "Adder-8"}
DEV = {"QZ01-repetition_code": "(a) chain (16 couplers)", "QZ01-surface_code": "(b) grid (24 couplers)"}


def fig_hw_success(hw):
    cells = pd.DataFrame(hw["cells"])
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.2), sharey=True)
    w = 0.26
    hatches = {"quspect_O3": None, "qiskit_O3": "////", "tket_O2": "...."}
    for ax, dev in zip(axes, DEV):
        style(ax)
        sub = cells[cells.device == dev]
        for k, c in enumerate(HW):
            xs, ps, lo, hi = [], [], [], []
            for i, wl in enumerate(WL):
                r = sub[(sub.workload == wl) & (sub.compiler == c)].iloc[0]
                xs.append(i + (k - 1) * w)
                ps.append(r.p)
                lo.append(r.p - r.wilson_lo)
                hi.append(r.wilson_hi - r.p)
            ax.bar(xs, ps, width=w * 0.9, color=COL[c], label=LABEL[c], zorder=2, hatch=hatches[c], edgecolor="white", lw=0.3)
            ax.errorbar(xs, ps, yerr=[lo, hi], fmt="none", ecolor=INK, elinewidth=0.6, capsize=1.5, zorder=3)
            for x, p in zip(xs, ps):
                ax.text(x, p + 0.017, f"{p:.2f}", ha="center", fontsize=5.6, color=INK2)
        ax.set_xticks(range(3))
        ax.set_xticklabels(list(WL.values()))
        ax.set_title(DEV[dev], loc="left")
        ax.set_ylim(0, 0.66)
    axes[0].set_ylabel("success probability")
    axes[1].tick_params(labelleft=True)
    axes[1].legend(frameon=False, loc="upper right")
    fig.subplots_adjust(wspace=0.12)
    save(fig, "hw_success")


def fig_hw_depth(hw):
    cells = pd.DataFrame(hw["cells"])
    fig, axes = plt.subplots(1, 2, figsize=(3.4, 1.9), sharey=True)
    marks = {"bv_ones_10": "o", "iqft_6": "s", "adder_8": "^"}
    for ax, (m, name) in zip(axes, [("depth", "total depth"), ("n_cz", "CZ count")]):
        style(ax, grid="both")
        for c in HW:
            for wl, mk in marks.items():
                s = cells[(cells.compiler == c) & (cells.workload == wl)]
                ax.scatter(s[m], s.p, color=COL[c], marker=mk, s=14, edgecolor="white", lw=0.4, zorder=3)
        ax.set_yscale("log")
        ax.set_yticks([0.05, 0.1, 0.2, 0.5])
        ax.set_yticklabels(["0.05", "0.1", "0.2", "0.5"])
        ax.minorticks_off()
        ax.set_xlabel(name)
    axes[0].set_ylabel("success probability")
    h = [Line2D([], [], ls="", marker="o", ms=3.5, color=COL[c], label=LABEL[c]) for c in HW]
    h += [Line2D([], [], ls="", marker=mk, ms=3.5, color=MUTED, label=WL[wl]) for wl, mk in marks.items()]
    fig.legend(handles=h, frameon=False, ncol=3, fontsize=5.8, loc="upper center", bbox_to_anchor=(0.55, 1.13))
    fig.subplots_adjust(wspace=0.12)
    # correlations (recomputed from hardware.json for the text)
    lp = np.log(cells.p.to_numpy())
    rk = lambda a: pd.Series(a).rank().to_numpy()  # noqa: E731
    DERIVED["hw_correlation"] = {
        "pearson_logp_depth": round(float(np.corrcoef(lp, cells.depth)[0, 1]), 3),
        "pearson_logp_cz": round(float(np.corrcoef(lp, cells.n_cz)[0, 1]), 3),
        "spearman_p_depth": round(float(np.corrcoef(rk(lp), rk(cells.depth))[0, 1]), 3),
        "spearman_p_cz": round(float(np.corrcoef(rk(lp), rk(cells.n_cz))[0, 1]), 3),
        "p_over_esp_min": round(float((cells.p / cells.esp).min()), 3),
        "p_over_esp_max": round(float((cells.p / cells.esp).max()), 3),
    }
    save(fig, "hw_depth")


def derived_failure(cases, st):
    a = cases[cases.suite == "arxiv"].copy()
    q, b = a["quspect_O3__2q"], a["bqskit_O2__2q"]
    lose = a[q > b]
    nq = {r["file"].removesuffix(".qasm"): r["n_qubits"] for r in st["per_circuit"]}
    lose_q = lose.circuit.map(lambda c: nq.get(c, np.nan))
    DERIVED["arxiv_losses_vs_bqskit"] = {
        "n_cases": int(len(lose)),
        "n_circuits": int(lose.circuit.nunique()),
        "by_topology": {k: int(v) for k, v in lose.groupby("topology_kind").size().items()},
        "qubits_of_lost_cases": {str(int(k)): int(v) for k, v in lose_q.value_counts().sort_index().items() if k == k},
        "cz_saved_by_bqskit_median": float((lose.quspect_O3__2q - lose.bqskit_O2__2q).median()),
        "cz_saved_by_bqskit_max": float((lose.quspect_O3__2q - lose.bqskit_O2__2q).max()),
        "depth_ratio_bqskit_over_quspect_on_lost_cases_geo": round(
            float(np.exp(np.log(lose.bqskit_O2__depth / lose.quspect_O3__depth).mean())), 3),
    }
    topo = {}
    for t, g in a.groupby("topology_kind"):
        rq = (g.quspect_O3__2q / g.qiskit_O3__2q)
        rb = (g.bqskit_O2__2q / g.qiskit_O3__2q).dropna()
        topo[t] = {"quspect_O3": round(float(np.exp(np.log(rq[rq > 0]).mean())), 3),
                   "bqskit_O2": round(float(np.exp(np.log(rb[rb > 0]).mean())), 3),
                   "tket_O2": round(float(np.exp(np.log((g.tket_O2__2q / g.qiskit_O3__2q)[lambda s: s > 0]).mean())), 3)}
    DERIVED["arxiv_geo_2q_by_topology"] = topo


def derived_bootstrap_variants(cases, st):
    """Alternative bootstrap intervals of the arXiv two-qubit ratio of quspect O3 quoted in the text:
    resampling the papers (all circuits and topologies of a paper together) and resampling the cases independently."""
    r, circ = pair_ratios_grouped(cases, "arxiv", "quspect_O3", "2q")
    paper = {x["file"].removesuffix(".qasm"): x["arxiv_id"].split("v")[0] for x in st["per_circuit"]}
    grp = np.array([paper[c] for c in circ])
    DERIVED["arxiv_bootstrap_ci_variants_quspect_O3_2q"] = {
        "paper_cluster": [round(v, 4) for v in cluster_boot_ci(r, grp)] + [int(len(set(grp)))],
        "independent_cases": [round(v, 4) for v in boot_ci(r)] + [int(len(r))],
    }


def main(argv=None):
    global DATA, OUT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", choices=["final", "previous"], default="final")
    ap.add_argument("--out", type=Path, help="output directory (default: paper/figures/<version>/)")
    a = ap.parse_args(argv)
    DATA = REPO / "data_package" / f"data_{a.version}"
    OUT = a.out.resolve() if a.out else HERE / a.version
    OUT.mkdir(parents=True, exist_ok=True)
    fin, cases, st, hw = load()
    fig_arxiv_forest(fin, cases)
    fig_arxiv_distribution(fin, cases)
    fig_heatmap(fin)
    fig_scatter(cases)
    fig_dataset(st)
    fig_hw_success(hw)
    fig_hw_depth(hw)
    derived_failure(cases, st)
    derived_bootstrap_variants(cases, st)
    (OUT / "derived.json").write_text(json.dumps(DERIVED, indent=1) + "\n")
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
