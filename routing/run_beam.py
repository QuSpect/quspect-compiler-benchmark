"""Beam-search router driver: quspect SABRE layouts as starts -> beam_route (C++) -> rebuild + validate.

Usage (cwd = routing/, quspect importable):
  python run_beam.py --suite 72 --out beam_72.json                       # SimpleTES's 72 instances
  python run_beam.py --suite suite_117/suite_117.json --out beam_117.json
  ... --router quspect_beam_route.py    # native quspect router instead of the standalone prototype
`--suite 72` reads sabre_suite.json from the SimpleTES checkout (SIMPLETES_ROOT, see simpletes_paths.py);
the device topologies of suite_117 are read from the same checkout. Nothing from SimpleTES is bundled.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import simpletes_paths  # noqa: E402

GATE_RE = re.compile(r"^(\w+)(\(([^)]*)\))?\s+(.+);$")


def parse_qasm3(text: str):
    """-> (n_qubits, ops) with ops = [(name, params_str, (q,...))]."""
    n = 0
    ops = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(("OPENQASM", "include", "//", "bit")):
            continue
        m = re.fullmatch(r"qubit\[(\d+)\]\s+\w+;", s)
        if m:
            n = int(m.group(1))
            continue
        m = GATE_RE.match(s)
        if not m:
            raise ValueError(f"cannot parse: {s}")
        qs = tuple(int(x) for x in re.findall(r"\[(\d+)\]", m.group(4)))
        ops.append((m.group(1), m.group(3) or "", qs))
    return n, ops


def sabre_starts(qasm3: str, n_phys: int, edges, seed: int, k: int, trials: int):
    from quspect.ir import qasm2_loads
    from quspect.transpiler import CompilationTarget
    from quspect.transpiler._mapping import SABRE

    sys.path.insert(0, str(HERE))
    from run_qs_routing import qasm3_to_qasm2

    circ = qasm2_loads(qasm3_to_qasm2(qasm3))
    target = CompilationTarget.from_coupling_map(n_phys, edges)
    sabre = SABRE(target, dilation_layouts=1)
    plans = sabre._candidate_plans(circ, iter_num=4, seed=seed, layout_trials=trials,
                                   swap_trials=1, elide_permutations=False)
    plans.sort(key=lambda p: (p.num_swaps, p.depth))
    n = circ.num_qubits
    starts, seen = [], set()
    for p in plans:
        lay = tuple(p.initial_mapping[:n])
        if lay in seen:
            continue
        seen.add(lay)
        starts.append(list(lay))
        if len(starts) >= k:
            break
    return plans[0].num_swaps, starts


def run_case(args):
    case, suite_dir, cfg = args
    suite_dir = Path(suite_dir)
    qasm3 = (suite_dir / case["qasm3_path"]).read_text()
    topo = simpletes_paths.load_topology(suite_dir, case["topology_path"])
    n_phys = topo["num_qubits"]
    edges = [tuple(e) for e in topo["edges"]]
    adj = [set() for _ in range(n_phys)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    _, ops = parse_qasm3(qasm3)
    used = sorted({q for op in ops for q in op[2]})
    n = len(used)
    assert used == list(range(n)), f"non-contiguous qubits {used}"
    twoq = [i for i, op in enumerate(ops) if len(op[2]) == 2]
    t0 = time.perf_counter()
    sabre_best, starts = sabre_starts(qasm3, n_phys, edges, case["seed"], cfg["starts"], cfg["trials"])
    t_sabre = time.perf_counter() - t0
    assert all(len(st) == n for st in starts), (n, [len(st) for st in starts])
    rec = {"id": case["id"], "topology": Path(case["topology_path"]).stem, "sabre_swaps": sabre_best}
    if not twoq:
        rec.update(final_swaps=0, valid=True, t=round(t_sabre, 2))
        return rec
    lines = [f"{n} {n_phys}", str(len(edges))] + [f"{a} {b}" for a, b in edges]
    lines += [str(len(twoq))] + [f"{ops[i][2][0]} {ops[i][2][1]}" for i in twoq]
    lines += [str(len(starts))] + [" ".join(map(str, s)) for s in starts]
    t1 = time.perf_counter()
    router = cfg.get("router") or str(HERE / "beam_route")
    cmd = [sys.executable, router] if router.endswith(".py") else [router]
    out = subprocess.run(
        [*cmd, *map(str, cfg["argv"])],
        input="\n".join(lines) + "\n", capture_output=True, text=True, check=True,
    ).stdout.split("\n")
    t_beam = time.perf_counter() - t1
    swaps = int(out[0])
    l2p = list(map(int, out[1].split()))
    events = list(map(int, out[3].split()))
    # rebuild physical circuit: 1q gates go right before the next 2q gate on their qubit
    per_q_ops: list[list[int]] = [[] for _ in range(n)]
    for i, op in enumerate(ops):
        for q in op[2]:
            per_q_ops[q].append(i)
    cursor = [0] * n
    phys_ops = []
    cur = list(l2p)
    p2l = {p: q for q, p in enumerate(cur)}

    def flush_1q(q, upto):
        while cursor[q] < len(per_q_ops[q]) and per_q_ops[q][cursor[q]] != upto:
            i = per_q_ops[q][cursor[q]]
            assert len(ops[i][2]) == 1
            phys_ops.append((ops[i][0], ops[i][1], (cur[q],)))
            cursor[q] += 1

    for e in events:
        if e < 0:
            code = -e - 1
            a, b = divmod(code, n_phys)
            phys_ops.append(("swap", "", (a, b)))
            la, lb = p2l.get(a), p2l.get(b)
            p2l.pop(a, None)
            p2l.pop(b, None)
            if la is not None:
                cur[la] = b
                p2l[b] = la
            if lb is not None:
                cur[lb] = a
                p2l[a] = lb
        else:
            i = twoq[e]
            qa, qb = ops[i][2]
            flush_1q(qa, i)
            flush_1q(qb, i)
            phys_ops.append((ops[i][0], ops[i][1], (cur[qa], cur[qb])))
            cursor[qa] += 1
            cursor[qb] += 1
    for q in range(n):
        flush_1q(q, -1)
    ok, msg, counted = validate(n, ops, phys_ops, l2p, adj)
    if cfg.get("dump"):
        Path(cfg["dump"]).mkdir(parents=True, exist_ok=True)
        Path(cfg["dump"], case["id"] + ".json").write_text(json.dumps(
            {"n_log": n, "n_phys": n_phys, "edges": edges, "initial_layout": l2p,
             "logical_ops": ops, "physical_ops": phys_ops}))
    rec.update(final_swaps=swaps, counted=counted, valid=ok, msg=msg,
               t_sabre=round(t_sabre, 2), t_beam=round(t_beam, 2))
    return rec


def validate(n, ops, phys_ops, l2p, adj):
    """Independent replay: every 2q op on an edge; per-logical-qubit op sequences equal."""
    want = [[] for _ in range(n)]
    for name, par, qs in ops:
        for q in qs:
            want[q].append((name, par, qs))
    got = [[] for _ in range(n)]
    p2l = {p: q for q, p in enumerate(l2p)}
    if len(p2l) != n:
        return False, "initial layout not injective", 0
    swaps = 0
    for name, par, ps in phys_ops:
        if len(ps) == 2 and ps[1] not in adj[ps[0]]:
            return False, f"{name} on non-edge {ps}", swaps
        if name == "swap":
            swaps += 1
            a, b = ps
            la, lb = p2l.pop(a, None), p2l.pop(b, None)
            if la is not None:
                p2l[b] = la
            if lb is not None:
                p2l[a] = lb
            continue
        ls = tuple(p2l.get(p) for p in ps)
        if None in ls:
            return False, f"{name} on empty qubit", swaps
        for q in ls:
            got[q].append((name, par, ls))
    for q in range(n):
        if got[q] != want[q]:
            return False, f"sequence mismatch on q{q}", swaps
    return True, "ok", swaps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True,
                    help="suite json, or `72` for sabre_suite.json of the SimpleTES checkout (SIMPLETES_ROOT)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--only", default="")
    ap.add_argument("--starts", type=int, default=4)
    ap.add_argument("--dump", default="")
    ap.add_argument("--trials", type=int, default=20)
    ap.add_argument("--router", default="",
                    help="router program (default: ./beam_route; a name ending in .py is run with the current "
                         "interpreter, e.g. quspect_beam_route.py)")
    ap.add_argument("--argv", default="128 0 8 0.7 0.5 3.0 2 1",
                    help="beam cand_cap ext_depth gamma w alpha iters seed")
    a = ap.parse_args()
    suite = simpletes_paths.benchmarks_dir() / "sabre_suite.json" if a.suite == "72" else Path(a.suite)
    cases = json.loads(suite.read_text())["cases"]
    if a.only:
        cases = [c for c in cases if re.search(a.only, c["id"])]
    for rel in sorted({c["topology_path"] for c in cases}):  # fail early if the SimpleTES checkout is missing
        simpletes_paths.load_topology(suite.parent, rel)
    cfg = {"dump": a.dump, "starts": a.starts, "trials": a.trials, "argv": a.argv.split(), "router": a.router}
    t0 = time.time()
    recs = []
    with ProcessPoolExecutor(a.jobs) as ex:
        for r in ex.map(run_case, [(c, str(suite.parent), cfg) for c in cases]):
            recs.append(r)
            print(json.dumps(r), flush=True)
    Path(a.out).write_text(json.dumps({"cfg": cfg, "wall": round(time.time() - t0, 1), "cases": recs}, indent=1))


if __name__ == "__main__":
    main()
