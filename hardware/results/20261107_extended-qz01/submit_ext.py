"""Extended study: submit all de-duplicated hardware circuits of a ``compiled.json`` to the QZ01 chip
through the provider's cloud service (chain and grid interleaved).

The same script serves the extended study (this directory) and its re-run with the final circuits
(``hardware/results/20261108_final-extended-subset``): the run directory is an optional argument,
and when its ``compiled.json`` has a ``scenarios`` list only those (coupling graph, workload input)
scenarios are scheduled.

Design (same as the main hardware run):

- all versions of a scenario (coupling graph x workload input; 3 compilers x de-duplicated seeds)
  are submitted back to back;
- the schedule is repeated for ``--rounds`` rounds; round r rotates the compiler order by r-1
  positions, and even rounds reverse the scenario order;
- the two coupling graphs are interleaved: the scenario sequence is (chain, scenario 1),
  (grid, scenario 1), (chain, scenario 2), ..., restricted to ``scenarios`` when that key is present;
- every job has 4000 shots and ``transpile=False``; the service applies no layout, routing or
  optimisation;
- round 1 starts with one bit-order probe;
- before submission the payload that is actually sent is built with the provider SDK's own
  serialisation, decoded into a Qiskit circuit and simulated; its ideal distribution must be within
  TVD < 1e-6 of the logical circuit's and its CZ / su2 / rz counts must equal those of the hardware
  circuit (``wire_check.json``);
- a calibration snapshot of both backends is taken at the start and at the end of every round;
- after every ``CHUNK`` jobs (at a scenario boundary) the results are collected before submission
  continues.

Usage (from the package root)::

    PYTHONPATH=<quspect v0.6.0 checkout>:.:<provider SDK 0.4.2 directory> python \\
        hardware/results/20261107_extended-qz01/submit_ext.py [run_dir] [--dry-run] [--rounds 3]
    ... submit_ext.py [run_dir] --collect      # only collect the results of jobs already submitted

    # re-run of the extended study with the final circuits (16 scenarios, 6 rounds)
    ... submit_ext.py hardware/results/20261108_final-extended-subset [--dry-run] --rounds-list 1,2,3,4,5,6

``run_dir`` defaults to the directory of this script. The hardware circuits are the QASM texts stored
in ``compiled.json``; they do not depend on the quspect version that is imported for submission.
``--dry-run`` stops before any job is submitted, but the pre-submission check still queries the
service for the backend configuration.

The API key is read from the environment variable ``HW_API_KEY`` and is only handed to the provider;
it is neither printed nor written to any file.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import time
from pathlib import Path

from qiskit import QuantumCircuit, qasm2

from hardware.lq_convert import ideal_distribution, to_quspect
from hardware.lqenv import provider, software_versions
from hardware.prepare import tvd
from hardware.run_hw import PROBE_LABEL, probe_circuit, wire_to_qiskit

HERE = Path(__file__).resolve().parent
RUN_DIR = HERE  # directory with compiled.json and the run_r<k>.json files; set from the command line in main()
DEVICES = ("QZ01-repetition_code", "QZ01-surface_code")
COMPILERS = ("quspect_O3", "qiskit_O3", "tket_O2")


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def schedule(doc: dict, rnd: int) -> list[str]:
    wkeys = [w["key"] for w in doc["workloads"]]
    scen = [(dev, wk) for wk in wkeys for dev in DEVICES]
    if "scenarios" in doc:  # re-run of a subset of the scenarios
        keep = {tuple(x) for x in doc["scenarios"]}
        scen = [s for s in scen if s in keep]
    if rnd % 2 == 0:
        scen = scen[::-1]
    k = (rnd - 1) % len(COMPILERS)
    order = COMPILERS[k:] + COMPILERS[:k]
    out = []
    for dev, wk in scen:
        for c in order:
            ids = [cid for cid, v in doc["circuits"].items()
                   if v["device"] == dev and v["workload"] == wk and v["compiler"] == c]
            out += sorted(ids, key=lambda cid: min(doc["circuits"][cid]["seeds"]))
    return out


def calib(backend) -> dict:
    cfg = backend.config
    props = cfg.get("properties") or {}
    return {"taken_at": now(), "last_update": props.get("last_update"), "properties": props,
            "status": cfg.get("status")}


def fresh_backends(p):
    return {d: p.get_backend(d) for d in DEVICES}


def wire_check(doc: dict, backends) -> list[dict]:
    from quspect.ir.qsal import dumps as qsal_dumps

    wls = {w["key"]: w for w in doc["workloads"]}
    out = []
    for dev in DEVICES:
        ids = [cid for cid, v in doc["circuits"].items() if v["device"] == dev]
        be = backends[dev]
        circs = [to_quspect(QuantumCircuit.from_qasm_str(doc["circuits"][cid]["qasm_hw"])) for cid in ids]
        lq = [be._translator.translate(qsal_dumps(c)) for c in circs]
        secs = []
        for i in range(0, len(lq), 32):  # stay well below the batch size limit of the service; only used to build payloads, nothing is submitted
            secs += be._lq_backend._circuit_batch_payload(lq[i:i + 32], 4000, {})["command"]["circuits"]
        for cid, sec in zip(ids, secs, strict=True):
            e = doc["circuits"][cid]
            names = [i["name"] for i in sec["instructions"]]
            cnt = {n: names.count(n) for n in sorted(set(names))}
            d = tvd(ideal_distribution(wire_to_qiskit(sec)), wls[e["workload"]]["ideal"])
            nat = e["native"]
            gates_ok = (cnt.get("cz", 0) == nat["n_cz"] and cnt.get("su2", 0) == nat["n_su2"]
                        and cnt.get("rz", 0) == nat["n_rz_virtual"])
            assert d < 1e-6 and gates_ok and "initial_layout" not in sec, (cid, d, cnt, nat)
            out.append({"circuit_id": cid, "wire_counts": cnt, "wire_vs_logical_tvd": d,
                        "gate_counts_equal": gates_ok})
    return out


# Results of jobs older than roughly the 200 most recent ones of our account could no longer be
# queried (observed on 2026-11-07, see hardware/README.md). Therefore, once CHUNK jobs have been
# submitted (at a scenario boundary), their results are collected before submission continues.
CHUNK = 60


def submit_round(doc: dict, rnd: int, shots: int, probe: bool, *, workloads=None, tag: str = "") -> None:
    out_path = RUN_DIR / f"run_r{rnd}{tag}.json"
    if out_path.exists():
        raise SystemExit(f"{out_path} already exists; refusing to submit again")
    p = provider()
    backends = fresh_backends(p)
    record = {"round": rnd, "tag": tag, "shots": shots, "versions": software_versions(),
              "calibration_start": {d: calib(b) for d, b in backends.items()}, "jobs": []}
    items = schedule(doc, rnd)
    if workloads:
        items = [c for c in items if doc["circuits"][c]["workload"] in workloads]
    if probe:
        items = [PROBE_LABEL] + items
    pending = 0
    for n_item, cid in enumerate(items):
        if pending >= CHUNK and cid != PROBE_LABEL and _scenario(doc, cid) != _scenario(doc, items[n_item - 1]):
            out_path.write_text(json.dumps(record, indent=1, default=str))
            collect(out_path, final=False)
            record = json.loads(out_path.read_text())
            pending = 0
        pending += 1
        if cid == PROBE_LABEL:
            dev, qc = DEVICES[0], probe_circuit()
        else:
            e = doc["circuits"][cid]
            dev, qc = e["device"], QuantumCircuit.from_qasm_str(e["qasm_hw"])
        circ = to_quspect(QuantumCircuit.from_qasm_str(qasm2.dumps(qc)))
        for attempt in range(1, 6):
            t_submit = now()
            try:
                job = backends[dev].submit(circ, shots=shots, transpile=False, result_format="counts")
                break
            except Exception as exc:  # service error: record it and retry
                record.setdefault("submit_errors", []).append(
                    {"circuit_id": cid, "attempt": attempt, "at": t_submit, "error": f"{type(exc).__name__}: {exc}"})
                out_path.write_text(json.dumps(record, indent=1, default=str))
                print("submit error", cid, attempt, exc, flush=True)
                time.sleep(10 * attempt)
        else:
            raise SystemExit(f"submission of {cid} failed 5 times in a row")
        record["jobs"].append({"circuit_id": cid, "device": dev, "job_id": job.job_id, "submitted_at": t_submit,
                               "reference": dataclasses.asdict(job.reference), "status": "submitted"})
        out_path.write_text(json.dumps(record, indent=1, default=str))
        print(f"r{rnd} submitted {cid} {job.job_id}", flush=True)
    backends = fresh_backends(p)
    record["calibration_end_of_submission"] = {d: calib(b) for d, b in backends.items()}
    out_path.write_text(json.dumps(record, indent=1, default=str))


def _scenario(doc, cid):
    if cid == PROBE_LABEL:
        return None
    e = doc["circuits"][cid]
    return (e["device"], e["workload"])


def collect(out_path: Path, final: bool = True) -> None:
    from quspect.backends._execution import JobReference

    record = json.loads(out_path.read_text())
    p = provider()
    for j in record["jobs"]:
        if j.get("status") == "completed":
            continue
        ref = dict(j["reference"])
        for k in ("labels", "experiment_shapes", "child_job_ids", "child_batch_sizes"):
            ref[k] = tuple(tuple(x) if isinstance(x, list) else x for x in ref.get(k) or ())
        job = p.retrieve_job(JobReference(**ref))
        t0 = time.time()
        try:
            r = job.result(timeout=6 * 3600, poll_interval=5)
        except Exception as exc:
            j["status"] = "error"
            j["error"] = f"{type(exc).__name__}: {exc}"
            out_path.write_text(json.dumps(record, indent=1, default=str))
            print("error", j["circuit_id"], j["job_id"], exc, flush=True)
            continue
        j.update({"status": "completed" if r.success else "failed",
                  "collected_at": now(), "wait_seconds": time.time() - t0, "success": r.success,
                  "error": r.error, "num_shots": r.num_shots, "counts": r.counts, "metadata": r.metadata})
        out_path.write_text(json.dumps(record, indent=1, default=str))
        print("done", j["circuit_id"], j["job_id"], r.num_shots, flush=True)
    if final:
        backends = fresh_backends(p)
        record["calibration_after_collect"] = {d: calib(b) for d, b in backends.items()}
    out_path.write_text(json.dumps(record, indent=1, default=str))


def main() -> None:
    global RUN_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", nargs="?", type=Path, default=HERE,
                    help="run directory with compiled.json (default: the directory of this script)")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--shots", type=int, default=4000)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--collect", action="store_true")
    ap.add_argument("--only-round", type=int, default=None)
    ap.add_argument("--rounds-list", default=None, help="comma-separated rounds, e.g. 1,2")
    ap.add_argument("--workloads", default=None, help="submit only these workload inputs (comma-separated); used to retake measurements")
    ap.add_argument("--tag", default="", help="suffix of the output file name, e.g. _retake")
    ap.add_argument("--skip-wire-check", action="store_true")
    args = ap.parse_args()
    RUN_DIR = args.run_dir.resolve()
    doc = json.loads((RUN_DIR / "compiled.json").read_text())

    if args.collect:
        for path in sorted(RUN_DIR.glob("run_r*.json")):
            collect(path)
        return

    p = provider()
    if args.skip_wire_check:
        wc = None
    else:
        wc = wire_check(doc, fresh_backends(p))
    if wc is None:
        pass
    else:
        (RUN_DIR / "wire_check.json").write_text(json.dumps(
            {"checked_at": now(), "n": len(wc), "max_tvd": max(x["wire_vs_logical_tvd"] for x in wc),
             "all_gate_counts_equal": all(x["gate_counts_equal"] for x in wc), "items": wc}, indent=1))
        print(f"wire check: {len(wc)} circuits, max TVD {max(x['wire_vs_logical_tvd'] for x in wc):.1e}")
    for r in range(1, args.rounds + 1):
        print(f"round {r}: {len(schedule(doc, r))} jobs")
    if args.dry_run:
        return
    if args.rounds_list:
        rounds = [int(x) for x in args.rounds_list.split(",")]
    else:
        rounds = [args.only_round] if args.only_round else list(range(1, args.rounds + 1))
    wl = args.workloads.split(",") if args.workloads else None
    for r in rounds:
        submit_round(doc, r, args.shots, probe=(r == 1 and not wl), workloads=wl, tag=args.tag)
        collect(RUN_DIR / f"run_r{r}{args.tag}.json")


if __name__ == "__main__":
    main()
