"""Compute depths and lower bounds of the saved output circuits; writes bounds.csv (summarize.py makes the tables).

Per case:
- quspect_O3: final output (default pipeline).
- quspect_O3_presched: input of the schedule_for_depth call that produced the final output (same gates, order before scheduling).
  Its commutation class is the search space of the scheduler; the bounds are computed on it (gate level / block level).
- quspect_O3_nosched: output with scheduling switched off in the whole pipeline (replaced by the identity at run time).
- qiskit_O3: Qiskit O3 output (with its own bounds).
"""

from __future__ import annotations

import csv
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

from qiskit import QuantumCircuit

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import lower_bound as L  # noqa: E402

VARIANTS = ["quspect_O3", "quspect_O3_presched", "quspect_O3_nosched", "qiskit_O3"]


def load(variant: str, case: str):
    p = HERE / "qasm" / variant / f"{case}.qasm.gz"
    if not p.exists():
        return None
    with gzip.open(p, "rt") as f:
        return L.from_qiskit(QuantumCircuit.from_qasm_str(f.read()))


def main() -> None:
    rows = [json.loads(x) for x in (HERE / "rows.jsonl").read_text().splitlines()]
    rows = list({r["case"]: r for r in rows if r["status"] == "ok"}.values())
    out = []
    for r in rows:
        rec = {k: r[k] for k in ("suite", "circuit", "topology", "kind", "n_logical", "case")}
        rec["input_prescheduled"] = r.get("input_prescheduled")
        for v in VARIANTS:
            g = load(v, r["case"])
            if g is None:
                continue
            b = L.bounds(g)
            rec[f"{v}.n_2q"] = sum(1 for x in g if len(x[1]) == 2)
            rec[f"{v}.n_gates"] = len(g)
            for k, val in b.items():
                rec[f"{v}.{k}"] = val
        out.append(rec)
    keys = sorted({k for r in out for k in r}, key=lambda k: (k.count("."), k))
    with (HERE / "bounds.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} cases written to bounds.csv")


if __name__ == "__main__":
    main()
