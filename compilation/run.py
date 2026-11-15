"""Entry point of the compilation benchmark.

Usage::

    python -m compilation.run --suite smoke
    python -m compilation.run --suite small --jobs 8
    python -m compilation.run --families qft,adder --sizes 8,12 \\
        --topologies line,heavy_hex --compilers quspect_O1,qiskit_O3 --seeds 0,1

Results are written to ``compilation/results/<timestamp>_<tag>/``:
``results.csv`` (one row per compilation) and ``meta.json`` (versions, arguments).
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import time
import traceback

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from common.runinfo import (
    COMPILER_PACKAGES,
    module_source,
    new_result_dir,
    run_metadata,
    write_json,
)
from compilation import circuits, metrics, topologies
from compilation.compilers import DEFAULT_COMPILERS, REGISTRY
from compilation.config import BASIS_GATES, BASIS_NAME, DEFAULT_EQUIV_MAX_QUBITS

RESULTS_ROOT = Path(__file__).parent / "results"

ALL_FAMILIES = list(circuits.GENERATORS)
ALL_TOPOLOGIES = list(topologies.BUILDERS)

# A suite consists of segments; each segment is a set of (family x size x topology x seed) and can
# have its own timeout
SUITES: dict[str, list[dict[str, Any]]] = {
    "smoke": [
        {
            "families": ["ghz", "qft", "random"],
            "sizes": [5],
            "topologies": ["line", "grid", "full"],
            "seeds": [0],
        }
    ],
    "small": [
        {
            "families": ALL_FAMILIES,
            "sizes": [6, 10],
            "topologies": ALL_TOPOLOGIES,
            "seeds": [0, 1, 2],
        }
    ],
    "medium": [
        {
            "families": ALL_FAMILIES,
            "sizes": [16, 20],
            "topologies": ALL_TOPOLOGIES,
            "seeds": [0, 1, 2],
        }
    ],
    "large": [
        {
            "families": ALL_FAMILIES,
            "sizes": [32, 50],
            "topologies": ["line", "grid", "heavy_hex", "full"],
            "seeds": [0],
        }
    ],
    "qasm": [
        {
            "families": [],
            "use_qasm_dir": True,
            "sizes": [],
            "topologies": ALL_TOPOLOGIES,
            "seeds": [0, 1, 2],
        }
    ],
    # Large-20: external standard circuits with 40-100 qubits (compilation/qasm_large/); single
    # seed, no equivalence check
    "large_std": [
        {
            "families": [],
            "use_qasm_dir": True,
            "qasm_dir": str(circuits.QASM_DIR.parent / "qasm_large"),
            "sizes": [],
            "topologies": ["line", "grid", "heavy_hex", "full"],
            "seeds": [0],
            "timeout": 900,
        }
    ],
    # arXiv evaluation set: key circuits of recent arXiv papers (compilation/qasm_arxiv/, 3-16
    # qubits); equivalence-checked
    "arxiv": [
        {
            "families": [],
            "use_qasm_dir": True,
            "qasm_dir": str(circuits.QASM_DIR.parent / "qasm_arxiv"),
            "sizes": [],
            "topologies": ALL_TOPOLOGIES,
            "seeds": [0, 1, 2],
        }
    ],
    # Development set: synthetic families at 6/10/16 qubits + compilation/qasm_devset/ (<= 16 qubits;
    # sources and frozen list in SOURCES.md / manifest.json there); five topologies, 3 seeds,
    # equivalence-checked
    "devset": [
        {
            "families": ALL_FAMILIES,
            "sizes": [6, 10, 16],
            "topologies": ALL_TOPOLOGIES,
            "seeds": [0, 1, 2],
        },
        {
            "families": [],
            "use_qasm_dir": True,
            "qasm_dir": str(circuits.QASM_DIR.parent / "qasm_devset"),
            "sizes": [],
            "topologies": ALL_TOPOLOGIES,
            "seeds": [0, 1, 2],
        },
    ],
    # Synthetic suite: <= 20 qubits with 3 seeds and equivalence check; 32/50 qubits with one seed
    "full": [
        {
            "families": ALL_FAMILIES,
            "sizes": [6, 10, 16, 20],
            "topologies": ALL_TOPOLOGIES,
            "seeds": [0, 1, 2],
        },
        {
            "families": ALL_FAMILIES,
            "sizes": [32, 50],
            "topologies": ["line", "grid", "heavy_hex", "full"],
            "seeds": [0],
            "timeout": 900,
        },
    ],
}


@dataclass(frozen=True)
class Job:
    circuit: circuits.BenchCircuit
    topology: topologies.Topology
    compiler: str
    seed: int
    equiv_max_qubits: int
    timeout: int


class _Timeout(Exception):
    pass


def _on_alarm(signum: int, frame: Any) -> None:
    raise _Timeout


def run_job(job: Job) -> dict[str, Any]:
    """Run one compilation and compute its metrics; any exception becomes a result row instead of
    aborting the benchmark."""
    row: dict[str, Any] = {
        "circuit": job.circuit.name,
        "family": job.circuit.family,
        "n_logical": job.circuit.num_qubits,
        "topology": job.topology.name,
        "topology_kind": job.topology.kind,
        "n_physical": job.topology.num_qubits,
        "compiler": job.compiler,
        "seed": job.seed,
    }
    signal.signal(signal.SIGALRM, _on_alarm)
    signal.alarm(job.timeout)
    try:
        result = REGISTRY[job.compiler]().compile(
            job.circuit.qasm, job.topology, job.seed
        )
    except _Timeout:
        row.update(status="timeout", error=f">{job.timeout}s")
        return row
    except Exception as exc:  # noqa: BLE001
        row.update(status="error", error=_short_error(exc))
        return row
    finally:
        signal.alarm(0)

    row["compile_seconds"] = round(result.seconds, 4)
    row.update(metrics.quality_metrics(result.circuit))
    row["swaps"] = result.extra.get("swaps")
    _dump_output(job, result)

    bad_gates = metrics.check_basis(result.circuit)
    bad_edges = metrics.check_coupling(result.circuit, job.topology)
    if bad_gates:
        row.update(status="invalid_basis", error=",".join(bad_gates))
        return row
    if bad_edges:
        row.update(status="invalid_coupling", error=f"{bad_edges} two-qubit gates are not on a coupling edge")
        return row

    if job.topology.num_qubits <= job.equiv_max_qubits:
        try:
            fid = metrics.check_equivalence(job.circuit.qasm, result, job.topology)
        except Exception as exc:  # noqa: BLE001
            row.update(status="error", error="equivalence check failed: " + _short_error(exc))
            return row
        row["fidelity"] = fid
        row["status"] = "ok" if metrics.is_equivalent(fid) else "wrong_result"
    else:
        row["status"] = "ok_unverified"
    return row


def _dump_output(job: Job, result: Any) -> None:
    """If ``$QBENCH_DUMP_DIR`` is set, write the output circuit (QASM2) and the layouts to
    ``<dir>/<circuit>__<topology>__<compiler>__s<seed>.json`` for per-case diagnosis; no metric is
    affected."""
    d = os.environ.get("QBENCH_DUMP_DIR")
    if not d:
        return
    from qiskit import qasm2

    try:
        text = qasm2.dumps(result.circuit)
    except Exception as exc:  # noqa: BLE001
        text = f"// dump failed: {exc}"
    rec = {
        "circuit": job.circuit.name,
        "topology": job.topology.name,
        "compiler": job.compiler,
        "seed": job.seed,
        "initial_layout": list(result.initial_layout),
        "final_layout": list(result.final_layout),
        "qasm": text,
    }
    Path(d).mkdir(parents=True, exist_ok=True)
    name = f"{job.circuit.name}__{job.topology.name}__{job.compiler}__s{job.seed}.json"
    (Path(d) / name).write_text(json.dumps(rec))


def _short_error(exc: BaseException) -> str:
    tb = traceback.extract_tb(exc.__traceback__)
    where = f" @ {Path(tb[-1].filename).name}:{tb[-1].lineno}" if tb else ""
    return f"{type(exc).__name__}: {str(exc)[:200]}{where}"


def input_reference(circuit: circuits.BenchCircuit) -> dict[str, Any]:
    """Metrics of the input circuit translated to the gate set without routing or optimisation;
    used as the reference."""
    from qiskit import QuantumCircuit, transpile

    qc = QuantumCircuit.from_qasm_str(circuit.qasm)
    tr = transpile(qc, basis_gates=list(BASIS_GATES), optimization_level=0)
    m = metrics.quality_metrics(tr)
    return {f"input_{k}": m[k] for k in ("n_2q", "n_1q", "depth", "depth_2q")}


def _segments(args: argparse.Namespace) -> list[dict[str, Any]]:
    """Command-line arguments override the corresponding fields of the suite; without a suite the
    command line defines the only segment."""
    segments = SUITES[args.suite] if args.suite else [{}]
    overrides: dict[str, Any] = {}
    if args.families:
        overrides["families"] = _list(args.families)
    if args.sizes:
        overrides["sizes"] = [int(x) for x in _list(args.sizes)]
    if args.topologies:
        overrides["topologies"] = _list(args.topologies)
    if args.seeds:
        overrides["seeds"] = [int(x) for x in _list(args.seeds)]
    if args.qasm_dir:
        overrides["use_qasm_dir"] = True
    return [{**seg, **overrides} for seg in segments]


def build_jobs(args: argparse.Namespace) -> tuple[list[Job], dict[str, dict]]:
    compilers = _list(args.compilers) or DEFAULT_COMPILERS
    for name in compilers:
        if name not in REGISTRY:
            sys.exit(f"unknown compiler {name}; choose from: {', '.join(REGISTRY)}")

    jobs: list[Job] = []
    refs: dict[str, dict] = {}
    seen: set[tuple[str, str, str, int]] = set()
    for seg in _segments(args):
        bench: dict[str, circuits.BenchCircuit] = {}
        for fam in seg.get("families", []):
            for n in seg.get("sizes", []):
                c = circuits.generate(fam, n)
                bench[c.name] = c
        if seg.get("use_qasm_dir"):
            # priority: command-line --qasm-dir > qasm_dir of the segment > default compilation/qasm/
            qdir = Path(args.qasm_dir or seg.get("qasm_dir") or circuits.QASM_DIR)
            try:
                loaded = circuits.load_qasm_dir(qdir)
            except circuits.MissingCircuitsError as exc:
                sys.exit(f"error: {exc}")
            for c in loaded:
                bench[c.name] = c
        timeout = seg.get("timeout", args.timeout)
        for c in bench.values():
            if c.name not in refs:
                refs[c.name] = input_reference(c)
            for kind in seg.get("topologies", ALL_TOPOLOGIES):
                topo = topologies.build(kind, c.num_qubits)
                for comp in compilers:
                    for seed in seg.get("seeds", [0]):
                        key = (c.name, topo.name, comp, seed)
                        if key in seen:
                            continue
                        seen.add(key)
                        jobs.append(
                            Job(c, topo, comp, seed, args.equiv_max_qubits, timeout)
                        )
    if not jobs:
        sys.exit("no circuits to run: give --suite / --families + --sizes / --qasm-dir")
    # large circuits first, to shorten the tail of a parallel run
    jobs.sort(key=lambda j: -j.circuit.num_qubits)
    return jobs, refs


def _list(value: str | None) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()] if value else []


def main(argv: list[str] | None = None) -> Path:
    p = argparse.ArgumentParser(description="quspect compilation-quality benchmark")
    p.add_argument("--suite", choices=list(SUITES), help="predefined suite")
    p.add_argument("--families", help=f"circuit families, comma-separated: {','.join(ALL_FAMILIES)}")
    p.add_argument("--sizes", help="qubit counts, comma-separated")
    p.add_argument("--topologies", help=f"topologies: {','.join(ALL_TOPOLOGIES)}")
    p.add_argument("--compilers", help=f"compilers: {','.join(REGISTRY)}")
    p.add_argument("--seeds", help="compiler random seeds, comma-separated")
    p.add_argument("--qasm-dir", help="read *.qasm from this directory")
    p.add_argument("--jobs", type=int, default=1, help="number of parallel processes")
    p.add_argument("--timeout", type=int, default=600, help="timeout of one compilation in seconds; a suite segment can override it")
    p.add_argument(
        "--equiv-max-qubits",
        type=int,
        default=DEFAULT_EQUIV_MAX_QUBITS,
        help="check state-vector equivalence when the number of physical qubits does not exceed this value",
    )
    p.add_argument(
        "--basis",
        choices=["cz", "cx", "ibm"],
        help="target gate set (same as setting the environment variable QBENCH_BASIS; default cz)",
    )
    p.add_argument("--tag", help="suffix of the result directory name; defaults to the suite name")
    p.add_argument("--no-report", action="store_true", help="do not generate the report")
    args = p.parse_args(argv)
    if args.basis and args.basis != os.environ.get("QBENCH_BASIS", "cz"):
        # config reads the gate set at import time; re-execute this process with the new environment
        # variable so that the main process and the workers agree
        os.environ["QBENCH_BASIS"] = args.basis
        os.execv(sys.executable, [sys.executable, "-m", "compilation.run", *sys.argv[1:]])

    import pandas as pd

    quspect_src = module_source("quspect")
    # the import path is printed but not stored: meta.json holds no local paths
    print(f"quspect source: {quspect_src.pop('path')}")
    if quspect_src.get("source") == "git":
        print(
            f"  commit {quspect_src['commit_short']} ({quspect_src['branch']})"
            f" {quspect_src['subject']}"
        )
    else:
        print("  [warning] using an installed package, not a git work tree (check PYTHONPATH)")

    jobs, refs = build_jobs(args)
    out_dir = new_result_dir(RESULTS_ROOT, args.tag or args.suite or "custom")
    print(f"{len(jobs)} compilation jobs -> {out_dir}")

    t0 = time.perf_counter()
    rows: list[dict[str, Any]] = []
    # every finished job is appended to results.partial.jsonl, so a crash does not lose finished results
    partial = (out_dir / "results.partial.jsonl").open("a", encoding="utf-8")

    def record(row: dict[str, Any]) -> None:
        rows.append(_progress(row, len(rows) + 1, len(jobs)))
        partial.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        partial.flush()

    if args.jobs > 1:
        _run_with_hard_timeout(jobs, args.jobs, record)
    else:
        for job in jobs:
            record(run_job(job))
    partial.close()

    df = pd.DataFrame(rows)
    ref_df = pd.DataFrame.from_dict(refs, orient="index")
    df = df.join(ref_df, on="circuit")
    df = df.sort_values(["circuit", "topology", "compiler", "seed"])
    df.to_csv(out_dir / "results.csv", index=False)

    write_json(
        out_dir / "meta.json",
        run_metadata(
            COMPILER_PACKAGES,
            {
                "argv": sys.argv[1:] if argv is None else argv,
                "quspect_source": quspect_src,
                "basis": BASIS_NAME,
                "basis_gates": list(BASIS_GATES),
                "num_jobs": len(jobs),
                "wall_seconds": round(time.perf_counter() - t0, 1),
            },
        ),
    )
    print(f"done in {time.perf_counter() - t0:.1f}s")
    print(df["status"].value_counts().to_string())

    if not args.no_report:
        from compilation import report

        report.main([str(out_dir)])
    return out_dir


HARD_TIMEOUT_GRACE = 60  # seconds: a worker that has not returned after job.timeout + this value is killed


def _worker_loop(conn: Any) -> None:
    """Persistent worker: receives jobs from the pipe and sends results back; exits on None."""
    while True:
        job = conn.recv()
        if job is None:
            return
        conn.send(run_job(job))


def _run_with_hard_timeout(jobs: list[Job], n_workers: int, record: Any) -> None:
    """Run in parallel, with a hard timeout for jobs stuck in native code.

    The ``signal.alarm`` inside ``run_job`` only fires when control returns to Python; if a compiler
    stays in native code that does not return to the interpreter (e.g. a C++ pass of tket), the
    soft timeout does not trigger. Here
    the parent monitors the job time of every worker; beyond ``timeout + HARD_TIMEOUT_GRACE`` it
    kills
    the process, records ``timeout`` and starts a new worker.
    """
    import multiprocessing as mp

    ctx = mp.get_context("spawn")
    pending = list(jobs)
    pending.reverse()  # pop() takes from the end, keeping the original order (large circuits first)

    def spawn() -> dict[str, Any]:
        parent, child = ctx.Pipe()
        proc = ctx.Process(target=_worker_loop, args=(child,), daemon=True)
        proc.start()
        return {"proc": proc, "conn": parent, "job": None, "start": 0.0}

    workers = [spawn() for _ in range(min(n_workers, len(jobs)))]
    while pending or any(w["job"] is not None for w in workers):
        for i, w in enumerate(workers):
            if w["job"] is None and pending:
                w["job"], w["start"] = pending.pop(), time.monotonic()
                w["conn"].send(w["job"])
            job = w["job"]
            if job is None:
                continue
            if w["conn"].poll():
                try:
                    record(w["conn"].recv())
                except EOFError:  # worker exited unexpectedly
                    record(_failed_row(job, "error", "worker exited unexpectedly"))
                    workers[i] = spawn()
                    continue
                w["job"] = None
            elif not w["proc"].is_alive():
                record(_failed_row(job, "error", f"worker exited (exitcode={w['proc'].exitcode})"))
                workers[i] = spawn()
            elif time.monotonic() - w["start"] > job.timeout + HARD_TIMEOUT_GRACE:
                w["proc"].kill()
                w["proc"].join()
                record(_failed_row(job, "timeout", f">{job.timeout}s (hard timeout; native code did not return)"))
                workers[i] = spawn()
        time.sleep(0.05)
    for w in workers:
        try:
            w["conn"].send(None)
        except (BrokenPipeError, OSError):
            pass
        w["proc"].join(timeout=5)


def _failed_row(job: Job, status: str, error: str) -> dict[str, Any]:
    return {
        "circuit": job.circuit.name,
        "family": job.circuit.family,
        "n_logical": job.circuit.num_qubits,
        "topology": job.topology.name,
        "topology_kind": job.topology.kind,
        "n_physical": job.topology.num_qubits,
        "compiler": job.compiler,
        "seed": job.seed,
        "status": status,
        "error": error,
    }


def _progress(row: dict[str, Any], k: int, total: int) -> dict[str, Any]:
    status = row["status"]
    msg = f"[{k}/{total}] {row['circuit']:<16} {row['topology']:<14} {row['compiler']:<11} seed={row['seed']} {status}"
    if status.startswith("ok"):
        msg += f"  2q={row['n_2q']} depth={row['depth']}"
    else:
        msg += f"  {row.get('error', '')}"
    print(msg, flush=True)
    return row


if __name__ == "__main__":
    main()
