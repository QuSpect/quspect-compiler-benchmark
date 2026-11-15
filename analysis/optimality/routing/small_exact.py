"""Gap between the quspect O3 routing and the exact optimum on small circuits (LNS on / off).

For every (circuit, topology):
1. Run quspect O3 twice: default (LNS on) and LNS off (``_transpile._LNS_LEVEL`` set to 99 at run time,
   no source change). The selected routing candidate is recorded (``_CandidatePlan``: routing DAG, initial layout, events).
2. On the selected candidate, quspect's own exact A* (``_route_lns.exact_route``; exact under the SWAP count,
   see its documentation for the merge-aware model) gives the minimum SWAP count and merge-aware SWAP cost (CZ) from the same layout.
3. The routing DAG (two-qubit nodes and dependencies only) is exported for OLSQ2, free layout (olsq_run.py).

Usage (repository root; previous version: quspect 8ec73d8)::

    PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/routing/small_exact.py --jobs 6

Final version (quspect be4ecda with the ablation switches, so that the selected routing candidate is well defined)::

    QUSPECT_ABLATE=repass,pp_pre,num3q PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/routing/small_exact.py \\
        --jobs 6 --out analysis/optimality/routing/results/small_exact_final.jsonl
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import signal
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent

EXACT_EXPANSIONS = 3_000_000
# instances with more routing nodes are not solved by A* within the budget: skip the exact search (quspect data only)
MAX_EXACT_NODES = 300
TOPOLOGIES = ("line", "ring", "grid", "heavy_hex")


def instances() -> list[tuple[str, str, int, str]]:
    from compilation import circuits

    out = []
    bench = []
    for fam in circuits.GENERATORS:
        for n in (6, 8):
            bench.append(circuits.generate(fam, n))
    for d in ("qasm", "qasm_arxiv"):
        for c in circuits.load_qasm_dir(ROOT / "compilation" / d):
            if 4 <= c.num_qubits <= 8:
                bench.append(c)
    for c in bench:
        for kind in TOPOLOGIES:
            out.append((c.name, kind, c.num_qubits, c.qasm))
    return out


def _compile(qasm: str, topo, lns: bool):
    """quspect O3 (seed 0); returns (result, selected candidate, metrics row, target)."""
    from qiskit import QuantumCircuit

    import quspect.transpiler._mapping as mapping
    import quspect.transpiler._transpile as tr
    from compilation import metrics
    from compilation.compilers.base import CompileResult
    from compilation.config import BASIS_GATES
    from quspect.ir import QASM2Exporter, qasm2_loads
    from quspect.transpiler import CompilationTarget, transpile

    seen: list = []
    orig_build = mapping._CandidatePlan.build_circuit

    def build(self):  # noqa: ANN001, ANN202
        seen.append(self)
        return orig_build(self)

    old_level = tr._LNS_LEVEL
    mapping._CandidatePlan.build_circuit = build
    tr._LNS_LEVEL = old_level if lns else 99
    try:
        circuit = qasm2_loads(qasm)
        target = CompilationTarget.from_coupling_map(
            topo.num_qubits, list(topo.edges), native_gates=set(BASIS_GATES)
        )
        t0 = time.perf_counter()
        res = transpile(circuit, target, optimization_level=3, seed=0)
        secs = time.perf_counter() - t0
    finally:
        mapping._CandidatePlan.build_circuit = orig_build
        tr._LNS_LEVEL = old_level
    phys = QuantumCircuit(topo.num_qubits)
    if res.circuit.instructions:
        qc = QuantumCircuit.from_qasm_str(QASM2Exporter().export(res.circuit))
        phys.compose(qc, qubits=list(range(qc.num_qubits)), inplace=True)
    cr = CompileResult(
        circuit=phys,
        initial_layout=list(res.initial_layout),
        final_layout=list(res.final_layout),
        seconds=secs,
        extra={},
    )
    row = metrics.quality_metrics(phys)
    row["bad_edges"] = metrics.check_coupling(phys, topo)
    if topo.num_qubits <= 20:
        row["fidelity"] = metrics.check_equivalence(qasm, cr, topo)
    chosen = None
    # final version: instantiation of routed three-qubit blocks prefixes the label with numeric-blocks/<candidate>;
    # with QUSPECT_ABLATE=repass,pp_pre,num3q there is only the main routing pass, whose selected candidate this is
    label = res.stats.selected.removeprefix("numeric-blocks/")
    for plan in seen:
        if plan.label == label and chosen is None:
            chosen = plan
    return res, chosen, row, target


def _dag_export(plan, topo) -> dict | None:
    dag = plan.prep.dag
    if any(q >= 0 for q in dag.nq3):
        return None
    idx = {}
    gates = []
    for n in range(len(dag.nodes)):
        if dag.nq1[n] >= 0 and dag.nq2[n] >= 0:
            idx[n] = len(gates)
            gates.append([dag.nq1[n], dag.nq2[n]])
    deps = set()

    # dependencies across measurement nodes follow the transitive closure (only the order between two-qubit nodes is kept)
    def preds2q(n, acc, seen):
        for p in dag.pred[n]:
            if p in seen:
                continue
            seen.add(p)
            if p in idx:
                acc.add(p)
            else:
                preds2q(p, acc, seen)

    for n in idx:
        acc: set[int] = set()
        preds2q(n, acc, set())
        for p in acc:
            deps.add((idx[p], idx[n]))
    return {
        "num_logical": plan.prep.num_logical,
        "num_physical": topo.num_qubits,
        "edges": [list(e) for e in topo.edges],
        "gates": gates,
        "deps": sorted(deps),
    }


def run_one(args: tuple) -> dict:
    name, kind, nq, qasm = args
    from compilation import topologies
    from quspect.transpiler import SABRE
    from quspect.transpiler._route_lns import exact_route, routing_cost

    topo = topologies.build(kind, nq)
    row: dict = {"circuit": name, "topology": topo.name, "n_logical": nq}
    for mode in ("on", "off"):
        try:
            res, plan, m, target = _compile(qasm, topo, mode == "on")
        except Exception as exc:  # noqa: BLE001
            row[f"{mode}_error"] = f"{type(exc).__name__}: {exc}"[:300]
            continue
        row[f"{mode}_n2q"] = m["n_2q"]
        row[f"{mode}_depth"] = m["depth"]
        row[f"{mode}_fid"] = m.get("fidelity")
        row[f"{mode}_bad_edges"] = m["bad_edges"]
        row[f"{mode}_selected"] = res.stats.selected
        row[f"{mode}_swaps"] = res.stats.num_swaps
        if plan is None or plan.prep is None or not plan.route_layout:
            row[f"{mode}_note"] = "selected candidate has no event routing"
            continue
        router = SABRE(target)
        events = plan.route_events
        row[f"{mode}_cost"] = routing_cost(router, plan.prep, plan.route_layout, events)
        row[f"{mode}_cost_plain"] = routing_cost(
            router, plan.prep, plan.route_layout, events, merge_costs=False
        )
        row[f"{mode}_nodes"] = len(plan.prep.dag.nodes)
        if len(plan.prep.dag.nodes) > MAX_EXACT_NODES:
            row[f"{mode}_note"] = f"exact search skipped (> {MAX_EXACT_NODES} routing nodes)"
            continue
        for tag, merge in (("swapopt", False), ("costopt", True)):
            t0 = time.perf_counter()
            ex = exact_route(
                router,
                plan.prep,
                plan.route_layout,
                merge_costs=merge,
                max_expansions=EXACT_EXPANSIONS,
            )
            row[f"{mode}_{tag}_secs"] = round(time.perf_counter() - t0, 2)
            if ex is None:
                continue
            row[f"{mode}_{tag}_found"] = ex.found
            row[f"{mode}_{tag}_optimal"] = ex.optimal
            row[f"{mode}_{tag}_cost"] = ex.cost
            row[f"{mode}_{tag}_swaps"] = ex.num_swaps
            row[f"{mode}_{tag}_lb"] = ex.lower_bound
            # SWAP count of the merge-aware optimum / merge-aware cost of the SWAP-minimal routing
            if ex.found:
                other = routing_cost(
                    router, plan.prep, plan.route_layout, ex.events, merge_costs=not merge
                )
                row[f"{mode}_{tag}_other"] = other
        dag = _dag_export(plan, topo)
        if dag is not None:
            dag["layout_fixed"] = list(plan.route_layout[: plan.prep.num_logical])
            row[f"{mode}_dag"] = dag
    return row


def _worker(args: tuple) -> dict:
    def alarm(signum, frame):  # noqa: ANN001, ARG001
        raise TimeoutError

    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(1800)
    try:
        return run_one(args)
    except BaseException as exc:  # noqa: BLE001
        return {
            "circuit": args[0],
            "topology_kind": args[1],
            "error": f"{type(exc).__name__}: {exc}"[:300],
            "tb": traceback.format_exc()[-800:],
        }
    finally:
        signal.alarm(0)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--out", default=str(HERE / "results" / "small_exact.jsonl"))
    a = p.parse_args()
    jobs = instances()
    if a.limit:
        jobs = jobs[: a.limit]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["circuit"], r.get("topology_kind") or r["topology"].split("_")[0]))
    jobs = [j for j in jobs if (j[0], j[1]) not in done and (j[0], j[1].split("_")[0]) not in done]
    print(f"{len(jobs)} jobs", flush=True)
    ctx = mp.get_context("spawn")
    with ctx.Pool(a.jobs, maxtasksperchild=1) as pool, out.open("a") as f:
        for i, row in enumerate(pool.imap_unordered(_worker, jobs)):
            row.setdefault("topology_kind", next(k for k in TOPOLOGIES if row.get("topology", k).startswith(k)))
            f.write(json.dumps(row) + "\n")
            f.flush()
            print(i, row["circuit"], row.get("topology"), row.get("on_swaps"),
                  row.get("on_swapopt_swaps"), row.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
