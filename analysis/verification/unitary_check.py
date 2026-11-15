"""Dense unitary check of the outputs with numerical instantiation (independent of QCEC's decision diagrams).

For cases with at most ``--max-qubits`` qubits after compaction, the full matrices of the ideal circuit (logical
circuit + final permutation, built as in qcec_verify.build_circuits) and of the compiled output are computed with
qiskit's ``Operator``; only the columns with the work qubits in |0> are kept. After global-phase alignment the
script reports the largest elementwise deviation ``max_abs`` and ``1 - |tr(U^dag V)| / d``. The criterion is the
one of the compiler's own verification (elementwise <= 1e-9); the actual size of the deviation is recorded.

Usage (QCEC environment)::

    python analysis/verification/unitary_check.py analysis/verification/final/numeric/outputs/numeric-* \\
        --out analysis/verification/final/numeric/results/unitary.jsonl
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qcec_verify import build_circuits, load_case  # noqa: E402


def check(path: Path, max_qubits: int) -> dict:
    from qiskit.quantum_info import Operator

    case = load_case(path)
    ideal, comp, n = build_circuits(case)
    m = ideal.num_qubits
    row = {"id": f"{path.parent.name}/{case['key']}", "n_active": m, "n_work": m - n,
           "selected": case.get("selected", "")}
    if m > max_qubits:
        row["status"] = "skipped"
        return row
    u = Operator(ideal).data
    v = Operator(comp).data
    # columns with the work qubits (compact index >= n, qiskit little-endian) in 0
    cols = [c for c in range(2**m) if c >> n == 0]
    u, v = u[:, cols], v[:, cols]
    ip = np.vdot(u, v)  # tr(U^dag V) on the selected columns
    phase = ip / abs(ip)
    diff = np.abs(v - phase * u)
    row["max_abs"] = float(diff.max())
    row["one_minus_trace"] = float(1 - abs(ip) / len(cols))
    row["status"] = "equal_1e-9" if row["max_abs"] <= 1e-9 else "DIFFER"
    return row


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("dirs", nargs="+")
    p.add_argument("--out", required=True)
    p.add_argument("--max-qubits", type=int, default=12)
    a = p.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():  # resume: skip existing results
        done = {json.loads(x)["id"] for x in out.read_text().splitlines() if x.strip()}
    with out.open("a") as fh:
        for d in a.dirs:
            for f in sorted(Path(d).glob("*.json.gz")):
                if f"{Path(d).name}/{f.name.removesuffix('.json.gz')}" in done:
                    continue
                r = check(f, a.max_qubits)
                fh.write(json.dumps(r) + "\n")
                fh.flush()
                if r["status"] == "DIFFER":
                    print("DIFFER", r)
    print("done")


if __name__ == "__main__":
    main()
