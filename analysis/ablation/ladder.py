"""Grouped ablation and contribution ladder: geometric-mean ratios to the full quspect O3 and to Qiskit O3.

Input is a result directory of ``compilation.run`` that contains the ``quspect_O3`` baseline and the group
configurations ``quspect_O3_grp_<name>`` (run in the same job on the same machine), plus a result directory
that contains ``qiskit_O3`` for the same suite.

- each (circuit, topology) case is first reduced to the median over seeds;
- **common case set**: the cases in which the baseline, every group configuration and Qiskit O3 succeeded and
  the Qiskit two-qubit count and depth are positive. Every ladder step is evaluated on this one set, so the
  log increments of the steps add up exactly to the total gap;
- group table: geometric-mean ratio configuration / baseline and configuration / Qiskit O3, and
  better / same / worse against the baseline;
- ladder: ratio of each step to Qiskit O3, ratio between consecutive steps (the marginal contribution of the
  part enabled at that step), and the share of that step in the log-gap from the naive pipeline to full O3.

Usage (from the repository root)::

    python -m analysis.ablation.ladder <result dir> --qiskit <dir> [--json out.json]

``--final`` selects the configurations and ladders of the final compiler. Their compiler labels are
``quspect_O3_grp_final_<name>`` (plus ``quspect_O3_grp_post``); the group that removes all components added
in the final version is itself named ``final`` (label ``quspect_O3_grp_final_final``). The ladders
``LADDERS_FINAL`` place these components as one step, either after candidate selection (A) or directly after
the SABRE extensions (B).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import pandas as pd

OK = {"ok", "ok_unverified"}
BASE = "quspect_O3"
PREFIX = "quspect_O3_grp_"
KEY = ["circuit", "topology"]
METRICS = ("n_2q", "depth")

# Ladder: (part enabled at this step, configuration name). The first step is the naive pipeline, the last one
# the full O3 (baseline).
LADDERS: dict[str, list[tuple[str, str]]] = {
    "A": [
        ("naive", "naive"),
        ("+KAK (reference)", "allext_sabre2"),
        ("+SABRE ext.", "allext"),
        ("+synthesis", "ladA_synth"),
        ("+routing", "ladA_route"),
        ("+selection", "post"),
        ("+post (full)", BASE),
    ],
    "B": [
        ("naive", "naive"),
        ("+SABRE ext.", "allext_kak"),
        ("+KAK", "allext"),
        ("+routing", "ladB_route"),
        ("+synthesis", "ladA_route"),
        ("+selection", "post"),
        ("+post (full)", BASE),
    ],
    "C": [
        ("naive", "naive"),
        ("+KAK (reference)", "allext_sabre2"),
        ("+SABRE ext.", "allext"),
        ("+selection", "ladC_select"),
        ("+routing", "ladC_route"),
        ("+synthesis", "post"),
        ("+post (full)", BASE),
    ],
}


# Final compiler: naive = the four groups of the previous version and all final-round components removed;
# post = only the scheduling group removed.
LADDERS_FINAL: dict[str, list[tuple[str, str]]] = {
    "A": [
        ("naive", "naive"),
        ("+KAK (reference)", "allext_sabre2"),
        ("+SABRE ext.", "allext"),
        ("+synthesis", "ladA_synth"),
        ("+routing", "ladA_route"),
        ("+selection", "ladA_select"),
        ("+final round", "post"),
        ("+post (full)", BASE),
    ],
    "B": [
        ("naive", "naive"),
        ("+KAK (reference)", "allext_sabre2"),
        ("+SABRE ext.", "allext"),
        ("+final round", "ladB_final"),
        ("+synthesis", "ladB_synth"),
        ("+routing", "ladB_route"),
        ("+selection", "post"),
        ("+post (full)", BASE),
    ],
}
FINAL_PREFIX = "quspect_O3_grp_final_"


def _geomean(values: pd.Series) -> float:
    values = values[(values > 0) & values.notna()]
    if values.empty:
        return float("nan")
    return math.exp(sum(math.log(v) for v in values) / len(values))


def _medians(df: pd.DataFrame, compiler: str) -> pd.DataFrame:
    sub = df[(df["compiler"] == compiler) & df["status"].isin(OK)]
    return sub.groupby(KEY)[list(METRICS)].median()


def summarize(
    result_dir: Path, qiskit_dir: Path, final: bool = False, qiskit_seeds: str | None = None
) -> dict[str, Any]:
    df = pd.read_csv(result_dir / "results.csv")
    meds = {BASE: _medians(df, BASE)}
    if final:
        configs = sorted(c for c in df["compiler"].unique() if c.startswith(FINAL_PREFIX))
        for c in configs:
            meds[c[len(FINAL_PREFIX) :]] = _medians(df, c)
        if f"{PREFIX}post" in set(df["compiler"]):
            meds["post"] = _medians(df, f"{PREFIX}post")
    else:
        configs = sorted(
            c
            for c in df["compiler"].unique()
            if c.startswith(PREFIX) and not c.startswith(FINAL_PREFIX)
        )
        for c in configs:
            meds[c[len(PREFIX) :]] = _medians(df, c)
    qdf = pd.read_csv(qiskit_dir / "results.csv")
    if qiskit_seeds:
        # when the ablation ran only these seeds, restrict the Qiskit O3 reference to the same seeds
        qdf = qdf[qdf["seed"].isin([int(x) for x in qiskit_seeds.split(",")])]
    qk = _medians(qdf, "qiskit_O3")
    qk = qk[(qk["n_2q"] > 0) & (qk["depth"] > 0)]
    common = qk.index
    for m in meds.values():
        common = common.intersection(m.index)
    base = meds[BASE].loc[common]
    q = qk.loc[common]
    out: dict[str, Any] = {
        "result_dir": result_dir.name,
        "qiskit_dir": qiskit_dir.name,
        "cases": len(common),
        "status": df.groupby(["compiler", "status"])
        .size()
        .unstack(fill_value=0)
        .to_dict("index"),
        "configs": {},
        "ladders": {},
    }
    for name, med in meds.items():
        a = med.loc[common]
        rec: dict[str, Any] = {}
        for m in METRICS:
            b = base[m]
            rec[m] = {
                "vs_base": _geomean(a[m] / b.where(b > 0)),
                "vs_qiskit": _geomean(a[m] / q[m]),
                "better": int((a[m] < b).sum()),
                "same": int((a[m] == b).sum()),
                "worse": int((a[m] > b).sum()),
            }
        out["configs"][name] = rec
    for lname, steps in (LADDERS_FINAL if final else LADDERS).items():
        if not all(cfg in out["configs"] for _, cfg in steps):
            continue
        rows = []
        for metric in METRICS:
            vals = [out["configs"][cfg][metric]["vs_qiskit"] for _, cfg in steps]
            gap = math.log(vals[0]) - math.log(vals[-1])
            for i, (label, cfg) in enumerate(steps):
                step = vals[i] / vals[i - 1] if i else float("nan")
                share = (
                    (math.log(vals[i - 1]) - math.log(vals[i])) / gap
                    if i and gap
                    else float("nan")
                )
                rows.append(
                    {
                        "metric": metric,
                        "step": label,
                        "config": cfg,
                        "vs_qiskit": vals[i],
                        "step_ratio": step,
                        "share": share,
                    }
                )
        out["ladders"][lname] = rows
    return out


def markdown(s: dict[str, Any]) -> str:
    lines = [
        f"### {s['result_dir']} (common cases: {s['cases']}; Qiskit O3 from {s['qiskit_dir']})",
        "",
        "| configuration | 2q vs full (better/same/worse) | depth vs full (better/same/worse) | 2q / Qiskit | depth / Qiskit |",
        "|---|---|---|---|---|",
    ]
    for name, r in s["configs"].items():

        def cell(m: str, rec: dict[str, Any] = r) -> str:
            x = rec[m]
            return f"{x['vs_base']:.3f} ({x['better']}/{x['same']}/{x['worse']})"

        lines.append(
            f"| {name} | {cell('n_2q')} | {cell('depth')} | "
            f"{r['n_2q']['vs_qiskit']:.3f} | {r['depth']['vs_qiskit']:.3f} |"
        )
    for lname, rows in s["ladders"].items():
        lines += [
            "",
            f"Ladder {lname}",
            "",
            "| step | 2q / Qiskit | step ratio | share | depth / Qiskit | step ratio | share |",
            "|---|---|---|---|---|---|---|",
        ]
        two = [r for r in rows if r["metric"] == "n_2q"]
        dep = [r for r in rows if r["metric"] == "depth"]
        for a, b in zip(two, dep, strict=True):
            lines.append(
                f"| {a['step']} | {a['vs_qiskit']:.3f} | {a['step_ratio']:.3f} | "
                f"{a['share']:.0%} | {b['vs_qiskit']:.3f} | {b['step_ratio']:.3f} | "
                f"{b['share']:.0%} |"
            )
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("result_dir", type=Path)
    p.add_argument("--qiskit", type=Path, required=True)
    p.add_argument("--json", type=Path)
    p.add_argument("--final", action="store_true", help="configurations and ladders of the final compiler")
    p.add_argument("--qiskit-seeds", help="use only these seeds of the Qiskit O3 reference (comma-separated)")
    a = p.parse_args()
    s = summarize(a.result_dir, a.qiskit, final=a.final, qiskit_seeds=a.qiskit_seeds)
    print(markdown(s))
    bad = {
        c: {k: v for k, v in st.items() if k not in OK and v}
        for c, st in s["status"].items()
    }
    bad = {c: v for c, v in bad.items() if v}
    if bad:
        print("\nnon-ok status:", json.dumps(bad))
    if a.json:
        a.json.write_text(json.dumps(s, indent=1) + "\n")


if __name__ == "__main__":
    main()
