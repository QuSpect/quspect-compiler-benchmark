"""Submit the physical circuits of ``compiled.json`` to the QZ01 chip through the provider's cloud service.

One run = 3 circuits x 3 compilers = 9 single-circuit jobs on one coupling graph (plus one optional
bit-order probe), submitted back to back; the three compilers' versions of a circuit are interleaved
to reduce the effect of calibration drift, and the compiler order is rotated from one repetition to
the next.

Submission goes through quspect's LogicalQubit provider: ``backend.submit(circuit, transpile=False)``.
quspect does not compile again; the provider SDK only maps ``u3`` / ``cz`` one to one onto the native
``su2`` (or virtual ``rz``) / ``cz``, and the cloud service only checks that every two-qubit gate lies
on a coupling edge. No layout or routing is applied.

Usage (from the package root; the API key is read from the environment variable ``HW_API_KEY``)::

    PYTHONPATH=<quspect checkout>:. python -m hardware.run_hw --device QZ01-repetition_code --rep 1 \\
        [--shots 4000] [--probe] [--dry-run]
    PYTHONPATH=<quspect checkout>:. python -m hardware.run_hw --device QZ01-repetition_code --rep 1 --collect

Reads ``$HW_RESULTS_DIR/compiled.json`` and writes ``$HW_RESULTS_DIR/run_<device>_rep<k>.json`` (job ids,
timestamps, raw counts, calibration snapshot at submission). ``HW_RESULTS_DIR`` defaults to
``hardware/results/20261030_previous-main``; point it to another run directory (for example
``hardware/results/20261108_final-main``) to submit that run's circuits.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import time

from qiskit import QuantumCircuit, qasm2

from hardware.lq_convert import to_quspect
from hardware.lqenv import RESULTS_DIR, provider, software_versions

PROBE_LABEL = "probe_bitorder"


def probe_circuit() -> QuantumCircuit:
    """Bit-order probe: physical q0 and q1 are set to 1, q2 and q3 stay 0, q_i -> c_i.

    If the returned bit strings follow the qiskit convention (classical bit 0 rightmost), the
    outcome is ``0011``.
    """
    qc = QuantumCircuit(17, 4)
    qc.x(0)
    qc.x(1)
    qc.barrier(0, 1, 2, 3)
    for i in range(4):
        qc.measure(i, i)
    return qc


def wire_to_qiskit(sec: dict) -> QuantumCircuit:
    """Rebuild a qiskit circuit from the native instruction stream that is actually sent (to check the payload by local simulation)."""
    import numpy as np
    from qiskit.circuit.library import UnitaryGate

    qc = QuantumCircuit(sec["n_qubits"], sec["n_clbits"])
    for ins in sec["instructions"]:
        n, q, ps = ins["name"], ins["qubits"], ins.get("params", [])
        if n == "reset":
            continue  # the initial state is |0> anyway
        if n == "su2":
            m = np.array([[complex(ps[0], ps[1]), complex(ps[2], ps[3])],
                          [complex(ps[4], ps[5]), complex(ps[6], ps[7])]])
            qc.append(UnitaryGate(m, check_input=False), q)
        elif n == "rz":
            qc.rz(float(ps[0]), q[0])
        elif n in ("cz", "x", "barrier"):
            getattr(qc, n)(*q)
        elif n == "measure":
            qc.measure(q[0], ins["clbits"][0])
        else:
            raise ValueError(f"unexpected instruction {n} in the payload")
    return qc


def build(device: str, rep: int):
    doc = json.loads((RESULTS_DIR / "compiled.json").read_text())
    comps = doc["compilers"]
    k = (rep - 1) % len(comps)
    order = comps[k:] + comps[:k]  # rotate the compiler order from one repetition to the next
    items = [(PROBE_LABEL, qasm2.dumps(probe_circuit()), None)]
    for wl in doc["workloads"]:
        for c in order:
            e = next(e for e in doc["entries"]
                     if e["device"] == device and e["workload"] == wl and e["compiler"] == c)
            items.append((f"{wl}|{c}", e["qasm_hw"], e))
    return items


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", required=True)
    ap.add_argument("--rep", type=int, required=True)
    ap.add_argument("--shots", type=int, default=4000)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--probe", action="store_true", help="also submit the bit-order probe circuit")
    ap.add_argument("--collect", action="store_true", help="only collect the results of jobs already submitted")
    args = ap.parse_args()

    out_path = RESULTS_DIR / f"run_{args.device}_rep{args.rep}.json"
    if args.collect:
        collect(out_path)
        return
    if out_path.exists() and not args.dry_run:
        raise SystemExit(f"{out_path} already exists; refusing to submit again")

    items = build(args.device, args.rep)
    if not args.probe:
        items = [it for it in items if it[0] != PROBE_LABEL]
    labels = [lab for lab, _, _ in items]
    circuits = [to_quspect(QuantumCircuit.from_qasm_str(q)) for _, q, _ in items]

    p = provider()
    backend = p.get_backend(args.device)
    cfg = backend.config
    calib = {"last_update": (cfg.get("properties") or {}).get("last_update"),
             "properties": cfg.get("properties"), "status": cfg.get("status")}

    # Local pre-flight check: build the payload that is actually sent with the provider SDK's own
    # serialisation / validation (nothing is submitted).
    lq_circuits = [backend._translator.translate(__import__("quspect.ir.qsal", fromlist=["dumps"]).dumps(c))
                   for c in circuits]
    payload = backend._lq_backend._circuit_batch_payload(lq_circuits, args.shots, {})
    wire = []
    for lab, sec in zip(labels, payload["command"]["circuits"], strict=True):
        names = [i["name"] for i in sec["instructions"]]
        wire.append({"label": lab, "n_qubits": sec["n_qubits"],
                     "counts": {n: names.count(n) for n in sorted(set(names))},
                     "has_initial_layout": "initial_layout" in sec})
    from hardware.lq_convert import ideal_distribution
    from hardware.prepare import tvd

    for (lab, _, entry), sec, w in zip(items, payload["command"]["circuits"], wire, strict=True):
        if entry is not None:
            d = tvd(ideal_distribution(wire_to_qiskit(sec)), entry["ideal"])
            assert d < 1e-6, (lab, d)
            w["wire_ideal_tvd"] = d
        print(w["label"], w["counts"], "wire-vs-logical TVD =", w.get("wire_ideal_tvd"))
    if args.dry_run:
        return

    # Batch submission was not available for our account, so the circuits are submitted one by one
    # as single-circuit jobs; within one repetition the three compilers' versions are still queued
    # back to back in the rotated order.
    record = {"device": args.device, "rep": args.rep, "shots": args.shots,
              "labels": labels, "wire_gate_counts": wire,
              "calibration_at_submit": calib, "versions": software_versions(), "jobs": []}
    for lab, circ in zip(labels, circuits, strict=True):
        t_submit = dt.datetime.now(dt.timezone.utc).isoformat()
        job = backend.submit(circ, shots=args.shots, transpile=False, result_format="counts")
        record["jobs"].append({"label": lab, "job_id": job.job_id, "submitted_at": t_submit,
                               "reference": dataclasses.asdict(job.reference), "status": "submitted"})
        out_path.write_text(json.dumps(record, indent=1, default=str))
        print("submitted", lab, job.job_id, flush=True)
    collect(out_path)


def collect(out_path) -> None:
    """Wait for and collect (or resume collecting) the results of all jobs of one run."""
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
            r = job.result(timeout=6 * 3600, poll_interval=10)
        except Exception as exc:  # record the failure and continue with the remaining jobs
            j["status"] = "error"
            j["error"] = f"{type(exc).__name__}: {exc}"
            out_path.write_text(json.dumps(record, indent=1, default=str))
            print("error", j["label"], j["job_id"], exc, flush=True)
            continue
        j.update({"status": "completed" if r.success else "failed",
                  "completed_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                  "wait_seconds": time.time() - t0, "success": r.success, "error": r.error,
                  "num_shots": r.num_shots, "counts": r.counts, "metadata": r.metadata})
        out_path.write_text(json.dumps(record, indent=1, default=str))
        print("done", j["label"], j["job_id"], "shots", r.num_shots, flush=True)

if __name__ == "__main__":
    main()
