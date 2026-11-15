"""Convert the outputs with numerical instantiation, saved during the bit-identity comparison (side files
``*.numeric.jsonl.gz`` of the digests), into inputs of qcec_verify.py
(``analysis/verification/final/numeric/outputs/numeric-<suite>/*.json.gz``) for an independent check.

These are all quspect_O3 outputs of the final compiler (be4ecda, reference tree) whose ``stats.selected`` contains
``numeric`` (numeric3q: instantiation of a whole three-qubit circuit; numeric-blocks/...: instantiation of
three-qubit blocks after routing).

Usage (repository root, QCEC environment)::

    python analysis/verification/numeric_cases.py compilation/results/20261108-010401_final-ablation-bitident
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

from qiskit import QuantumCircuit, qasm2

HERE = Path(__file__).resolve().parent


def main() -> None:
    src = Path(sys.argv[1])
    for f in sorted(src.glob("dig_*_O3_ref.json.numeric.jsonl.gz")):
        suite = f.name.removeprefix("dig_").split("_O3_")[0]
        out = HERE / "final" / "numeric" / "outputs" / f"numeric-{suite}"
        out.mkdir(parents=True, exist_ok=True)
        rows = []
        for line in gzip.open(f, "rt"):
            r = json.loads(line)
            comp = QuantumCircuit.from_qasm_str(r["compiled_qasm"])
            full = QuantumCircuit(r["n_physical"])
            full.compose(comp, qubits=list(range(comp.num_qubits)), inplace=True)
            n2 = sum(1 for i in full.data if i.operation.num_qubits == 2)
            key = f"{r['circuit']}__{r['topology']}__s{r['seed']}"
            payload = {
                "key": key, "circuit": r["circuit"], "family": "", "topology": r["topology"],
                "edges": r["edges"], "n_logical": r["n_logical"], "n_physical": r["n_physical"],
                "seed": r["seed"], "logical_qasm": r["logical_qasm"],
                "compiled_qasm": qasm2.dumps(full), "global_phase": 0.0,
                "initial_layout": r["initial_layout"], "final_layout": r["final_layout"],
                "metrics": {"n_2q": n2}, "selected": r["selected"],
            }
            with gzip.open(out / f"{key}.json.gz", "wt") as fh:
                json.dump(payload, fh)
            rows.append(f"{key},{r['circuit']},{r['topology']},{r['n_logical']},"
                        f"{r['n_physical']},{r['seed']},dumped,{n2},{r['selected']}")
        (out / "manifest.csv").write_text(
            "key,circuit,topology,n_logical,n_physical,seed,status,n_2q,selected\n"
            + "\n".join(rows) + "\n")
        print(suite, len(rows))


if __name__ == "__main__":
    main()
