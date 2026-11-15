"""Control run (supplementary; not part of the main-run design): the main-run circuits of quspect
v0.6.0 and of the final compiler run back to back under the same calibration.

Three versions per scenario: ``quspect_O3`` (final compiler, from
``20261108_final-main/compiled.json``), ``quspect_v060`` (the v0.6.0 circuits, from
``v0.6.0/compiled.json``) and ``qiskit_O3`` (anchor; same circuits as in both runs). The design is
that of ``hardware.run_hw``: 3 repetitions per coupling graph, each with 3 circuits x 3 versions back
to back, rotating version order, the two coupling graphs alternating from one repetition to the
next, 4000 shots. On the chain the two quspect versions of BV-10 are byte-identical, which serves as
a self-check of repeated measurement.

Writes ``compiled.json`` in this directory (or ``--out``).

Usage (from the package root)::

    PYTHONPATH=. python hardware/results/20261108_final-main-control/prepare_control.py [--out FILE]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "compiled.json", help="output file")
    args = ap.parse_args()
    new = json.loads((R / "20261108_final-main/compiled.json").read_text())
    old = json.loads((R / "v0.6.0/compiled.json").read_text())
    ents = []
    for e in new["entries"]:
        if e["compiler"] in ("quspect_O3", "qiskit_O3"):
            ents.append(e)
    for e in old["entries"]:
        if e["compiler"] == "quspect_O3":
            ents.append({**e, "compiler": "quspect_v060", "source": "v0.6.0/compiled.json (unchanged)"})
    doc = {"versions": new["versions"], "v060_versions": old["versions"],
           "compilers": ["quspect_O3", "quspect_v060", "qiskit_O3"], "devices": new["devices"],
           "workloads": new["workloads"], "entries": ents}
    args.out.write_text(json.dumps(doc, indent=1))
    print(len(ents))


if __name__ == "__main__":
    main()
