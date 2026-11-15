"""Compile and save output circuits: quspect O3 (default), quspect O3 without scheduling, Qiskit O3; CZ gate set, seed 0.

In the default run, ``_transpile.schedule_for_depth`` is wrapped by a recorder that finds the call producing the final
output (gate by gate after relabelling the qubits) and also saves its input (same gates, order before scheduling).
Without scheduling: the same function is replaced by the identity (in this process only; no source change).

Usage (repository root; quspect 8ec73d8): PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/schedule/compile_outputs.py --jobs 6
Output: qasm/<variant>/<case>.qasm.gz and rows.jsonl (one line per case: gate counts, whether the call was matched, ...).
"""

from __future__ import annotations

import argparse
import gzip
import json
import multiprocessing as mp
import signal
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "qasm"
TOPOS = ["line", "ring", "grid", "heavy_hex", "full"]
SIZES = [6, 10, 16, 20]


def instances():
    from compilation import circuits, topologies

    out = []
    for c in circuits.load_qasm_dir(circuits.QASM_DIR):
        for t in TOPOS:
            out.append(("std42", c, topologies.build(t, c.num_qubits)))
    for fam in circuits.GENERATORS:
        for n in SIZES:
            c = circuits.generate(fam, n)
            for t in TOPOS:
                out.append(("synth", c, topologies.build(t, c.num_qubits)))
    return out


def _key(c):
    return [(i.gate.name, tuple(i.qubits), tuple(getattr(i.gate, "params", ()) or ())) for i in c.instructions]


def _relabel(c, fk):
    k = _key(c)
    if len(k) != len(fk):
        return None
    m = {}
    for (n1, q1, p1), (n2, q2, p2) in zip(k, fk):
        if n1 != n2 or len(q1) != len(q2) or p1 != p2:
            return None
        for a, b in zip(q1, q2):
            if m.setdefault(a, b) != b:
                return None
    return m


def _to_qasm_phys(circ, n_phys, mapping=None):
    from qiskit import QuantumCircuit, qasm2

    from quspect.ir import QASM2Exporter

    phys = QuantumCircuit(n_phys)
    if circ.instructions:
        qc = QuantumCircuit.from_qasm_str(QASM2Exporter().export(circ))
        if mapping:
            free = iter(sorted(set(range(n_phys)) - set(mapping.values())))
            qubits = [mapping[w] if w in mapping else next(free) for w in range(qc.num_qubits)]
        else:
            qubits = list(range(qc.num_qubits))
        phys.compose(qc, qubits=qubits, inplace=True)
    return qasm2.dumps(phys)


def _save(variant, name, text):
    d = OUT / variant
    d.mkdir(parents=True, exist_ok=True)
    with gzip.open(d / f"{name}.qasm.gz", "wt") as f:
        f.write(text)


class _TO(Exception):
    pass


def _alarm(*_):
    raise _TO


def work(item):
    suite, bc, topo = item
    import quspect.transpiler._transpile as T
    from quspect.ir import qasm2_loads
    from quspect.transpiler import CompilationTarget, transpile

    from compilation.compilers.qiskit_compiler import QiskitCompiler
    from compilation.config import BASIS_GATES

    name = f"{bc.name}__{topo.name}"
    row = {"suite": suite, "circuit": bc.name, "topology": topo.name, "kind": topo.kind,
           "n_logical": bc.num_qubits, "n_physical": topo.num_qubits, "case": name}
    tgt = CompilationTarget.from_coupling_map(topo.num_qubits, list(topo.edges), native_gates=set(BASIS_GATES))
    orig = T.schedule_for_depth
    signal.signal(signal.SIGALRM, _alarm)
    try:
        # 1. default (record the scheduling calls)
        calls = []

        def rec(c, **k):
            out = orig(c, **k)
            calls.append((c, out))
            return out

        T.schedule_for_depth = rec
        signal.alarm(1200)
        t0 = time.perf_counter()
        res = transpile(qasm2_loads(bc.qasm), tgt, optimization_level=3, seed=0)
        row["sec_default"] = round(time.perf_counter() - t0, 2)
        signal.alarm(0)
        _save("quspect_O3", name, _to_qasm_phys(res.circuit, topo.num_qubits))
        fk = _key(res.circuit)
        row["n_sched_calls"] = len(calls)
        match = None
        for j in range(len(calls) - 1, -1, -1):
            m = _relabel(calls[j][1], fk)
            if m is not None:
                match = (j, m)
                break
        row["matched_call"] = None if match is None else match[0]
        if match is not None:
            j, m = match
            inp = calls[j][0]
            # is the input of this call itself the output of an earlier scheduling call (the "reorder first" path)?
            # (decided by the two-qubit gate sequence: single-qubit minimization does not reorder two-qubit gates)
            def seq2(c):
                return [(i.gate.name, tuple(i.qubits)) for i in c.instructions if len(i.qubits) == 2]

            s_in = seq2(inp)
            row["input_prescheduled"] = any(
                seq2(o) == s_in and seq2(a) != s_in for a, o in calls[:j]
            )
            _save("quspect_O3_presched", name, _to_qasm_phys(inp, topo.num_qubits, m))
        # 2. scheduling off
        T.schedule_for_depth = lambda c, **k: c
        signal.alarm(1200)
        res2 = transpile(qasm2_loads(bc.qasm), tgt, optimization_level=3, seed=0)
        signal.alarm(0)
        _save("quspect_O3_nosched", name, _to_qasm_phys(res2.circuit, topo.num_qubits))
        T.schedule_for_depth = orig
        # 3. Qiskit O3
        signal.alarm(1200)
        r3 = QiskitCompiler(3).compile(bc.qasm, topo, 0)
        signal.alarm(0)
        from qiskit import qasm2

        _save("qiskit_O3", name, qasm2.dumps(r3.circuit))
        row["status"] = "ok"
    except _TO:
        row["status"] = "timeout"
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error"
        row["error"] = f"{type(exc).__name__}: {exc}"[:300] + traceback.format_exc()[-300:]
    finally:
        signal.alarm(0)
        T.schedule_for_depth = orig
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    items = instances()
    done = set()
    rows_path = HERE / "rows.jsonl"
    if rows_path.exists():
        for line in rows_path.read_text().splitlines():
            r = json.loads(line)
            if r["status"] == "ok":
                done.add(r["case"])
    items = [it for it in items if f"{it[1].name}__{it[2].name}" not in done]
    items.sort(key=lambda it: -it[1].num_qubits)
    if args.limit:
        items = items[: args.limit]
    print(f"{len(items)} cases to run", file=sys.stderr)
    ctx = mp.get_context("spawn")
    with ctx.Pool(args.jobs, maxtasksperchild=4) as pool, rows_path.open("a") as f:
        for i, row in enumerate(pool.imap_unordered(work, items)):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            print(i, row["case"], row["status"], row.get("sec_default"), file=sys.stderr)


if __name__ == "__main__":
    main()
