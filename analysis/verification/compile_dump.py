"""Re-compile the quspect_O3 cases with more than 20 physical qubits and save the compiled circuits and layouts
for the equivalence checks (QCEC etc.).

The benchmark result directories store metrics only (results.csv), not the output circuits, so the cases are
compiled again. With the same quspect commit and seed the outputs are deterministic; this is confirmed by comparing
the two-qubit count, depth, two-qubit depth and single-qubit count row by row with the reference results.csv.

Usage (repository root; quspect checked out at the commit to be verified, 8ec73d8 for the previous version and
be4ecda for the final version)::

    PYTHONPATH=$QUSPECT_PATH python -m analysis.verification.compile_dump \\
        --suite large_std --ref compilation/results/20261029-234009_previous-large --jobs 8
    PYTHONPATH=$QUSPECT_PATH python -m analysis.verification.compile_dump \\
        --suite full --ref compilation/results/20261029-232736_previous-full --jobs 8
    PYTHONPATH=$QUSPECT_PATH python -m analysis.verification.compile_dump \\
        --suite qasm --basis cx --ref compilation/results/20261029-224823_previous-std-cx --jobs 8
    # final version: add  --out-root analysis/verification/final/outputs  and the result directory of the final run

Output: ``analysis/verification/<previous|final>/outputs/<basis>-<suite>/<circuit>__<topology>__s<seed>.json.gz``;
each file holds the logical input QASM, the compiled QASM (physical qubit indices), the initial / final layout, the
global phase and the metrics. Case list: ``.../outputs/<basis>-<suite>/manifest.csv``.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
OUT_ROOT = HERE / "previous" / "outputs"
METRIC_KEYS = ("n_2q", "n_1q", "depth", "depth_2q")


def _job_key(job: Any) -> str:
    return f"{job.circuit.name}__{job.topology.name}__s{job.seed}"


def _compile_one(args: tuple[Any, str]) -> dict[str, Any]:
    job, out_dir = args
    from qiskit import qasm2

    from compilation import metrics
    from compilation.compilers import REGISTRY

    row: dict[str, Any] = {
        "key": _job_key(job),
        "circuit": job.circuit.name,
        "topology": job.topology.name,
        "n_logical": job.circuit.num_qubits,
        "n_physical": job.topology.num_qubits,
        "seed": job.seed,
    }
    t0 = time.perf_counter()
    try:
        res = REGISTRY["quspect_O3"]().compile(job.circuit.qasm, job.topology, job.seed)
    except Exception as exc:  # noqa: BLE001
        row.update(status="compile_error", error=f"{type(exc).__name__}: {exc}"[:300])
        return row
    row["compile_seconds"] = round(time.perf_counter() - t0, 3)
    m = metrics.quality_metrics(res.circuit)
    row.update({k: m[k] for k in METRIC_KEYS})
    row["bad_basis"] = ",".join(metrics.check_basis(res.circuit))
    row["bad_edges"] = metrics.check_coupling(res.circuit, job.topology)
    payload = {
        "key": row["key"],
        "circuit": job.circuit.name,
        "family": job.circuit.family,
        "topology": job.topology.name,
        "edges": [list(e) for e in job.topology.edges],
        "n_logical": job.circuit.num_qubits,
        "n_physical": job.topology.num_qubits,
        "seed": job.seed,
        "logical_qasm": job.circuit.qasm,
        "compiled_qasm": qasm2.dumps(res.circuit),
        "global_phase": float(res.circuit.global_phase),
        "initial_layout": list(map(int, res.initial_layout)),
        "final_layout": list(map(int, res.final_layout)),
        "metrics": {k: m[k] for k in METRIC_KEYS},
    }
    with gzip.open(Path(out_dir) / f"{row['key']}.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(payload, fh)
    row["status"] = "dumped"
    return row


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--suite", required=True)
    p.add_argument("--basis", default="cz", choices=["cz", "cx", "ibm"])
    p.add_argument("--ref", default=None, help="reference result directory (with results.csv; optional, can be compared later)")
    p.add_argument("--out-root", default=str(OUT_ROOT), help="output root (analysis/verification/final/outputs for the final version)")
    p.add_argument("--min-qubits", type=int, default=21, help="only cases with at least this many physical qubits")
    p.add_argument("--jobs", type=int, default=8)
    args = p.parse_args(argv)
    if os.environ.get("QBENCH_BASIS", "cz") != args.basis:
        os.environ["QBENCH_BASIS"] = args.basis
        os.execv(sys.executable, [sys.executable, "-m", "analysis.verification.compile_dump",
                                  *(sys.argv[1:] if argv is None else argv)])

    from common.runinfo import module_source
    from compilation import run

    src = module_source("quspect")
    print(f"quspect: {src.get('path')} {src.get('commit_short')} dirty={src.get('dirty')}")
    ns = argparse.Namespace(
        suite=args.suite, families=None, sizes=None, topologies=None, seeds=None,
        qasm_dir=None, compilers="quspect_O3", timeout=900, equiv_max_qubits=20,
    )
    jobs, _ = run.build_jobs(ns)
    jobs = [j for j in jobs if j.topology.num_qubits >= args.min_qubits]
    out_dir = Path(args.out_root) / f"{args.basis}-{args.suite}"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"{len(jobs)} cases -> {out_dir}", flush=True)

    ref = {}
    if args.ref:
        with open(Path(args.ref) / "results.csv", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["compiler"] == "quspect_O3":
                    ref[f"{r['circuit']}__{r['topology']}__s{r['seed']}"] = r

    rows: list[dict[str, Any]] = []
    ctx = mp.get_context("spawn")
    with ctx.Pool(args.jobs, maxtasksperchild=1) as pool:
        for row in pool.imap_unordered(_compile_one, [(j, str(out_dir)) for j in jobs]):
            ref_row = ref.get(row["key"])
            if ref_row is None:
                row["match_reference"] = "missing"
            elif row.get("status") != "dumped":
                row["match_reference"] = "n/a"
            else:
                diffs = [k for k in METRIC_KEYS if int(float(ref_row[k])) != int(row[k])]
                row["match_reference"] = "yes" if not diffs else "no:" + ";".join(diffs)
                row["reference_n_2q"] = int(float(ref_row["n_2q"]))
                row["reference_status"] = ref_row["status"]
            rows.append(row)
            print(f"[{len(rows)}/{len(jobs)}] {row['key']:<60} n_2q={row.get('n_2q')} "
                  f"match={row['match_reference']} {row.get('compile_seconds')}s", flush=True)

    rows.sort(key=lambda r: r["key"])
    fields = ["key", "circuit", "topology", "n_logical", "n_physical", "seed", "status",
              "compile_seconds", *METRIC_KEYS, "bad_basis", "bad_edges", "reference_n_2q",
              "reference_status", "match_reference", "error"]
    with open(out_dir / "manifest.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(out_dir / "meta.json", "w", encoding="utf-8") as fh:
        json.dump({"quspect_source": src, "suite": args.suite, "basis": args.basis,
                   "ref": str(args.ref), "min_qubits": args.min_qubits,
                   "num_cases": len(rows)}, fh, indent=2, ensure_ascii=False, default=str)
    bad = [r for r in rows if r.get("match_reference") != "yes"]
    print(f"done: {len(rows)} cases, {len(bad)} differ from the reference")
    for r in bad:
        print("  ", r["key"], r.get("match_reference"), r.get("error", ""))


if __name__ == "__main__":
    main()
