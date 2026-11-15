"""Routing only, quspect SABRE + LNS (reference): inserted SWAPs on the routing instances of a suite.

Same protocol as the SimpleTES evaluator: output circuit = the original gates (unchanged) + inserted SWAPs,
metric = number of inserted SWAPs; no elimination of final SWAPs (elide_permutations=False).

Configuration:
  sabre : quspect SABRE (exact VF2 layout + 1 low-dilation start + 20 random layouts, 4 forward-backward
          iterations per layout, 20 swap trials); the routing with the fewest SWAPs is taken
  lns   : LNS on the best K sabre candidates (windows 1-4, then 6/8/12; plain SWAP-count cost)

Every result passes an independent replay check: every two-qubit gate lies on a coupling edge and the gate
sequence on every logical qubit equals that of the original circuit.

Usage: python run_qs_routing.py --suite 72 --out qs_sabre_lns_72.json   (`72` = sabre_suite.json of the
SimpleTES checkout, SIMPLETES_ROOT; see simpletes_paths.py)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simpletes_paths  # noqa: E402


def qasm3_to_qasm2(text: str) -> str:
    out = ["OPENQASM 2.0;", 'include "qelib1.inc";']
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("OPENQASM") or s.startswith("include") or s.startswith("//"):
            continue
        m = re.fullmatch(r"qubit\[(\d+)\]\s+(\w+);", s)
        if m:
            out.append(f"qreg {m.group(2)}[{m.group(1)}];")
            continue
        m = re.fullmatch(r"bit\[(\d+)\]\s+(\w+);", s)
        if m:
            out.append(f"creg {m.group(2)}[{m.group(1)}];")
            continue
        out.append(s)
    return "\n".join(out) + "\n"


def _key(instr):
    params = tuple(round(float(p), 12) for p in getattr(instr.gate, "params", ()) or ())
    return instr.gate.name, params


def validate(original, routed, initial_mapping, n_logical, adj) -> tuple[bool, str, int]:
    """Return (ok, msg, swaps). `routed` is in wire space: wire w stays on physical qubit initial_mapping[w]."""
    want: list[list] = [[] for _ in range(n_logical)]
    for ins in original:
        if not ins.is_gate:
            continue
        qs = tuple(ins.qubits)
        for q in qs:
            want[q].append((_key(ins), qs))
    got: list[list] = [[] for _ in range(n_logical)]
    nw = len(initial_mapping)
    content = list(range(nw))  # wire -> logical (>= n_logical means ancilla)
    swaps = 0
    for ins in routed:
        if not ins.is_gate:
            continue
        ws = tuple(ins.qubits)
        if len(ws) == 2:
            pa, pb = initial_mapping[ws[0]], initial_mapping[ws[1]]
            if pb not in adj[pa]:
                return False, f"2q gate {ins.gate.name} on non-edge ({pa},{pb})", swaps
        if ins.gate.name == "swap":
            swaps += 1
            a, b = ws
            content[a], content[b] = content[b], content[a]
            continue
        ls = tuple(content[w] for w in ws)
        if any(l >= n_logical for l in ls):
            return False, f"gate {ins.gate.name} on ancilla", swaps
        for l in ls:
            got[l].append((_key(ins), ls))
    for q in range(n_logical):
        if got[q] != want[q]:
            return False, f"gate sequence mismatch on logical {q} ({len(got[q])} vs {len(want[q])})", swaps
    return True, "ok", swaps


def run_case(args):
    case, suite_dir, cfg = args
    from quspect.ir import qasm2_loads
    from quspect.transpiler import CompilationTarget
    from quspect.transpiler._mapping import SABRE
    from quspect.transpiler._route_lns import refine_plans

    suite_dir = Path(suite_dir)
    qasm = qasm3_to_qasm2((suite_dir / case["qasm3_path"]).read_text())
    topo = simpletes_paths.load_topology(suite_dir, case["topology_path"])
    n_phys = topo["num_qubits"]
    edges = [tuple(e) for e in topo["edges"]]
    adj = [set() for _ in range(n_phys)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    circ = qasm2_loads(qasm)
    n_log = circ.num_qubits
    target = CompilationTarget.from_coupling_map(n_phys, edges)
    sabre = SABRE(target, dilation_layouts=cfg["dilation"])

    t0 = time.perf_counter()
    plans = sabre._candidate_plans(
        circ, iter_num=cfg["iters"], seed=case["seed"], layout_trials=cfg["layout_trials"],
        swap_trials=cfg["swap_trials"], elide_permutations=False,
    )
    plans.sort(key=lambda p: (p.num_swaps, p.depth))
    t_sabre = time.perf_counter() - t0
    best_sabre = plans[0]
    rec = {"id": case["id"], "topology": Path(case["topology_path"]).stem, "n_log": n_log,
           "sabre_swaps": best_sabre.num_swaps, "sabre_label": best_sabre.label,
           "n_candidates": len(plans), "t_sabre": round(t_sabre, 2)}

    best = best_sabre
    if cfg["lns_top"] > 0 and best_sabre.num_swaps > 0:
        t1 = time.perf_counter()
        top = plans[: cfg["lns_top"]]
        common = dict(window_expansions=cfg["win_exp"], total_expansions=cfg["tot_exp"],
                      merge_costs=False, passes=cfg["passes"], max_window_nodes=cfg["max_nodes"])
        light = dict(window_swaps=(1, 2, 3, 4), **common)
        refined = refine_plans(sabre, [(p, "lns/", light) for p in top])
        pool = [r if r is not None and r.num_swaps <= p.num_swaps else p for p, r in zip(top, refined)]
        pool.sort(key=lambda p: (p.num_swaps, p.depth))
        heavy = dict(window_swaps=(6, 8, 12), **common)
        for _ in range(cfg["rounds"]):
            before = pool[0].num_swaps
            r2 = refine_plans(sabre, [(pool[0], "lnsh/", heavy)])[0]
            if r2 is not None and r2.num_swaps <= pool[0].num_swaps:
                pool[0] = r2
            r1 = refine_plans(sabre, [(pool[0], "lns/", light)])[0]
            if r1 is not None and r1.num_swaps <= pool[0].num_swaps:
                pool[0] = r1
            if pool[0].num_swaps >= before:
                break
        best = min(pool, key=lambda p: (p.num_swaps, p.depth))
        rec["t_lns"] = round(time.perf_counter() - t1, 2)
    rec["final_swaps"] = best.num_swaps
    routed = best.build_circuit()
    ok, msg, counted = validate(circ, routed, best.initial_mapping, n_log, adj)
    rec.update(valid=ok, valid_msg=msg, counted_swaps=counted, final_label=best.label)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--layout-trials", type=int, default=20)
    ap.add_argument("--swap-trials", type=int, default=20)
    ap.add_argument("--iters", type=int, default=4)
    ap.add_argument("--dilation", type=int, default=1)
    ap.add_argument("--lns-top", type=int, default=4)
    ap.add_argument("--win-exp", type=int, default=2000)
    ap.add_argument("--tot-exp", type=int, default=4_000_000)
    ap.add_argument("--only", default="")
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--max-nodes", type=int, default=64)
    ap.add_argument("--rounds", type=int, default=1)
    a = ap.parse_args()
    suite = simpletes_paths.benchmarks_dir() / "sabre_suite.json" if a.suite == "72" else Path(a.suite)
    cases = json.loads(suite.read_text())["cases"]
    if a.only:
        cases = [c for c in cases if re.search(a.only, c["id"])]
    for rel in sorted({c["topology_path"] for c in cases}):  # fail early if the SimpleTES checkout is missing
        simpletes_paths.load_topology(suite.parent, rel)
    cfg = dict(layout_trials=a.layout_trials, swap_trials=a.swap_trials, iters=a.iters,
               dilation=a.dilation, lns_top=a.lns_top, win_exp=a.win_exp, tot_exp=a.tot_exp,
               passes=a.passes, max_nodes=a.max_nodes, rounds=a.rounds)
    import quspect, subprocess
    qdir = Path(quspect.__file__).parent.parent
    commit = subprocess.run(["git", "-C", str(qdir), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    t0 = time.time()
    with ProcessPoolExecutor(a.jobs) as ex:
        recs = []
        for r in ex.map(run_case, [(c, str(suite.parent), cfg) for c in cases]):
            recs.append(r)
            print(json.dumps(r), flush=True)
    meta = {"cfg": cfg, "quspect": "quspect source checkout (QUSPECT_PATH)", "commit": commit,
            "wall": round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps({"meta": meta, "cases": recs}, indent=1))


if __name__ == "__main__":
    main()
