"""Leave-one-out ablation summary: change relative to the full quspect O3 when one component is removed.

Input is a result directory of ``compilation.run`` that contains the ``quspect_O3`` baseline and the
``quspect_O3_no_<component>`` configurations, all run in the same job on the same machine. For each configuration:

- each (circuit, topology) case is first reduced to the median over seeds; only cases in which both the
  baseline and the configuration succeeded are kept;
- the two-qubit / depth ratio is the geometric mean of configuration / baseline (cases with a zero baseline
  are left out of the ratio, as in ``compilation.report``); a value above 1 means the result is worse
  without the component;
- better / same / worse compare the per-case medians (better = smaller without the component);
- optional ``--qiskit <dir>``: take ``qiskit_O3`` from an existing result directory and also report the
  geometric-mean ratio of the baseline and of each configuration to Qiskit O3.

Usage (from the repository root)::

    python -m analysis.ablation.summarize <result dir> [--qiskit <dir>] [--json out.json]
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
PREFIX = "quspect_O3_no_"
METRICS = ("n_2q", "depth", "depth_2q", "n_1q")
KEY = ["circuit", "topology"]


def _geomean(values: pd.Series) -> float:
    values = values[(values > 0) & values.notna()]
    if values.empty:
        return float("nan")
    return math.exp(sum(math.log(v) for v in values) / len(values))


def _join(a: pd.DataFrame, b: pd.DataFrame, suffixes: tuple[str, str]) -> pd.DataFrame:
    return a.merge(b, left_index=True, right_index=True, how="inner", suffixes=suffixes)


def _medians(df: pd.DataFrame, compiler: str) -> pd.DataFrame:
    sub = df[(df["compiler"] == compiler) & df["status"].isin(OK)]
    return sub.groupby(KEY)[list(METRICS)].median()


def summarize(result_dir: Path, qiskit_dir: Path | None = None) -> dict[str, Any]:
    df = pd.read_csv(result_dir / "results.csv")
    base = _medians(df, BASE)
    qk = None
    if qiskit_dir is not None:
        qdf = pd.read_csv(qiskit_dir / "results.csv")
        qk = _medians(qdf, "qiskit_O3")
    configs = sorted(c for c in df["compiler"].unique() if c.startswith(PREFIX))
    status = (
        df.groupby(["compiler", "status"]).size().unstack(fill_value=0).to_dict("index")
    )
    out: dict[str, Any] = {
        "result_dir": result_dir.name,
        "baseline_cases": len(base),
        "status": status,
        "configs": {},
    }
    if qk is not None:
        joined = _join(base, qk, ("", "_qk"))
        out["baseline_vs_qiskit"] = {
            m: _geomean(joined[m] / joined[f"{m}_qk"].where(joined[f"{m}_qk"] > 0))
            for m in ("n_2q", "depth")
        }
    for cfg in configs:
        abl = _medians(df, cfg)
        j = _join(base, abl, ("_b", "_a"))
        rec: dict[str, Any] = {"cases": len(j)}
        for m in METRICS:
            b, a = j[f"{m}_b"], j[f"{m}_a"]
            rec[m] = {
                "ratio": _geomean(a / b.where(b > 0)),
                "better": int((a < b).sum()),
                "same": int((a == b).sum()),
                "worse": int((a > b).sum()),
            }
        if qk is not None:
            jq = _join(abl, qk, ("", "_qk"))
            rec["vs_qiskit"] = {
                m: _geomean(jq[m] / jq[f"{m}_qk"].where(jq[f"{m}_qk"] > 0))
                for m in ("n_2q", "depth")
            }
        # cases with the largest change (two-qubit count)
        d = (j["n_2q_a"] / j["n_2q_b"].where(j["n_2q_b"] > 0)).dropna()
        rec["top_worse"] = [
            [f"{c}|{t}", float(r)] for (c, t), r in d.sort_values().tail(3).items()
        ]
        rec["top_better"] = [
            [f"{c}|{t}", float(r)] for (c, t), r in d.sort_values().head(3).items()
        ]
        out["configs"][cfg[len(PREFIX) :]] = rec
    return out


def markdown(summary: dict[str, Any]) -> str:
    lines = [
        f"### {summary['result_dir']} (baseline cases: {summary['baseline_cases']})",
        "",
        "| removed | cases | 2q ratio | better/same/worse | depth ratio | better/same/worse | 2q-depth ratio | 1q ratio |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, r in summary["configs"].items():

        def cell(m: str, rec: dict[str, Any] = r) -> str:
            return f"{rec[m]['ratio']:.4f}"

        def wtl(m: str, rec: dict[str, Any] = r) -> str:
            return f"{rec[m]['better']}/{rec[m]['same']}/{rec[m]['worse']}"

        lines.append(
            f"| {name} | {r['cases']} | {cell('n_2q')} | {wtl('n_2q')} | "
            f"{cell('depth')} | {wtl('depth')} | {cell('depth_2q')} | {cell('n_1q')} |"
        )
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("result_dir", type=Path)
    p.add_argument("--qiskit", type=Path)
    p.add_argument("--json", type=Path)
    a = p.parse_args()
    s = summarize(a.result_dir, a.qiskit)
    print(markdown(s))
    bad = {
        c: {k: v for k, v in st.items() if k not in OK and v}
        for c, st in s["status"].items()
    }
    bad = {c: v for c, v in bad.items() if v}
    if bad:
        print("\nnon-ok status:", json.dumps(bad))
    if "baseline_vs_qiskit" in s:
        print("\nbaseline / Qiskit O3:", json.dumps(s["baseline_vs_qiskit"]))
    if a.json:
        a.json.write_text(json.dumps(s, indent=1) + "\n")


if __name__ == "__main__":
    main()
