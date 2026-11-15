"""Generate the LaTeX tables of the paper from the data package and the hardware results.

Usage (from the repository root)::

    python paper/tables/make_tables.py --version final      # -> paper/tables/final/   (tables of the paper)
    python paper/tables/make_tables.py --version previous   # -> paper/tables/previous/ (same tables, previous version)

Inputs: ``data_package/data_<version>/`` (written by ``data_package/make_all.py --version <version>``) and, for
the two tables of the extended hardware study, ``hardware/results/20261107_extended-qz01/summary_all.json`` and
``hardware/results/20261108_final-extended-subset/compare_all.json``.

Tables written: ``main_comparison``, ``wtl``, ``failures``, ``arxiv_list``, ``hw_cells``, ``hw_pairs``,
``hw_extended`` (extended study, quspect v0.6.0 circuits) and, for ``--version final`` only,
``hw_extended_final`` (the rerun of 16 extended-study scenarios with the circuits of the final version).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
HW_RESULTS = REPO / "hardware" / "results"

LABEL = {
    "quspect_O3": "quspect O3",
    "quspect_O1": "quspect O1",
    "quspect_O0": "quspect O0",
    "qiskit_O3": "Qiskit O3",
    "qiskit_O1": "Qiskit O1",
    "tket_O2": "tket O2",
    "cirq": "Cirq",
    "qmap": "QMAP (heuristic)",
    "qmap_exact": "QMAP (exact)",
    "bqskit_O2": "BQSKit O2",
}
ORDER = list(LABEL)
SUITES = ["arxiv", "qasm_cz", "qasm_cx", "qasm_ibm", "full", "large_std"]
SUITE_HEAD = ["arXiv", "Std CZ", "Std CX", "Std IBM", "Synth.", "Large"]


def f3(x):
    return "--" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"


def main_comparison(fin: pd.DataFrame) -> str:
    piv = fin.set_index(["suite", "compiler"])
    rows = []
    for c in ORDER:
        cells = []
        for s in SUITES:
            if (s, c) in piv.index:
                r = piv.loc[(s, c)]
                g2, gd = r.geo_2q, r.geo_depth
                txt = f"{f3(g2)} / {f3(gd)}"
                if c == "quspect_O3":
                    txt = r"\textbf{" + f3(g2) + "} / \\textbf{" + f3(gd) + "}"
                cells.append(txt)
            else:
                cells.append("--")
        rows.append(LABEL[c] + " & " + " & ".join(cells) + r" \\")
    head = " & ".join(SUITE_HEAD)
    return "\n".join(
        [
            r"\begin{tabular}{l" + "c" * len(SUITES) + "}",
            r"\toprule",
            r"Compiler & " + head + r" \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
        ]
    )


def wtl(fin: pd.DataFrame) -> str:
    """quspect O3 vs. each compiler (two-qubit gate count, win/tie/loss) on every suite."""
    piv = fin.set_index(["suite", "compiler"])
    rows = []
    for c in [x for x in ORDER if x != "quspect_O0"]:
        cells = []
        for s in SUITES:
            if (s, c) in piv.index:
                r = piv.loc[(s, c)]
                w = r.quspect_vs_2q_wtl
                if c == "quspect_O3":
                    w = r"\emph{" + w + "}"
                cells.append(w)
            else:
                cells.append("--")
        rows.append(LABEL[c] + " & " + " & ".join(cells) + r" \\")
    return "\n".join(
        [
            r"\begin{tabular}{l" + "c" * len(SUITES) + "}",
            r"\toprule",
            r"vs. & " + " & ".join(SUITE_HEAD) + r" \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
        ]
    )


def failures(fin: pd.DataFrame) -> str:
    rows = []
    for _, r in fin.iterrows():
        bad = int(r.n_error) + int(r.n_timeout) + int(r.n_invalid)
        if bad == 0 and r.n_cases_ok == r.n_cases_total:
            continue
        rows.append(
            f"{SUITE_HEAD[SUITES.index(r.suite)]} & {LABEL[r.compiler]} & {int(r.n_runs)} & {int(r.n_error)} & "
            f"{int(r.n_timeout)} & {int(r.n_invalid)} & {int(r.n_cases_ok)}/{int(r.n_cases_total)} \\\\"
        )
    return "\n".join(
        [
            r"\begin{tabular}{llrrrrr}",
            r"\toprule",
            r"Suite & Compiler & runs & error & timeout & invalid & cases ok \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
        ]
    )


HWL = {"bv_ones_10": "BV-10", "iqft_6": "IQFT-6", "adder_8": "Adder-8"}
HWD = {"QZ01-repetition_code": "chain", "QZ01-surface_code": "grid"}


def hardware(hw: dict) -> tuple[str, str]:
    cells = pd.DataFrame(hw["cells"])
    rows = []
    for dev in HWD:
        for wl in HWL:
            sub = cells[(cells.device == dev) & (cells.workload == wl)]
            best = sub.p.max()
            for comp in ["quspect_O3", "qiskit_O3", "tket_O2"]:
                r = sub[sub.compiler == comp].iloc[0]
                p = f"{r.p:.3f}"
                if r.p == best:
                    p = r"\textbf{" + p + "}"
                rep = "/".join(f"{x:.3f}" for x in r.rep_p)
                rows.append(
                    f"{HWD[dev]} & {HWL[wl]} & {LABEL[comp]} & {int(r.n_cz)} & {int(r.depth_cz)} & {int(r.n_su2)} & "
                    f"{int(r.depth)} & {p} [{r.wilson_lo:.3f}, {r.wilson_hi:.3f}] & {rep} & {r.p_readout_corrected:.3f} & {r.esp:.3f} \\\\"
                )
            if not (dev == "QZ01-surface_code" and wl == "adder_8"):
                rows.append(r"\addlinespace[1pt]")
    t1 = "\n".join(
        [
            r"\begin{tabular}{lllrrrrlccc}",
            r"\toprule",
            r"Chip & Circuit & Compiler & CZ & CZ depth & SU(2) & depth & $p$ [95\% Wilson] & per-round $p$ & $p_{\mathrm{ro}}$ & ESP \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
        ]
    )
    rows = []
    for c in hw["comparisons"]:
        bp = "$<5\\times10^{-5}$" if c["boot_p"] == 0 else f"{c['boot_p']:.2g}"
        rows.append(
            f"{HWD[c['device']]} & {HWL[c['workload']]} & {LABEL[c['baseline']]} & ${c['delta']:+.3f}$ & {c['ratio']:.2f} & "
            f"$[{c['boot_lo']:+.3f}, {c['boot_hi']:+.3f}]$ & {bp} & {c['rep_wins']} \\\\"
        )
    t2 = "\n".join(
        [
            r"\begin{tabular}{lllrrcrc}",
            r"\toprule",
            r"Chip & Circuit & vs. & $\Delta p$ & ratio & bootstrap 95\% CI & $p_{\mathrm{boot}}$ & rounds won \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
        ]
    )
    return t1, t2


TOPIC = {"simulation": "sim.", "algorithm": "alg.", "arithmetic": "arith.", "ansatz": "ansatz", "other": "other",
         "decomposition": "decomp.", "state_prep": "prep."}


def arxiv_list(st: dict) -> str:
    rows = []
    for r in sorted(st["per_circuit"], key=lambda x: x["file"]):
        name = r["file"].removesuffix(".qasm")
        aid = r["arxiv_id"].split("v")[0]
        short = name.split("_", 1)[1]
        short = short.rsplit("_", 1)[0].replace("_", r"\_")
        rows.append(f"{aid} & \\texttt{{{short}}} & {TOPIC.get(r['category'], r['category'])} & {r['n_qubits']} & {int(r['input_n_2q'])} \\\\")
    half = (len(rows) + 1) // 2
    head = [r"\begin{tabular}[t]{llcrr}", r"\toprule", r"arXiv & circuit & topic & $n$ & CZ \\", r"\midrule"]
    tail = [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(head + rows[:half] + tail + [r"\hfill"] + head + rows[half:] + tail)


# ---------------------------------------------------------------- extended hardware study

EXT_DEV = {"QZ01-repetition_code": "chain", "QZ01-surface_code": "grid"}
EXT_SCENARIO = {
    "bv10_a": "BV-10 a", "bv10_b": "BV-10 b", "iqft6_a": "IQFT-6 a", "iqft6_b": "IQFT-6 b",
    "adder8_a": "Adder-8 a", "adder8_b": "Adder-8 b", "qaoa8_a": "QAOA-8 a", "qaoa8_b": "QAOA-8 b",
    "ghz10_a": "GHZ-10 a", "ghz10_b": "GHZ-10 b", "grover3_a": "Grover-3 a", "grover3_b": "Grover-3 b",
    "draper6_a": "QFT adder a", "draper6_b": "QFT adder b", "w8_a": "W-8", "w8_b": "W-7",
    "hshift6_a": "Hidden shift a", "hshift6_b": "Hidden shift b",
}
EXT_SUBSET_ORDER = ["grover3_a", "grover3_b", "adder8_a", "adder8_b", "qaoa8_a", "qaoa8_b", "draper6_a", "draper6_b",
                    "hshift6_a", "hshift6_b"]
VERDICT = {"win": "$+$", "loss": "$-$", "tie": "0"}


def _sgn(x: float) -> str:
    t = f"{abs(x):.3f}"
    if float(t) == 0:
        return t
    return ("$+$" if x > 0 else "$-$") + t


def _mean_int(v) -> str:
    return f"{sum(v) / len(v):.0f}"


def _delta(avg: dict, verdict: str) -> str:
    return f"{_sgn(avg['delta'])} [{_sgn(avg['lo'])}, {_sgn(avg['hi'])}] & {VERDICT[verdict]}"


def hw_extended() -> str:
    """Extended study (36 scenarios, quspect v0.6.0 circuits): seed-averaged metric, 6 rounds."""
    s = json.loads((HW_RESULTS / "20261107_extended-qz01" / "summary_all.json").read_text())
    comp = {(c["device"], c["workload"], c["baseline"]): c for c in s["comparisons"]}
    rows = []
    for dev in EXT_DEV:
        if rows:
            rows.append(r"\midrule")
        for wl in EXT_SCENARIO:
            q, t = comp[(dev, wl, "qiskit_O3")], comp[(dev, wl, "tket_O2")]
            cz = "/".join(_mean_int(v) for v in (q["cz_q"], q["cz_b"], t["cz_b"]))
            dep = "/".join(_mean_int(v) for v in (q["depth_q"], q["depth_b"], t["depth_b"]))
            p = "/".join(f"{x:.3f}" for x in (q["avg"]["q"], q["avg"]["b"], t["avg"]["b"]))
            rows.append(f"{EXT_DEV[dev]} & {EXT_SCENARIO[wl]} & {cz} & {dep} & {p} & "
                        f"{_delta(q['avg'], q['verdict_avg'])} & {_delta(t['avg'], t['verdict_avg'])} \\\\")
    return "\n".join(
        [
            r"\begin{tabular}{llccclclc}",
            r"\toprule",
            r"Graph & Scenario & CZ q/Q/t & Depth q/Q/t & $p$ q / Q / t & $\Delta$ vs Qiskit O3 [95\% CI] & & $\Delta$ vs tket O2 [95\% CI] & \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
        ]
    )


def hw_extended_final() -> str:
    """Rerun of the extended-study scenarios whose quspect circuit changed (final-version circuits, baselines unchanged)."""
    c = json.loads((HW_RESULTS / "20261108_final-extended-subset" / "compare_all.json").read_text())
    comp = {(r["device"], r["workload"], r["baseline"]): r for r in c["rows"]}
    rows = []
    for dev in EXT_DEV:
        for wl in EXT_SUBSET_ORDER:
            if (dev, wl, "qiskit_O3") not in comp:
                continue
            q, t = comp[(dev, wl, "qiskit_O3")], comp[(dev, wl, "tket_O2")]
            cz = (f"{_mean_int(q['old']['cz_q'])}$\\to${_mean_int(q['new']['cz_q'])}/"
                  f"{_mean_int(q['new']['cz_b'])}/{_mean_int(t['new']['cz_b'])}")
            p = "/".join(f"{x:.3f}" for x in (q["new"]["avg"]["q"], q["new"]["avg"]["b"], t["new"]["avg"]["b"]))
            rows.append(f"{EXT_DEV[dev]} & {EXT_SCENARIO[wl]} & {cz} & {p} & "
                        f"{_delta(q['new']['avg'], q['new']['verdict_avg'])} & "
                        f"{_delta(t['new']['avg'], t['new']['verdict_avg'])} \\\\")
    return "\n".join(
        [
            r"\begin{tabular}{llcclclc}",
            r"\toprule",
            r"Graph & Scenario & CZ q (v0.6.0$\to$final)/Q/t & $p$ q / Q / t & $\Delta$ vs Qiskit O3 [95\% CI] & & $\Delta$ vs tket O2 [95\% CI] & \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
        ]
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", choices=["final", "previous"], default="final")
    ap.add_argument("--out", type=Path, help="output directory (default: paper/tables/<version>/)")
    a = ap.parse_args(argv)
    data = REPO / "data_package" / f"data_{a.version}"
    out_dir = a.out.resolve() if a.out else HERE / a.version
    out_dir.mkdir(parents=True, exist_ok=True)
    fin = pd.read_csv(data / "comparison.csv")
    st = json.loads((data / "arxiv_dataset_stats.json").read_text())
    hw = json.loads((data / "hardware.json").read_text())
    out = {
        "main_comparison": main_comparison(fin),
        "wtl": wtl(fin),
        "failures": failures(fin),
        "arxiv_list": arxiv_list(st),
    }
    out["hw_cells"], out["hw_pairs"] = hardware(hw)
    out["hw_extended"] = hw_extended()
    if a.version == "final":
        out["hw_extended_final"] = hw_extended_final()
    for k, v in out.items():
        (out_dir / f"{k}.tex").write_text("% generated by make_tables.py -- do not edit\n" + v + "\n")
    print(f"tables written to {out_dir}:", ", ".join(out))


if __name__ == "__main__":
    main()
