"""Derive the calibration-based values used by the analysis from the calibration snapshots that
the submission scripts store in the run files, and write them to ``<run_dir>/derived_calibration.json``.

The calibration snapshots of the published runs are NOT part of this package; only the derived
values are shipped (one ``derived_calibration.json`` per run directory, and
``hardware/derived_calibration.json`` with the device averages).  They cannot be recomputed from
the published files.  This script documents how they were computed and can be used for your own
runs, whose run files contain the snapshots (``calibration_at_submit`` written by
``hardware.run_hw``; ``calibration_start`` / ``calibration_end_of_submission`` /
``calibration_after_collect`` written by ``submit_ext.py``).

Derived values:

- main-type runs, per job: ``esp`` (:func:`hardware.analyze.esp`) and ``p_rc``
  (:func:`hardware.analyze.readout_corrected`), with the snapshot taken at the submission of the
  job's round;
- extended runs, per circuit whose success set is a single bit string: ``esp``, averaged over the
  snapshots at the start of each round;
- ``calibration_summary``: number of snapshots and how many distinct calibration updates and
  distinct sets of calibration metrics they contain (i.e. whether the calibration data changed
  during the run).

Usage (from the package root)::

    python -m hardware.derive_calibration <run_dir>
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import numpy as np

from hardware.analyze import bit_order, esp, norm_counts, readout_corrected

FILE_NAME = "derived_calibration.json"
NOTE = ("Values derived from calibration snapshots of the device that are not published. Only the results are "
        "provided; they cannot be recomputed from the files of this package.")
METRIC_KEYS = ("measure_f0", "measure_f1", "t1", "t2", "t2_star", "xeb_fidelity")


def load(run_dir: Path) -> dict | None:
    """The shipped derived values of a run directory, or None if the file does not exist."""
    path = Path(run_dir) / FILE_NAME
    return json.loads(path.read_text()) if path.exists() else None


def fingerprint(props: dict) -> tuple:
    q = tuple((m["id"], *(round(m[k], 12) for k in METRIC_KEYS)) for m in props["qubit_metrics"])
    c = tuple((tuple(m["qubits"]), round(m["cz_fidelity"], 12)) for m in props["coupler_metrics"] if "cz_fidelity" in m)
    return (q, c)


def calibration_summary(snaps: list[tuple[str, dict]]) -> dict:
    """``snaps``: (backend name, snapshot) pairs."""
    lu, fs = collections.defaultdict(set), collections.defaultdict(set)
    for dev, c in snaps:
        lu[dev].add(c["properties"].get("last_update"))
        fs[dev].add(fingerprint(c["properties"]))
    return {"n_snapshots": len(snaps),
            "distinct_calibration_updates_per_device": {d: len(v) for d, v in sorted(lu.items())},
            "distinct_calibration_updates": len(set().union(*lu.values())),
            "distinct_metric_sets_per_device": {d: len(v) for d, v in sorted(fs.items())}}


def derive_main(run_dir: Path) -> dict:
    comp = json.loads((run_dir / "compiled.json").read_text())
    ent = {(e["device"], e["workload"], e["compiler"]): e for e in comp["entries"]}
    runs = [json.loads(p.read_text()) for p in sorted(run_dir.glob("run_*_rep*.json"))]
    order = bit_order(runs)
    jobs, snaps = [], []
    for run in runs:
        cal = run["calibration_at_submit"]
        snaps.append((run["device"], cal))
        qm = {q["id"]: q for q in cal["properties"]["qubit_metrics"]}
        for j in run["jobs"]:
            if j.get("status") != "completed" or j["label"] == "probe_bitorder":
                continue
            wl, c = j["label"].split("|")
            e = ent[(run["device"], wl, c)]
            counts = norm_counts(j["counts"], order)
            jobs.append({"device": run["device"], "rep": run["rep"], "label": j["label"], "job_id": j["job_id"],
                         "p_rc": readout_corrected(counts, e["target"], e["final_layout"][: e["n_logical"]], qm),
                         "esp": esp(e, cal)})
    return {"note": NOTE, "calibration_summary": calibration_summary(snaps), "jobs": jobs}


def derive_extended(run_dir: Path) -> dict:
    doc = json.loads((run_dir / "compiled.json").read_text())
    wls = {w["key"]: w for w in doc["workloads"]}
    runs = [json.loads(p.read_text()) for p in sorted(run_dir.glob("run_r*.json"))]
    snaps, start = [], {}
    for run in runs:
        for k in ("calibration_start", "calibration_end_of_submission", "calibration_after_collect"):
            snaps += list(run.get(k, {}).items())
        start[f"{run['round']}{run.get('tag', '')}"] = run["calibration_start"]
    used = {j["circuit_id"] for run in runs for j in run["jobs"]}
    circ = {}
    for cid, e in doc["circuits"].items():
        w = wls[e["workload"]]
        if cid not in used or len(w["success_set"]) != 1:
            continue
        vals = [esp({**e, "target": w["success_set"][0]}, cs[e["device"]]) for _, cs in sorted(start.items())]
        circ[cid] = {"esp": float(np.mean(vals)), "esp_distinct_values": len({round(v, 12) for v in vals})}
    return {"note": NOTE, "calibration_summary": calibration_summary(snaps), "circuits": circ}


def main() -> None:
    run_dir = Path(sys.argv[1]).resolve()
    runs = sorted(run_dir.glob("run_*.json"))
    if not runs:
        raise SystemExit(f"no run files in {run_dir}")
    first = json.loads(runs[0].read_text())
    if not any(k.startswith("calibration") for k in first):
        raise SystemExit("the run files contain no calibration snapshots (they are not published for the archived "
                         f"runs); the shipped {FILE_NAME} cannot be regenerated")
    out = derive_main(run_dir) if "calibration_at_submit" in first else derive_extended(run_dir)
    (run_dir / FILE_NAME).write_text(json.dumps(out, indent=1))
    print("wrote", run_dir / FILE_NAME, out["calibration_summary"])


if __name__ == "__main__":
    main()
