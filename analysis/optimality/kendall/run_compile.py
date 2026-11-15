"""Compile the QV instances on line_n with quspect O3 / Qiskit O3 / tket O2 (CZ gate set) and record the two-qubit counts etc.

Usage: PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/kendall/run_compile.py [--jobs 4]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instances import HERE, instances  # noqa: E402

OUT = HERE / "results" / "compile.jsonl"
EQUIV_MAX = 12


def work(args):
    n, s, path, comp = args
    from compilation import metrics
    from compilation.circuits import BenchCircuit
    from compilation.compilers import REGISTRY
    from compilation.topologies import line

    qasm = Path(path).read_text()
    topo = line(n)
    row = {"n": n, "seed": s, "compiler": comp}
    t0 = time.perf_counter()
    try:
        if comp == "quspect_O3":
            res, selected = _quspect(qasm, topo)
            row["selected"] = selected
        else:
            res = REGISTRY[comp]().compile(qasm, topo, 0)
    except Exception as exc:  # noqa: BLE001
        row.update(status="error", error=repr(exc)[:300])
        return row
    row["seconds"] = round(time.perf_counter() - t0, 2)
    row.update(metrics.quality_metrics(res.circuit))
    row["bad_basis"] = metrics.check_basis(res.circuit)
    row["bad_edges"] = metrics.check_coupling(res.circuit, topo)
    if n <= EQUIV_MAX:
        bc = BenchCircuit(f"qv_{n}_s{s}", "qv", n, qasm)
        fid = metrics.check_equivalence(bc.qasm, res, topo)
        row["fidelity"] = fid
        row["status"] = "ok" if metrics.is_equivalent(fid) else "wrong_result"
    else:
        row["status"] = "ok_unverified"
    return row


def _quspect(qasm, topo):
    from qiskit import QuantumCircuit

    from compilation.compilers.base import CompileResult
    from compilation.config import BASIS_GATES
    from quspect.ir import QASM2Exporter, qasm2_loads
    from quspect.transpiler import CompilationTarget, transpile

    target = CompilationTarget.from_coupling_map(
        topo.num_qubits, list(topo.edges), native_gates=set(BASIS_GATES)
    )
    r = transpile(qasm2_loads(qasm), target, optimization_level=3, seed=0)
    phys = QuantumCircuit(topo.num_qubits)
    qc = QuantumCircuit.from_qasm_str(QASM2Exporter().export(r.circuit))
    phys.compose(qc, qubits=list(range(qc.num_qubits)), inplace=True)
    return (
        CompileResult(
            circuit=phys,
            initial_layout=list(r.initial_layout),
            final_layout=list(r.final_layout),
            seconds=r.stats.seconds,
            extra={"swaps": r.stats.num_swaps},
        ),
        r.stats.selected,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--compilers", default="quspect_O3,qiskit_O3,tket_O2")
    a = ap.parse_args()
    OUT.parent.mkdir(exist_ok=True)
    done = set()
    if OUT.exists():
        for line in OUT.read_text().splitlines():
            r = json.loads(line)
            done.add((r["n"], r["seed"], r["compiler"]))
    tasks = [
        (n, s, str(p), c)
        for n, s, p in instances()
        for c in a.compilers.split(",")
        if (n, s, c) not in done
    ]
    tasks.sort(key=lambda t: -t[0])  # large instances first
    with Pool(a.jobs, maxtasksperchild=1) as pool, OUT.open("a") as f:
        for row in pool.imap_unordered(work, tasks):
            f.write(json.dumps(row) + "\n")
            f.flush()
            print(row["n"], row["seed"], row["compiler"], row.get("n_2q"), row.get("status"), row.get("selected", ""), flush=True)


if __name__ == "__main__":
    main()
