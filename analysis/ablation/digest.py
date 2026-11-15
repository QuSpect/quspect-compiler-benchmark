"""SHA-256 digests of quspect compiler outputs: check that the ablation build with all switches off is
bit-identical to the unmodified compiler.

For every (circuit, topology, seed) of a suite, call ``quspect.transpiler.transpile``, hash the QASM text of
the physical output circuit together with the initial and final layouts, and write a JSON file
(key = circuit|topology|seed). The quspect under test is the one on ``PYTHONPATH``; run the script once per
source tree and compare the two files with ``--compare``.

Usage (from the repository root)::

    PYTHONPATH=<quspect source tree> python -m analysis.ablation.digest \\
        --suite qasm --level 3 --jobs 16 --out a.json
    python -m analysis.ablation.digest --compare a.json b.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import sys
from typing import Any

from compilation import run as brun
from compilation.config import BASIS_GATES


def _digest(args: tuple[Any, Any, int, int]) -> tuple[str, str, dict[str, Any]]:
    circuit, topo, seed, level = args
    from quspect.ir import QASM2Exporter, qasm2_loads
    from quspect.transpiler import CompilationTarget, transpile

    key = f"{circuit.name}|{topo.name}|{seed}"
    try:
        target = CompilationTarget.from_coupling_map(
            topo.num_qubits, list(topo.edges), native_gates=set(BASIS_GATES)
        )
        res = transpile(
            qasm2_loads(circuit.qasm), target, optimization_level=level, seed=seed
        )
        text = QASM2Exporter().export(res.circuit) if res.circuit.instructions else ""
        h = hashlib.sha256()
        h.update(text.encode())
        h.update(repr((res.initial_layout, res.final_layout)).encode())
        info: dict[str, Any] = {"selected": res.stats.selected}
        if "numeric" in res.stats.selected:
            # final compiler: outputs selected from numerical instantiation (numeric3q / numeric-blocks) are
            # also stored, for an independent check
            info.update(
                circuit=circuit.name,
                topology=topo.name,
                seed=seed,
                edges=[list(e) for e in topo.edges],
                n_logical=circuit.num_qubits,
                n_physical=topo.num_qubits,
                logical_qasm=circuit.qasm,
                compiled_qasm=text,
                initial_layout=list(map(int, res.initial_layout)),
                final_layout=list(map(int, res.final_layout)),
            )
        return key, h.hexdigest(), info
    except Exception as exc:  # noqa: BLE001
        return key, f"error:{type(exc).__name__}:{exc}", {}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--suite")
    p.add_argument("--level", type=int, default=3)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--out")
    p.add_argument("--max-qubits", type=int, default=10**9)
    p.add_argument("--seeds", default=None, help="only these seeds (comma-separated; default: the seeds of the suite)")
    p.add_argument("--compare", nargs=2)
    a = p.parse_args()
    if a.compare:
        x, y = (json.load(open(f)) for f in a.compare)
        keys = sorted(set(x) | set(y))
        diff = [k for k in keys if x.get(k) != y.get(k)]
        print(f"{len(keys)} cases, {len(diff)} differ")
        for k in diff[:20]:
            print("  ", k, x.get(k, "-")[:16], y.get(k, "-")[:16])
        sys.exit(1 if diff else 0)
    ns = argparse.Namespace(
        suite=a.suite,
        compilers="quspect_O3",
        families=None,
        sizes=None,
        topologies=None,
        seeds=a.seeds,
        qasm_dir=None,
        equiv_max_qubits=0,
        timeout=600,
    )
    jobs, _ = brun.build_jobs(ns)
    tasks = [
        (j.circuit, j.topology, j.seed, a.level)
        for j in jobs
        if j.circuit.num_qubits <= a.max_qubits
    ]
    ctx = mp.get_context("spawn")
    with ctx.Pool(a.jobs, maxtasksperchild=20) as pool:
        rows = list(pool.imap_unordered(_digest, tasks, chunksize=1))
    out = {k: v for k, v, _ in rows}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=0, sort_keys=True)
    # side files: the label of the selected candidate per case, and the output circuits selected from
    # numerical instantiation
    with open(a.out + ".selected.json", "w") as f:
        json.dump({k: i.get("selected") for k, _, i in rows}, f, indent=0, sort_keys=True)
    numeric = [{"key": k, **i} for k, _, i in rows if "logical_qasm" in i]
    if numeric:
        import gzip

        with gzip.open(a.out + ".numeric.jsonl.gz", "wt") as f:
            for r in numeric:
                f.write(json.dumps(r) + "\n")
    n_err = sum(1 for v in out.values() if v.startswith("error:"))
    print(f"{len(out)} cases written to {a.out} (errors: {n_err})")


if __name__ == "__main__":
    main()
