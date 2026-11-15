"""Record the instances that the Lagrangian CX orientation (``orient_cx_gates``) actually faces in quspect O3.

Under the IBM gate set {cx, rz, sx, x}, quspect O3 (seed 0) is run once per (circuit, topology) with
``quspect.transpiler._transpile.orient_cx_gates`` replaced at run time by a wrapper that records its input circuit
and the output of the original function (which CX gates were flipped). Identical circuits are stored once. No source change.

Usage (repository root; quspect 8ec73d8)::

    QBENCH_BASIS=ibm PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/orientation/capture.py --jobs 4

Output: instances/<circuit>__<topology>.pkl (list of instances; packed as instances.tar.gz) and capture.jsonl (one line per compilation).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pickle
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault("QBENCH_BASIS", "ibm")
HERE = Path(__file__).resolve().parent
OUT = HERE / "instances"


def _key(circ) -> str:  # noqa: ANN001
    h = hashlib.sha1()
    for ins in circ.instructions:
        h.update(repr((ins.gate.name, ins.qubits, getattr(ins.gate, "params", ()))).encode())
    return h.hexdigest()


def run_one(name: str, qasm: str, topo_kind: str, n: int) -> dict:
    from compilation.config import BASIS_GATES
    from compilation.topologies import BUILDERS
    from quspect.ir import qasm2_loads
    from quspect.transpiler import CompilationTarget, transpile
    from quspect.transpiler import _transpile as T

    assert BASIS_GATES == ("cx", "rz", "sx", "x"), BASIS_GATES
    topo = BUILDERS[topo_kind](n)
    orig = T.orient_cx_gates
    seen: dict[str, dict] = {}

    def spy(circuit, one_qubit, **kw):  # noqa: ANN001, ANN003, ANN202
        out = orig(circuit, one_qubit, **kw)
        k = _key(circuit)
        if k not in seen:
            flipped = []
            if out is not circuit:
                # flip set of the original function: compare the CX directions of the output with the input
                cin = [i.qubits for i in circuit.instructions if i.gate.name == "cx"]
                cout = [i.qubits for i in out.instructions if i.gate.name == "cx"]
                flipped = [g for g, (a, b) in enumerate(zip(cin, cout, strict=True)) if a != b]
            seen[k] = {
                "circuit": circuit,
                "one_qubit": sorted(one_qubit),
                "flipped": flipped,
            }
        return out

    T.orient_cx_gates = spy
    target = CompilationTarget.from_coupling_map(
        topo.num_qubits, list(topo.edges), native_gates=set(BASIS_GATES)
    )
    t0 = time.perf_counter()
    try:
        res = transpile(qasm2_loads(qasm), target, optimization_level=3, seed=0)
        n_1q = sum(1 for i in res.circuit.instructions if i.is_gate and len(i.qubits) == 1)
        n_2q = sum(1 for i in res.circuit.instructions if i.is_gate and len(i.qubits) == 2)
        err = None
    except Exception as exc:  # noqa: BLE001
        n_1q = n_2q = None
        err = repr(exc)[:300]
    finally:
        T.orient_cx_gates = orig
    sec = time.perf_counter() - t0
    tag = f"{name}__{topo.name}"
    insts = list(seen.values())
    with open(OUT / f"{tag}.pkl", "wb") as f:
        pickle.dump(insts, f)
    return {
        "tag": tag,
        "circuit": name,
        "topology": topo.name,
        "seconds": round(sec, 2),
        "final_n_1q": n_1q,
        "final_n_2q": n_2q,
        "n_instances": len(insts),
        "n_cx": [sum(1 for i in d["circuit"].instructions if i.gate.name == "cx") for d in insts],
        "error": err,
    }


def main() -> None:
    from compilation import circuits

    p = argparse.ArgumentParser()
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--only", default=None)
    args = p.parse_args()
    OUT.mkdir(exist_ok=True)
    jobs = []
    for bc in circuits.load_qasm_dir():
        for kind in ("line", "heavy_hex", "full"):
            jobs.append((bc.name, bc.qasm, kind, bc.num_qubits))
    for fam in circuits.GENERATORS:
        for n in (6, 10, 16):
            bc = circuits.generate(fam, n, seed=0)
            for kind in ("line", "heavy_hex", "full"):
                jobs.append((bc.name, bc.qasm, kind, bc.num_qubits))
    if args.only:
        jobs = [j for j in jobs if args.only in j[0]]
    log = HERE / "capture.jsonl"
    done = set()
    if log.exists():
        done = {json.loads(line)["tag"].split("__")[0] + "|" + json.loads(line)["topology"].split("_")[0]
                for line in log.read_text().splitlines()}
    with ProcessPoolExecutor(args.jobs) as ex:
        futs = {}
        for j in jobs:
            key = j[0] + "|" + j[2].split("_")[0]
            if key in done:
                continue
            futs[ex.submit(run_one, *j)] = j
        for fut in as_completed(futs):
            try:
                row = fut.result()
            except Exception as exc:  # noqa: BLE001
                j = futs[fut]
                row = {"tag": f"{j[0]}__{j[2]}", "circuit": j[0], "topology": j[2], "error": repr(exc)[:300]}
            with open(log, "a") as f:
                f.write(json.dumps(row) + "\n")
            print(row["tag"], row.get("seconds"), row.get("n_cx"), row.get("error"), flush=True)


if __name__ == "__main__":
    main()
