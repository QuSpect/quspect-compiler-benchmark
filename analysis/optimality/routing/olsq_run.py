"""Run OLSQ2 on every routing DAG exported in small_exact.jsonl (separate environment, time limit per case).

Usage (repository root):
    OLSQ_PYTHON=<python of the OLSQ2 environment> python analysis/optimality/routing/olsq_run.py \\
        --olsq <OLSQ2 checkout> --jobs 6 --timeout 600
Results go to results/olsq.jsonl, keyed by a hash of the DAG (computed once if LNS on / off select the same DAG).
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# interpreter of the environment in which OLSQ2 runs (z3-solver etc.); default: the current one
PY = os.environ.get("OLSQ_PYTHON", sys.executable)


def dag_key(d: dict) -> str:
    core = {k: d[k] for k in ("num_logical", "num_physical", "edges", "gates", "deps")}
    return hashlib.sha1(json.dumps(core, sort_keys=True).encode()).hexdigest()[:16]


def run(olsq: str, d: dict, timeout: int, mode: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "dag.json"
        p.write_text(json.dumps(d))
        t0 = time.time()
        try:
            out = subprocess.run(
                [str(PY), str(HERE / "olsq_one.py"), olsq, str(p), mode],
                cwd=tmp, capture_output=True, text=True, timeout=timeout,
            )
            status = "done" if out.returncode == 0 else "error"
            tail = out.stdout.strip().splitlines()[-1:] if out.stdout else []
            res = json.loads(tail[0]) if status == "done" and tail else {}
            counts = re.findall(r"result- additional SWAP count = (\d+)", out.stdout)
            if status == "done" and counts:
                res["swaps"] = int(counts[-1])
            err = out.stderr[-300:] if status == "error" else ""
        except subprocess.TimeoutExpired:
            status, res, err = "timeout", {}, ""
        best = [int(m.group(1)) for f in Path(tmp).glob("intermediate_result_swap_count_*.qasm")
                if (m := re.search(r"_(\d+)\.qasm$", f.name))]
        return {"status": status, "swaps": res.get("swaps"), "best_found": min(best) if best else None,
                "seconds": round(time.time() - t0, 1), "error": err}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--olsq", required=True)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--mode", default="transition")
    ap.add_argument("--max-gates", type=int, default=100, help="skip DAGs with more two-qubit nodes (not solvable within the limit)")
    ap.add_argument("--src", default=str(HERE / "results" / "small_exact.jsonl"))
    ap.add_argument("--out", default=str(HERE / "results" / "olsq.jsonl"))
    a = ap.parse_args()
    dags = {}
    for line in Path(a.src).read_text().splitlines():
        r = json.loads(line)
        for mode in ("on", "off"):
            d = r.get(f"{mode}_dag")
            if d and d["gates"] and r.get(f"{mode}_swaps", 0) > 0 and len(d["gates"]) <= a.max_gates:
                dags.setdefault(dag_key(d), d)
    out = Path(a.out)
    done = set()
    if out.exists():
        done = {json.loads(x)["key"] for x in out.read_text().splitlines()}
    todo = [(k, d) for k, d in dags.items() if k not in done]
    todo.sort(key=lambda kd: len(kd[1]["gates"]))
    print(len(dags), "dags,", len(todo), "to run", flush=True)

    def job(kd):
        k, d = kd
        r = run(a.olsq, d, a.timeout, a.mode)
        r.update(key=k, mode=a.mode, n_gates=len(d["gates"]), num_physical=d["num_physical"])
        return r

    with ThreadPoolExecutor(a.jobs) as ex, out.open("a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(r["key"], r["n_gates"], r["status"], r["swaps"], r["best_found"], r["seconds"], flush=True)


if __name__ == "__main__":
    main()
