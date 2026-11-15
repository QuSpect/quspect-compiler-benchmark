"""Sensitivity self-test of the verification flow: inject small errors into compiled outputs that were verified as
equivalent and confirm that the checks detect them.

Mutations (each applied once per base case, at a position chosen with a fixed random seed):

* ``drop_2q``: delete one two-qubit gate;
* ``drop_1q``: delete one non-diagonal single-qubit gate (h / x / y / sx);
* ``rz_eps``: add 1e-3 to the angle of one rz; ``rz_eps5``: add 1e-5;
* ``swap_final``: exchange the final positions of two logical qubits in final_layout (a wrong output permutation).

Usage (QCEC environment, repository root)::

    python analysis/verification/mutation_test.py \\
        analysis/verification/previous/outputs/cz-full/adder_32__line_32__s0.json.gz ... \\
        --out analysis/verification/previous/results/mutation.jsonl --timeout 600

The mutated cases are written to ``analysis/verification/previous/outputs/mut-<kind>/`` (not part of the package)
and passed to qcec_verify.py. Expected: all ``not_equivalent`` (or at least not equivalent / probably_equivalent).
"""

from __future__ import annotations

import argparse
import gzip
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import qcec_verify  # noqa: E402

TWO_Q = re.compile(r"^(cz|cx|ecr|swap) ")
ONE_Q = re.compile(r"^(h|x|y|sx) q\[")
RZ = re.compile(r"^rz\(([^)]*)\) (q\[\d+\]);$")


def mutate(case: dict, kind: str, rng: random.Random) -> dict | None:
    lines = case["compiled_qasm"].splitlines()
    case = dict(case)
    if kind == "drop_2q":
        idx = [i for i, ln in enumerate(lines) if TWO_Q.match(ln)]
    elif kind == "drop_1q":
        idx = [i for i, ln in enumerate(lines) if ONE_Q.match(ln)]
    elif kind in ("rz_eps", "rz_eps5"):
        idx = [i for i, ln in enumerate(lines) if RZ.match(ln)]
    elif kind == "swap_final":
        fl = list(case["final_layout"])
        if len(fl) < 2:
            return None
        a, b = rng.sample(range(len(fl)), 2)
        fl[a], fl[b] = fl[b], fl[a]
        case["final_layout"] = fl
        case["mutation"] = f"swap_final logical {a}<->{b}"
        return case
    else:
        raise ValueError(kind)
    if not idx:
        return None
    i = rng.choice(idx)
    if kind in ("rz_eps", "rz_eps5"):
        m = RZ.match(lines[i])
        eps = "0.001" if kind == "rz_eps" else "0.00001"
        lines[i] = f"rz({m.group(1)}+{eps}) {m.group(2)};"
    else:
        lines.pop(i)
    case["compiled_qasm"] = "\n".join(lines) + "\n"
    case["mutation"] = f"{kind} line {i}"
    return case


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("cases", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--timeout", type=float, default=600)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--nthreads", type=int, default=3)
    p.add_argument("--kinds", default="drop_2q,drop_1q,rz_eps,rz_eps5,swap_final")
    args = p.parse_args()

    dirs = []
    for kind in args.kinds.split(","):
        d = HERE / "previous" / "outputs" / f"mut-{kind}"
        d.mkdir(parents=True, exist_ok=True)
        dirs.append(str(d))
        for path in args.cases:
            rng = random.Random(f"{kind}/{Path(path).name}")
            case = qcec_verify.load_case(Path(path))
            mut = mutate(case, kind, rng)
            if mut is None:
                continue
            with gzip.open(d / Path(path).name, "wt", encoding="utf-8") as fh:
                json.dump(mut, fh)
    qcec_verify.main([*dirs, "--out", args.out, "--timeout", str(args.timeout),
                      "--workers", str(args.workers), "--nthreads", str(args.nthreads)])


if __name__ == "__main__":
    main()
