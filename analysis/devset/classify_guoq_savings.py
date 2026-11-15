"""Share of GUOQ's savings that lie inside CNOT-phase regions of the routed circuit.

GUOQ was run on the development set after Qiskit O3 (compiler ``qiskit_O3_guoq``, seed 0, coupling
preserved). For every case in which it used fewer two-qubit gates than the previous version of quspect O3,
the gap is

    gap = previous version - GUOQ        (per-case medians over the successful seeds).

The part of the gap attributed to CNOT-phase regions is the part that resynthesis of CNOT-phase regions of
the routed circuit recovers, measured with the compiler state "+ region resynthesis" (the previous version
plus that one pass; see ``stacked_components.py``):

    inside = min(gap, previous version - with region resynthesis)   if the latter is positive, else 0.

The script reports sum(inside) / sum(gap) over these cases.

The GUOQ run was split into three jobs by circuit size: logical qubits >= 8 from ``devset-guoq``, 5-7 from
``devset-guoq-small``, 3-4 from ``devset-guoq-tiny``. (The first job was stopped after it had covered the
circuits with >= 8 qubits; its few rows for smaller circuits are not used.)

Usage (from the repository root)::

    python -m analysis.devset.classify_guoq_savings   # writes analysis/devset/classify_guoq_savings.json
"""

from __future__ import annotations

import json

import pandas as pd

from analysis.devset._common import OUT, case_medians, load, result_dir

GUOQ_PARTS = {  # tag -> (min, max) logical qubits taken from this job
    "devset-guoq": (8, 10**9),
    "devset-guoq-small": (5, 7),
    "devset-guoq-tiny": (0, 4),
}


def main() -> None:
    parts = []
    for tag, (lo, hi) in GUOQ_PARTS.items():
        df = load(tag)
        parts.append(df[(df["n_logical"] >= lo) & (df["n_logical"] <= hi)])
    guoq = case_medians(pd.concat(parts), "qiskit_O3_guoq")
    previous = case_medians(load("devset-previous"), "quspect_O3")
    region = case_medians(load("devset-stacked-a"), "quspect_O3")
    t = pd.concat({"previous": previous, "region": region, "guoq": guoq}, axis=1).dropna()
    t = t[t["previous"] > t["guoq"]].copy()
    t["gap"] = t["previous"] - t["guoq"]
    recovered = t["previous"] - t["region"]
    t["inside"] = recovered.clip(upper=t["gap"]).where(recovered > 0, 0.0)
    gap, inside = float(t["gap"].sum()), float(t["inside"].sum())
    out = {
        "suite": "devset",
        "result_dirs": {
            "previous version": result_dir("devset-previous").name,
            "+ region resynthesis": result_dir("devset-stacked-a").name,
            "qiskit_O3_guoq": [result_dir(tag).name for tag in GUOQ_PARTS],
        },
        "cases_with_guoq_data": int(len(guoq)),
        "cases_guoq_better": int(len(t)),
        "gap_gates": gap,
        "inside_cnot_phase_regions": {
            "cases": int((t["inside"] > 0).sum()),
            "gates": inside,
            "share": inside / gap,
        },
        "rows": [
            {
                "circuit": c,
                "topology": topo,
                "previous": float(r["previous"]),
                "with_region_resynthesis": float(r["region"]),
                "guoq": float(r["guoq"]),
                "gap": float(r["gap"]),
                "inside": float(r["inside"]),
            }
            for (c, topo), r in t.iterrows()
        ],
    }
    (OUT / "classify_guoq_savings.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
