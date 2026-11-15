"""Stacked components on the development set: two-qubit count relative to Qiskit O3.

Four compiler states were run on the development set (``devset``, 157 circuits x 5 topologies = 785 cases,
CZ gate set, seeds 0-2): the previous version, and the three groups of components of the final version
enabled cumulatively. For each state the script reports the geometric mean over the cases of

    median over seeds of the quspect O3 two-qubit count / median over seeds of the Qiskit O3 two-qubit count

(cases in which both compilers succeeded and the Qiskit count is positive). Qiskit O3 was run once, in the
same job as the previous version. The increments are measured on a moving baseline; they are not
independent attributions of the components.

Usage (from the repository root)::

    python -m analysis.devset.stacked_components     # writes analysis/devset/stacked_components.{json,md}
"""

from __future__ import annotations

import json

import pandas as pd

from analysis.devset._common import OUT, case_medians, gmean, load, result_dir

# row name -> tag of the result directory with ``quspect_O3`` in that state
ROWS = {
    "previous version": "devset-previous",
    "+ region resynthesis": "devset-stacked-a",
    "+ larger regions with candidate ranking and second start": "devset-stacked-b",
    "+ instantiation with the plain-SABRE family and recompilation": "devset-stacked-c",
}
REFERENCE = ("devset-previous", "qiskit_O3")


def main() -> None:
    ref = case_medians(load(REFERENCE[0]), REFERENCE[1])
    rows = []
    for name, tag in ROWS.items():
        qs = case_medians(load(tag), "quspect_O3")
        both = pd.concat({"quspect": qs, "qiskit": ref}, axis=1).dropna()
        both = both[both["qiskit"] > 0]
        rows.append(
            {
                "components": name,
                "result_dir": result_dir(tag).name,
                "cases": int(len(both)),
                "two_qubit_ratio_to_qiskit_O3": gmean(both["quspect"] / both["qiskit"]),
            }
        )
    out = {
        "suite": "devset",
        "reference": {"compiler": REFERENCE[1], "result_dir": result_dir(REFERENCE[0]).name},
        "aggregation": "geometric mean over cases of the ratio of per-case medians over seeds",
        "rows": rows,
    }
    (OUT / "stacked_components.json").write_text(json.dumps(out, indent=1) + "\n")
    md = [
        "| components | cases | two-qubit count / Qiskit O3 |",
        "|---|---:|---:|",
        *(
            f"| {r['components']} | {r['cases']} | {r['two_qubit_ratio_to_qiskit_O3']:.3f} |"
            for r in rows
        ),
    ]
    (OUT / "stacked_components.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
