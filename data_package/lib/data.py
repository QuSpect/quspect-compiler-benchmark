"""Rebuild the CSV / JSON files of ``data_package/data_final/`` and ``data_package/data_previous/`` from the raw results."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from . import common as C

METRICS = {"2q": "n_2q", "depth": "depth", "depth2q": "depth_2q", "1q": "n_1q"}

# ---------------------------------------------------------------- suites and versions
#
# suite -> (label, basis, [result tags ...]).  When a compiler appears in several of the listed runs, the run
# listed first wins (see load_suite).
#
# previous: previous version of quspect (commit 8ec73d8); all compilers come from the ``previous-*`` runs.
# final:    evaluated version (commit be4ecda).  The quspect rows (O0 / O1 / O3) come from the ``final-*`` runs,
#           which contain quspect only and are therefore listed first; every other compiler is reused case by case
#           from the ``previous-*`` runs.
SUITE_INFO = {
    "arxiv": ("arXiv evaluation set (55 circuits, 5 topologies x 3 seeds)", "cz"),
    "qasm_cz": ("Standard-42, CZ basis", "cz"),
    "qasm_cx": ("Standard-42, CX basis", "cx"),
    "qasm_ibm": ("Standard-42, IBM basis {cx,rz,sx,x}", "ibm"),
    "full": ("Synthetic suite (6-50 qubits), CZ basis", "cz"),
    "large_std": ("Large-20 (40-100 qubits), CZ basis", "cz"),
}
SUITE_LABEL = {
    "arxiv": "arXiv evaluation",
    "qasm_cz": "Standard-42 CZ",
    "qasm_cx": "Standard-42 CX",
    "qasm_ibm": "Standard-42 IBM",
    "full": "Synthetic",
    "large_std": "Large-20",
}
PREVIOUS_RUNS = {
    "arxiv": ["previous-arxiv-cz", "previous-arxiv-qmapexact"],
    "qasm_cz": ["previous-std-cz", "previous-qasm-cz-ext"],
    "qasm_cx": ["previous-std-cx"],
    "qasm_ibm": ["previous-std-ibm", "previous-qasm-ibm-ext"],
    "full": ["previous-full", "previous-full-ext"],
    "large_std": ["previous-large", "previous-large-ext"],
}
FINAL_RUNS = {
    "arxiv": "final-arxiv-cz",
    "qasm_cz": "final-std-cz",
    "qasm_cx": "final-std-cx",
    "qasm_ibm": "final-std-ibm",
    "full": "final-full",
    "large_std": "final-large",
}
# external compilers expected on each suite beyond the Qiskit / tket runs (listed as missing if absent)
EXPECTED_EXT = {
    "qasm_cz": ["cirq", "qmap", "bqskit_O2"],
    "qasm_ibm": ["cirq", "qmap"],
    "full": ["cirq", "qmap", "bqskit_O2"],
    "large_std": ["cirq", "qmap", "bqskit_O2"],
}

# Hardware run behind each version of the package (directory under hardware/results/).
HW = {
    "previous": {
        "run": "v0.6.0",
        "date_utc": "2026-11-02 02:40-02:44",
        "quspect_version": "v0.6.0 (commit 3b849e1; CZ counts and layouts of the 6 scenarios are identical to "
                           "those of the previous version)",
        "recompile_tag": None,
    },
    "final": {
        "run": "20261108_final-main",
        "date_utc": "2026-11-08 10:11-10:13",
        "quspect_version": "final version be4ecda (circuits byte-identical to the compile-only recompilation); "
                           "the Qiskit O3 / tket O2 circuits are those of the v0.6.0 run",
        "recompile_tag": "final-hw-recompile",
    },
}

VERSION = "final"
SUITES: dict[str, tuple[str, str, list[str]]] = {}


def set_version(version: str) -> None:
    """Select the package version: fills SUITES and redirects the output directory (common.DATA)."""
    global VERSION
    if version not in HW:
        raise ValueError(version)
    VERSION = version
    SUITES.clear()
    for suite, (label, basis) in SUITE_INFO.items():
        tags = list(PREVIOUS_RUNS[suite])
        if version == "final":
            tags.insert(0, FINAL_RUNS[suite])
        SUITES[suite] = (label, basis, tags)
    C.DATA = C.PACKAGE / f"data_{version}"


def load_suite(suite: str) -> tuple[pd.DataFrame, list[dict]]:
    """Merge all result directories of a suite; a compiler present in several runs is taken from the first."""
    frames, sources, have = [], [], set()
    for tag in SUITES[suite][2]:
        d = C.find_run(tag)
        if d is None:
            sources.append({"tag": tag, "dir": None, "complete": False})
            continue
        df = C.load_run(d)
        if df.empty:
            continue
        df = df[~df["compiler"].isin(have)]
        comps = sorted(df["compiler"].unique())
        have |= set(comps)
        frames.append(df)
        m = C.load_meta(d)
        sources.append(
            {
                "tag": tag,
                "dir": d.name,
                "complete": True,
                "compilers": comps,
                "machine": C.machine_of(d),
                "timestamp": m.get("timestamp"),
                "benchmark_commit": m.get("benchmark_commit"),
                "quspect_commit": (m.get("quspect_source") or {}).get("commit_short"),
                "argv": m.get("argv"),
            }
        )
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if not df.empty:
        df = df[df["status"] != "not_run"]
    return df, sources


def suite_comparison(suite: str) -> tuple[pd.DataFrame, list[dict], pd.DataFrame]:
    df, sources = load_suite(suite)
    if df.empty:
        return pd.DataFrame(), sources, pd.DataFrame()
    comps = C.ordered(df["compiler"].unique())
    src_of = {c: s for s in sources if s.get("dir") for c in s.get("compilers", [])}
    tabs = {k: C.case_table(df, m) for k, m in METRICS.items()}
    n_cases_total = df.groupby(C.CASE).ngroups
    core = [c for c in comps if c not in ("qmap_exact", "quspect_O0")]
    common = C.common_cases(df, core)
    t2 = tabs["2q"]
    opps = [c for c in t2.columns if not c.startswith("quspect")]
    best_opp = t2[opps].min(axis=1, skipna=True) if opps else None
    rows = []
    for comp in comps:
        sub = df[df["compiler"] == comp]
        cls = sub["status"].map(C.status_class).value_counts()
        row = {
            "suite": suite,
            "suite_label": SUITE_LABEL[suite],
            "basis": SUITES[suite][1],
            "compiler": comp,
            "n_runs": int(len(sub)),
            "n_ok": int(cls.get("ok", 0)),
            "n_error": int(cls.get("error", 0)),
            "n_timeout": int(cls.get("timeout", 0)),
            "n_invalid": int(cls.get("invalid", 0)),
            "n_cases_total": int(n_cases_total),
            "n_cases_ok": int(t2[comp].notna().sum()) if comp in t2 else 0,
        }
        for k in METRICS:
            g, n = C.ratio_geomean(tabs[k], comp)
            row[f"geo_{k}"] = g
            if k == "2q":
                row["n_cases_pairwise"] = n
        for k in ("2q", "depth"):
            row[f"geo_{k}_common"] = C.ratio_geomean(tabs[k], comp, cases=common)[0] if comp in core else np.nan
        row["n_cases_common"] = len(common) if comp in core else np.nan
        # quspect_O3 against this compiler (the quspect_O3 row itself: against the per-case best opponent)
        if comp == C.QUSPECT and best_opp is not None:
            pair = pd.DataFrame({"a": t2[C.QUSPECT], "b": best_opp}).dropna()
            row["quspect_vs_2q_wtl"] = f"{(pair.a < pair.b).sum()}/{(pair.a == pair.b).sum()}/{(pair.a > pair.b).sum()}"
            row["quspect_over_this_2q"] = C.geomean((pair.a / pair.b)[pair.b > 0])
            row["vs_note"] = "against the per-case best opponent (minimum over the external compilers' seed medians)"
        elif C.QUSPECT in t2.columns:
            row["quspect_vs_2q_wtl"] = "/".join(map(str, C.wtl(t2, C.QUSPECT, comp)))
            row["quspect_vs_depth_wtl"] = "/".join(map(str, C.wtl(tabs["depth"], C.QUSPECT, comp)))
            row["quspect_over_this_2q"] = C.ratio_geomean(t2, C.QUSPECT, comp)[0]
            row["quspect_over_this_depth"] = C.ratio_geomean(tabs["depth"], C.QUSPECT, comp)[0]
        ok = sub[sub["status"].isin(C.OK_STATUSES)]
        row["compile_s_median"] = float(ok["compile_seconds"].median()) if len(ok) else np.nan
        row["compile_s_p90"] = float(ok["compile_seconds"].quantile(0.9)) if len(ok) else np.nan
        s = src_of.get(comp, {})
        row["source_run"] = s.get("dir")
        row["source_complete"] = s.get("complete")
        row["machine"] = s.get("machine")
        rows.append(row)
    out = pd.DataFrame(rows)
    # per-case table (for the scatter plots): 2q count / depth / 2q depth of every compiler on every case
    per_case = []
    for k in ("2q", "depth", "depth2q"):
        t = tabs[k].copy()
        t.columns = [f"{c}__{k}" for c in t.columns]
        per_case.append(t)
    pc = pd.concat(per_case, axis=1).reset_index()
    pc.insert(0, "suite", suite)
    return out, sources, pc


def build_comparison() -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    tables, srcs, cases = [], {}, []
    for suite in SUITES:
        t, s, pc = suite_comparison(suite)
        have = set(t["compiler"]) if not t.empty else set()
        srcs[suite] = {
            "label": SUITES[suite][0],
            "basis": SUITES[suite][1],
            "runs": s,
            "missing_compilers": [c for c in EXPECTED_EXT.get(suite, []) if c not in have],
        }
        if not t.empty:
            tables.append(t)
            cases.append(pc)
    df = pd.concat(tables, ignore_index=True)
    for c in df.columns:
        if df[c].dtype == float:
            df[c] = df[c].round(4)
    return df, srcs, pd.concat(cases, ignore_index=True)


# ---------------------------------------------------------------- arXiv evaluation set

CATEGORY_LABEL = {
    "simulation": "physics simulation",
    "algorithm": "quantum algorithm",
    "arithmetic": "arithmetic / reversible",
    "ansatz": "variational ansatz",
    "other": "other",
    "decomposition": "gate decomposition",
    "state_prep": "state preparation",
}

# Screening funnel of the collection pipeline, as documented in compilation/qasm_arxiv/README.md
# (counts of a one-off manual process, not recomputed here).
ARXIV_FUNNEL = [
    {"stage": "quant-ph papers (including cross-lists)", "count": "8158"},
    {"stage": "keyword screen (circuit / qubit / gate / algorithm ...)", "count": "4983"},
    {"stage": "LaTeX source downloaded", "count": "3411"},
    {"stage": "source contains quantikz / qcircuit / OpenQASM", "count": "448 papers, 1514 figures"},
    {"stage": "no abstract gates, exactly convertible", "count": "441 figures"},
    {"stage": "candidates above the size floor", "count": "141 figures"},
    {"stage": "reviewed", "count": "141 circuits"},
    {"stage": "accepted", "count": "55 circuits (41 papers)"},
]


def _qasm_stats(path: Path) -> dict:
    from qiskit import QuantumCircuit

    qc = QuantumCircuit.from_qasm_file(str(path))
    ops = Counter(i.operation.name for i in qc.data if i.operation.name not in ("barrier", "measure"))
    n2 = sum(1 for i in qc.data if i.operation.num_qubits == 2)
    n3 = sum(1 for i in qc.data if i.operation.num_qubits >= 3)
    n1 = sum(1 for i in qc.data if i.operation.num_qubits == 1)
    return {"n_qubits": qc.num_qubits, "ops": ops, "n_1q": n1, "n_2q": n2, "n_3q": n3, "depth": qc.depth()}


def _dist(v) -> dict:
    v = np.asarray(list(v), dtype=float)
    return {
        "min": float(v.min()),
        "p25": float(np.percentile(v, 25)),
        "median": float(np.median(v)),
        "mean": round(float(v.mean()), 3),
        "p75": float(np.percentile(v, 75)),
        "max": float(v.max()),
    }


def _input_cz(tag: str) -> pd.DataFrame | None:
    d = C.find_run(tag)
    if d is None:
        return None
    df = C.load_run(d)
    return df.drop_duplicates("circuit").set_index("circuit")[
        ["n_logical", "input_n_2q", "input_n_1q", "input_depth", "input_depth_2q"]
    ]


def build_arxiv_stats() -> dict:
    qdir = C.REPO / "compilation" / "qasm_arxiv"
    if not (qdir / "manifest.csv").exists():
        # the evaluation set is fetched separately (compilation/qasm_arxiv/README.md); keep the stored statistics
        stored = C.DATA / "arxiv_dataset_stats.json"
        print(f"compilation/qasm_arxiv is not fetched: keeping the stored {stored.relative_to(C.REPO)}")
        return json.loads(stored.read_text())
    man = pd.read_csv(qdir / "manifest.csv")
    gate_tot: Counter = Counter()
    per = []
    for f in man["file"]:
        s = _qasm_stats(qdir / f)
        gate_tot.update(s["ops"])
        per.append({"file": f, **{k: v for k, v in s.items() if k != "ops"}})
    per = pd.DataFrame(per)
    # input statistics are properties of the circuits, identical in every run of a suite
    inp = _input_cz("previous-arxiv-cz")
    std = _input_cz("previous-std-cz")
    large = _input_cz("previous-large")
    man["month"] = man["submitted"].str[:7]
    cats = man["category"].value_counts()
    tot_gates = sum(gate_tot.values())

    def suite_summary(t: pd.DataFrame | None) -> dict | None:
        if t is None:
            return None
        return {
            "n_circuits": int(len(t)),
            "n_qubits": _dist(t["n_logical"]),
            "input_n_2q_cz": _dist(t["input_n_2q"]),
            "input_depth": _dist(t["input_depth"]),
        }

    stats = {
        "description": "arXiv evaluation set: key circuits transcribed from recent arXiv quant-ph papers",
        "n_papers": int(man["arxiv_id"].str.replace(r"v\d+$", "", regex=True).nunique()),
        "n_circuits": int(len(man)),
        "submitted_range": [man["submitted"].min(), man["submitted"].max()],
        "search_window": ["2026-06-28", "2026-10-28"],
        "per_month": man["month"].value_counts().sort_index().to_dict(),
        "primary_category": man["primary_category"].value_counts().to_dict(),
        "topic_category": {
            k: {"label": CATEGORY_LABEL.get(k, k), "n_circuits": int(v)} for k, v in cats.items()
        },
        "n_qubits": {
            "distribution": {int(k): int(v) for k, v in man["n_qubits"].value_counts().sort_index().items()},
            "summary": _dist(man["n_qubits"]),
        },
        "gate_counts_source_qasm": {
            "note": "counted on the QASM files as stored (ccx counted as a three-qubit gate, not decomposed)",
            "n_2q": _dist(per["n_2q"]),
            "n_ccx_or_3q": _dist(per["n_3q"]),
            "n_1q": _dist(per["n_1q"]),
            "depth": _dist(per["depth"]),
            "n_with_ccx": int((per["n_3q"] > 0).sum()),
        },
        "gate_type_composition": {
            "total_gates": int(tot_gates),
            "by_gate": {k: {"count": int(v), "share": round(v / tot_gates, 4)} for k, v in gate_tot.most_common()},
        },
        "after_benchmark_normalization_cz": suite_summary(inp),
        "comparison": {
            "arxiv": suite_summary(inp),
            "standard_qasm_42": suite_summary(std),
            "large_std_20": suite_summary(large),
            "note": "input_n_2q_cz = two-qubit gate count after the benchmark loads the circuit and translates it "
                    "to the CZ basis without optimization (same convention as the compiled results)",
        },
        "funnel": ARXIV_FUNNEL,
        "per_circuit": man[
            ["file", "arxiv_id", "submitted", "primary_category", "category", "n_qubits", "n_2q", "n_ccx", "depth", "title"]
        ]
        .merge(
            inp[["input_n_2q", "input_depth"]].rename_axis("stem").reset_index()
            if inp is not None
            else pd.DataFrame(columns=["stem"]),
            left_on=man["file"].str.replace(".qasm", "", regex=False),
            right_on="stem",
            how="left",
        )
        .drop(columns=["key_0", "stem"], errors="ignore")
        .to_dict(orient="records"),
    }
    return stats


# ---------------------------------------------------------------- hardware

DEVICE_LABEL = {
    "QZ01-repetition_code": "chain (16 couplers, Hamiltonian path)",
    "QZ01-surface_code": "grid (24 couplers, surface-code layout)",
}
WORKLOAD_LABEL = {"bv_ones_10": "BV-10", "iqft_6": "IQFT-6", "adder_8": "Adder-8"}
RECOMPILE_MAIN_SET = "main_v0.6.0"  # the 6 main-experiment scenarios; every other set is the extended study


def build_hardware() -> dict:
    cfg = HW[VERSION]
    run = cfg["run"]
    res = C.REPO / "hardware" / "results" / run
    s = json.loads((res / "summary.json").read_text())
    cells = []
    for c in s["cells"]:
        cells.append(
            {
                "device": c["device"],
                "topology_label": DEVICE_LABEL.get(c["device"], c["device"]),
                "workload": c["workload"],
                "workload_label": WORKLOAD_LABEL.get(c["workload"], c["workload"]),
                "compiler": c["compiler"],
                "p": round(c["p"], 4),
                "wilson_lo": round(c["wilson_lo"], 4),
                "wilson_hi": round(c["wilson_hi"], 4),
                "rep_p": [round(x, 4) for x in c["rep_p"]],
                "p_readout_corrected": round(c["p_rc"], 4),
                "esp": round(c["esp"], 4),
                "shots": c["n"],
                "n_cz": c["n_cz"],
                "depth_cz": c["depth_cz"],
                "n_su2": c["n_su2"],
                "depth": c["depth"],
            }
        )
    cdf = pd.DataFrame(cells)
    red = {}
    for base in ("qiskit_O3", "tket_O2"):
        r = []
        for (d, w), g in cdf.groupby(["device", "workload"]):
            q = g[g.compiler == C.QUSPECT].n_cz.iloc[0]
            b = g[g.compiler == base].n_cz.iloc[0]
            r.append(1 - q / b)
        red[base] = {"min": round(min(r), 4), "max": round(max(r), 4), "mean": round(float(np.mean(r)), 4)}
    comps = []
    for c in s["comparisons"]:
        comps.append({k: (round(v, 6) if isinstance(v, float) else v) for k, v in c.items()})
    n_sig = sum(1 for c in s["comparisons"] if c["boot_lo"] > 0)
    n_higher = sum(1 for c in s["comparisons"] if c["delta"] > 0)
    bv = cdf[(cdf.device == "QZ01-repetition_code") & (cdf.workload == "bv_ones_10")].set_index("compiler").p
    bv_line = (
        f"chain BV-10: quspect {bv[C.QUSPECT]:.3f} vs Qiskit O3 {bv['qiskit_O3']:.3f} ({bv[C.QUSPECT] / bv['qiskit_O3']:.1f}x)"
        f" vs tket O2 {bv['tket_O2']:.3f} ({bv[C.QUSPECT] / bv['tket_O2']:.1f}x)"
    )
    logp = np.log(cdf.p)
    rho_depth = round(float(logp.rank().corr(cdf.depth.rank())), 2)
    rho_cz = round(float(logp.rank().corr(cdf.n_cz.rank())), 2)
    out = {
        "run": run,
        "quspect_version": cfg["quspect_version"],
        "date_utc": cfg["date_utc"],
        "platform": "17-qubit superconducting chip QZ01 on its provider's cloud service (two coupling subgraphs of the same chip)",
        "devices": dict(DEVICE_LABEL),
        "calibration_note": "mean CZ fidelity ~ 0.994, T1 ~ 37 us, T2 ~ 9 us, T2* ~ 3 us "
                            "(device averages; the calibration data are not published, see hardware/derived_calibration.json)",
        "compilers": ["quspect_O3", "qiskit_O3", "tket_O2"],
        "workloads": dict(WORKLOAD_LABEL),
        "design": "per scenario the 3 compiled versions are submitted back to back; 3 rounds per chip with rotated "
                  "order; 4000 shots per job; seed 0 fixed in advance",
        "n_jobs": s["n_jobs"],
        "headline": {
            "cz_fewest_in_all_scenarios": True,
            "cz_reduction_vs": red,
            "pairwise_quspect_higher": f"{n_higher}/{len(s['comparisons'])}",
            "pairwise_significant_bootstrap": f"{n_sig}/{len(s['comparisons'])}",
            "bv_line": bv_line,
            "spearman_logp_vs_depth": rho_depth,
            "spearman_logp_vs_cz": rho_cz,
        },
        "cells": cells,
        "comparisons": comps,
        "source": f"hardware/results/{run}/summary.json",
    }
    if cfg["recompile_tag"]:
        out["recompile"] = hw_recompile_summary(cfg["recompile_tag"], run)
    return out


def hw_recompile_summary(tag: str, run: str) -> dict | None:
    """Hardware circuits recompiled with the final version of quspect (compile only; analysis/final_eval/hw_recompile.py)."""
    hits = sorted(d / "hw_recompile.json" for d in C.RESULTS.glob(f"*_{tag}") if (d / "hw_recompile.json").exists())
    if not hits:
        return None
    doc = json.loads(hits[-1].read_text())
    rows = doc["rows"]

    def summ(sub: list[dict]) -> dict:
        d = [r["new"]["n_cz"] - r["old"]["n_cz"] for r in sub]
        return {"n": len(sub), "cz_fewer": sum(x < 0 for x in d), "cz_same": sum(x == 0 for x in d),
                "cz_more": sum(x > 0 for x in d), "identical_circuit": sum(r["same_circuit"] for r in sub)}

    main_rows = [r for r in rows if r["set"] == RECOMPILE_MAIN_SET]
    ext_rows = [r for r in rows if r["set"] != RECOMPILE_MAIN_SET]
    main = [
        {k: r[k] for k in ("device", "workload", "seed", "old", "new", "same_circuit", "qiskit_O3", "tket_O2")}
        for r in main_rows
    ]
    return {
        "source": hits[-1].relative_to(C.REPO).as_posix(),
        "quspect_commit": doc["meta"]["quspect"]["commit"][:7],
        "note": f"compile only; the main experiment was then rerun on hardware with these circuits (hardware/results/{run}/)",
        "main": main,
        "main_summary": summ(main_rows),
        "extended_summary": summ(ext_rows),
    }


# ---------------------------------------------------------------- entry point


def build_all() -> dict:
    C.DATA.mkdir(parents=True, exist_ok=True)
    comparison, srcs, cases = build_comparison()
    comparison.to_csv(C.DATA / "comparison.csv", index=False)
    cases.to_csv(C.DATA / "per_case.csv", index=False)
    (C.DATA / "sources.json").write_text(json.dumps(srcs, ensure_ascii=False, indent=2) + "\n")
    stats = build_arxiv_stats()
    (C.DATA / "arxiv_dataset_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2, default=str) + "\n")
    hw = build_hardware()
    (C.DATA / "hardware.json").write_text(json.dumps(hw, ensure_ascii=False, indent=2) + "\n")
    print(f"{C.DATA.relative_to(C.REPO)}: comparison {len(comparison)} rows, per_case {len(cases)} rows")
    return {"comparison": comparison, "sources": srcs, "cases": cases, "arxiv": stats, "hardware": hw}
