"""Shared helpers for the development-set analyses (suite ``devset``: 157 circuits, five topologies, CZ)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "compilation" / "results"
OUT = Path(__file__).resolve().parent
OK = {"ok", "ok_unverified"}
CASE = ["circuit", "topology"]


def result_dir(tag: str) -> Path:
    """The result directory ``compilation/results/<timestamp>_<tag>``."""
    hits = sorted(RES.glob(f"*_{tag}"))
    if not hits:
        raise SystemExit(f"missing result directory compilation/results/*_{tag}")
    return hits[-1]


def load(tag: str) -> pd.DataFrame:
    return pd.read_csv(result_dir(tag) / "results.csv")


def case_medians(df: pd.DataFrame, compiler: str, metric: str = "n_2q") -> pd.Series:
    """Per (circuit, topology): median of ``metric`` over the successful seeds of ``compiler``."""
    ok = df[(df["compiler"] == compiler) & df["status"].isin(OK)]
    return ok.groupby(CASE)[metric].median()


def gmean(x: pd.Series) -> float:
    x = x[(x > 0) & np.isfinite(x)]
    return float(np.exp(np.log(x).mean())) if len(x) else math.nan
