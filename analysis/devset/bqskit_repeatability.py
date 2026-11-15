"""Repeatability of BQSKit O2 under a fixed seed.

Two BQSKit jobs on the development set (``devset-bqskit`` and ``devset-bqskit-small``; both were stopped
early because they were slow) repeated runs that already existed for the same circuits in the extended runs
of Standard-42 and of the synthetic suite (``previous-qasm-cz-ext``, ``previous-full-ext``): same BQSKit
version (1.2.1), same adapter, same circuit, topology and seed, CZ gate set. The script joins the successful
runs of both sides on (circuit, topology, seed) and counts the pairs whose two-qubit counts differ.

Usage (from the repository root)::

    python -m analysis.devset.bqskit_repeatability   # writes analysis/devset/bqskit_repeatability.json
"""

from __future__ import annotations

import json

import pandas as pd

from analysis.devset._common import OUT, load, result_dir

REPEATED = ("devset-bqskit", "devset-bqskit-small")
EARLIER = ("previous-qasm-cz-ext", "previous-full-ext")
KEY = ["circuit", "topology", "seed"]


def _ok(tags: tuple[str, ...]) -> pd.DataFrame:
    df = pd.concat([load(t) for t in tags])
    return df[(df["compiler"] == "bqskit_O2") & (df["status"] == "ok")][[*KEY, "n_2q"]]


def main() -> None:
    m = _ok(REPEATED).merge(_ok(EARLIER), on=KEY, suffixes=("_repeat", "_earlier"), validate="1:1")
    diff = m[m["n_2q_repeat"] != m["n_2q_earlier"]]
    out = {
        "result_dirs": {
            "repeated": [result_dir(t).name for t in REPEATED],
            "earlier": [result_dir(t).name for t in EARLIER],
        },
        "repeated_runs": int(len(m)),
        "different_two_qubit_count": int(len(diff)),
        "repeat_lower": int((diff["n_2q_repeat"] < diff["n_2q_earlier"]).sum()),
        "repeat_higher": int((diff["n_2q_repeat"] > diff["n_2q_earlier"]).sum()),
        "rows": [
            {
                "circuit": r.circuit,
                "topology": r.topology,
                "seed": int(r.seed),
                "n_2q_repeat": int(r.n_2q_repeat),
                "n_2q_earlier": int(r.n_2q_earlier),
            }
            for r in diff.sort_values(KEY).itertuples()
        ],
    }
    (OUT / "bqskit_repeatability.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
