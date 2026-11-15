"""Shared helpers of the data package: locate result directories, load results, aggregate.

Conventions (identical to ``compilation/report.py``):

- A *case* is a (circuit, topology instance) pair.  The seeds of one (case, compiler) are reduced to their
  **median**, using successful seeds only.
- Ratio = compiler / Qiskit O3, **geometric mean** over cases; cases whose ratio is <= 0 (one side has zero
  gates) are dropped.
- Win / tie / loss compares the seed medians case by case; exact equality is a tie.
"""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]  # data_package/
REPO = PACKAGE.parent
DATA = PACKAGE / "data_final"  # output directory; data.set_version() redirects it

RESULTS = REPO / "compilation" / "results"

OK_STATUSES = {"ok", "ok_unverified"}
REFERENCE = "qiskit_O3"
QUSPECT = "quspect_O3"

COMPILER_ORDER = [
    "quspect_O3",
    "quspect_O1",
    "quspect_O0",
    "qiskit_O3",
    "qiskit_O1",
    "tket_O2",
    "cirq",
    "qmap",
    "qmap_exact",
    "bqskit_O2",
]

_TAG_RE = re.compile(r"^(\d{8}-\d{6})_(.+)$")


def status_class(s: str) -> str:
    if s in OK_STATUSES:
        return "ok"
    if s in ("error", "timeout", "not_run"):
        return s
    return "invalid"  # invalid_coupling / invalid_basis / wrong_result ...


@lru_cache(maxsize=1)
def all_runs() -> dict[str, list[Path]]:
    """tag -> result directories, sorted by time stamp."""
    out: dict[str, list[Path]] = {}
    if not RESULTS.is_dir():
        return out
    for d in sorted(RESULTS.iterdir()):
        m = _TAG_RE.match(d.name)
        if d.is_dir() and m and (d / "results.csv").exists():
            out.setdefault(m.group(2), []).append(d)
    return out


def find_run(tag: str) -> Path | None:
    """Latest result directory of a tag."""
    dirs = all_runs().get(tag, [])
    return dirs[-1] if dirs else None


@lru_cache(maxsize=None)
def _load(d: Path) -> pd.DataFrame:
    df = pd.read_csv(d / "results.csv")
    df["run"] = d.name
    return df


def load_run(d: Path) -> pd.DataFrame:
    return _load(d).copy()


def load_meta(d: Path) -> dict:
    p = d / "meta.json"
    return json.loads(p.read_text()) if p.exists() else {}


def machine_of(d: Path) -> str:
    m = load_meta(d)
    if not m:
        return "unknown"
    return f"{m.get('cpu', '?')} ×{m.get('cpu_count', '?')} / {m.get('platform', '?')}"


def geomean(values) -> float:
    v = np.asarray(list(values), dtype=float)
    v = v[np.isfinite(v) & (v > 0)]
    if v.size == 0:
        return float("nan")
    return float(math.exp(np.log(v).mean()))


CASE = ["circuit", "topology_kind", "topology"]


def case_table(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Seed medians as a (circuit, topology) x compiler table (successful seeds only; NaN if none)."""
    ok = df[df["status"].isin(OK_STATUSES)]
    return ok.pivot_table(index=CASE, columns="compiler", values=metric, aggfunc="median")


def common_cases(df: pd.DataFrame, compilers: list[str]) -> pd.Index:
    t = case_table(df, "n_2q")
    cols = [c for c in compilers if c in t.columns]
    return t.dropna(subset=cols).index


def ratio_geomean(t: pd.DataFrame, comp: str, ref: str = REFERENCE, cases=None) -> tuple[float, int]:
    if comp not in t.columns or ref not in t.columns:
        return float("nan"), 0
    if comp == ref:
        n = t[ref].dropna()
        if cases is not None:
            n = n.loc[n.index.intersection(cases)]
        return 1.0, int((n > 0).sum())
    sub = t[[comp, ref]].dropna()
    if cases is not None:
        sub = sub.loc[sub.index.intersection(cases)]
    sub = sub[sub[ref] > 0]
    r = sub[comp] / sub[ref]
    return geomean(r), int(len(sub))


def wtl(t: pd.DataFrame, a: str, b: str, cases=None) -> tuple[int, int, int]:
    """a against b: wins (a has fewer) / ties / losses."""
    if a not in t.columns or b not in t.columns:
        return (0, 0, 0)
    if a == b:
        return (0, 0, 0)
    sub = t[[a, b]].dropna()
    if cases is not None:
        sub = sub.loc[sub.index.intersection(cases)]
    return (
        int((sub[a] < sub[b]).sum()),
        int((sub[a] == sub[b]).sum()),
        int((sub[a] > sub[b]).sum()),
    )


def ordered(names, order=COMPILER_ORDER):
    names = list(names)
    return [n for n in order if n in names] + sorted(n for n in names if n not in order)
