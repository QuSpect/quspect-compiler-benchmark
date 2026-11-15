"""Candidate details of quspect O3 (n <= 20): best two-qubit count after full evaluation of the Kendall-tau layered
candidates (layers/..., including their LNS refinements) and of the SABRE-family candidates."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instances import HERE, instances  # noqa: E402


def work(a):
    n, s, p = a
    from compilation.config import BASIS_GATES
    from quspect.ir import qasm2_loads
    from quspect.transpiler import CompilationTarget, transpile

    t = CompilationTarget.from_coupling_map(
        n, [(i, i + 1) for i in range(n - 1)], native_gates=set(BASIS_GATES)
    )
    r = transpile(qasm2_loads(Path(p).read_text()), t, optimization_level=3, seed=0)
    return {
        "n": n,
        "seed": s,
        "n_2q": r.stats.two_qubit_gates,
        "selected": r.stats.selected,
        "candidate_scores": r.stats.candidate_scores,
    }


if __name__ == "__main__":
    tasks = [(n, s, str(p)) for n, s, p in instances() if n <= 20]
    with Pool(4) as pool, (HERE / "results" / "quspect_candidates.jsonl").open("w") as f:
        for row in pool.imap(work, tasks):
            f.write(json.dumps(row) + "\n")
