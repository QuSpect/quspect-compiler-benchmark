"""Analysis of a main-type hardware run: success probability, intervals, significance, readout
correction and the calibration-based estimate (ESP).

The readout-corrected probability and the ESP need calibration data of the device, which are
not published: for the archived runs these two columns are read from the shipped
``derived_calibration.json`` (results only, see :mod:`hardware.derive_calibration`); everything
else is recomputed from the raw counts.  Without that file the two columns are left empty.

Input: ``compiled.json`` and ``run_<device>_rep<k>.json`` of one run directory.
Output: ``summary.json`` in the same directory, and Markdown tables on stdout.  Runs offline.

Usage (from the package root)::

    python -m hardware.analyze hardware/results/20261108_final-main      # or HW_RESULTS_DIR=<dir>

Statistics
----------
- Success probability p = P(ideal bit string).  Each round has 4000 shots; the rounds are pooled
  and the 95% interval is the Wilson interval; the standard deviation between rounds is also
  given (it reflects calibration drift).
- Differences between compilers: hierarchical bootstrap (rounds are resampled first, then the
  shots of each round binomially; 20000 resamples) gives the 95% interval of the difference and
  the one-sided probability P(delta <= 0); a pooled two-proportion z test is given as well.
- Multiple comparisons: Benjamini-Hochberg at q = 0.05 on the two-sided bootstrap tail
  probabilities 2 * min(p, 1 - p) of all comparisons of the run taken as one family.
- Readout correction (reference only): tensor-product confusion matrix built from measure_f0 /
  measure_f1 of each measured physical qubit in the calibration at submission; the whole
  distribution is inverted and the probability of the ideal string is taken.
- ESP (estimated success probability): product of the CZ fidelities of the couplers used, the
  single-qubit XEB fidelity to the power of the number of su2 pulses, and the readout fidelities
  of the measured qubits.  It ignores decoherence and crosstalk and is only used for trends.
"""

from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from hardware.lqenv import RESULTS_DIR

COMPILERS = ["quspect_O3", "qiskit_O3", "tket_O2"]
CNAME = {"quspect_O3": "quspect O3", "qiskit_O3": "Qiskit O3", "tket_O2": "tket O2"}
DEVICES = ["QZ01-repetition_code", "QZ01-surface_code"]
DNAME = {"QZ01-repetition_code": "QZ01 chain (16 edges)", "QZ01-surface_code": "QZ01 grid (24 edges)"}
DSHORT = {"QZ01-repetition_code": "chain", "QZ01-surface_code": "grid"}
WORKLOADS = ["bv_ones_10", "iqft_6", "adder_8"]
WNAME = {"bv_ones_10": "BV-10", "iqft_6": "IQFT-6", "adder_8": "Adder-8"}
RNG = np.random.default_rng(20261029)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def bh_reject(ps, q: float = 0.05) -> np.ndarray:
    """Benjamini-Hochberg step-up procedure: boolean mask of the rejected hypotheses."""
    ps = np.asarray(ps, float)
    m = len(ps)
    o = np.argsort(ps, kind="stable")
    ok = ps[o] <= q * np.arange(1, m + 1) / m
    kmax = int(np.max(np.nonzero(ok)[0])) + 1 if ok.any() else 0
    res = np.zeros(m, bool)
    res[o[:kmax]] = True
    return res


def two_sided(p: float) -> float:
    """Two-sided bootstrap tail probability from the one-sided probability P(delta <= 0)."""
    return 2 * min(p, 1 - p)


def load_runs(results_dir=None):
    runs = []
    for path in sorted((results_dir or RESULTS_DIR).glob("run_*_rep*.json")):
        runs.append(json.loads(path.read_text()))
    return runs


def bit_order(runs) -> str:
    """Bit-string convention of the service, from the probe circuit: 'qiskit' (classical bit 0
    rightmost) or 'reversed'."""
    for run in runs:
        for j in run["jobs"]:
            if j["label"] == "probe_bitorder" and j.get("counts"):
                top = max(j["counts"], key=j["counts"].get)
                if top == "0011":
                    return "qiskit"
                if top == "1100":
                    return "reversed"
                raise RuntimeError(f"probe result does not determine the bit order: {j['counts']}")
    raise RuntimeError("no probe result")


def norm_counts(counts: dict, order: str) -> dict:
    if order == "qiskit":
        return dict(counts)
    return {k[::-1]: v for k, v in counts.items()}


def readout_corrected(counts: dict, target: str, phys: list[int], qmetrics: dict) -> float:
    """Tensor-product readout correction.  ``phys[i]`` is the physical qubit of classical bit i;
    classical bit 0 is the rightmost character."""
    n = len(target)
    vec = np.zeros(2**n)
    tot = sum(counts.values())
    for k, v in counts.items():
        vec[int(k, 2)] += v / tot
    t = vec.reshape([2] * n)  # axis 0 = most significant bit = classical bit n-1
    for axis in range(n):
        clbit = n - 1 - axis
        m = qmetrics[phys[clbit]]
        f0, f1 = m["measure_f0"], m["measure_f1"]
        a = np.array([[f0, 1 - f1], [1 - f0, f1]])  # P(measured i | true j)
        t = np.moveaxis(np.tensordot(np.linalg.inv(a), t, axes=([1], [axis])), 0, axis)
    return float(t.reshape(-1)[int(target, 2)])


def esp(entry: dict, calib: dict) -> float:
    from qiskit import QuantumCircuit

    props = calib["properties"]
    # from 2026-11-08 the service lists all 24 couplers for the chain backend as well; couplers that
    # are not part of that backend have no cz_fidelity and are skipped
    czf = {tuple(sorted(c["qubits"])): c["cz_fidelity"] for c in props["coupler_metrics"] if "cz_fidelity" in c}
    qm = {q["id"]: q for q in props["qubit_metrics"]}
    qc = QuantumCircuit.from_qasm_str(entry["qasm_hw"])
    f = 1.0
    for inst in qc.data:
        qs = [qc.find_bit(q).index for q in inst.qubits]
        name = inst.operation.name
        if name == "cz":
            f *= czf[tuple(sorted(qs))]
        elif name == "u3" and abs(math.sin(float(inst.operation.params[0]) / 2)) >= 1e-9:
            f *= qm[qs[0]]["xeb_fidelity"]
    tgt = entry["target"]
    n = len(tgt)
    for i in range(n):
        p = entry["final_layout"][i]
        bit = tgt[n - 1 - i]
        f *= qm[p]["measure_f1"] if bit == "1" else qm[p]["measure_f0"]
    return f


def hier_bootstrap(ks_a, ns_a, ks_b, ns_b, B=20000):
    """Hierarchical bootstrap of delta = p_a - p_b: (mean, 2.5%, 97.5%, P(delta <= 0))."""
    ka, na, kb, nb = map(np.asarray, (ks_a, ns_a, ks_b, ns_b))
    R = len(ka)
    idx = RNG.integers(0, R, size=(B, R))
    pa = RNG.binomial(na[idx], ka[idx] / na[idx]).sum(1) / na[idx].sum(1)
    pb = RNG.binomial(nb[idx], kb[idx] / nb[idx]).sum(1) / nb[idx].sum(1)
    d = pa - pb
    return float(d.mean()), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5)), float((d <= 0).mean())


def ztest(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se if se > 0 else math.inf
    return z, 0.5 * math.erfc(z / math.sqrt(2))  # one-sided p value (H1: p1 > p2)


def main() -> None:
    global RESULTS_DIR
    if len(sys.argv) > 1:
        RESULTS_DIR = Path(sys.argv[1]).resolve()
    comp = json.loads((RESULTS_DIR / "compiled.json").read_text())
    entries = {(e["device"], e["workload"], e["compiler"]): e for e in comp["entries"]}
    runs = load_runs()
    order = bit_order(runs)
    print("bit order:", order)
    dpath = RESULTS_DIR / "derived_calibration.json"
    derived = {(x["device"], x["rep"], x["label"]): x
               for x in (json.loads(dpath.read_text())["jobs"] if dpath.exists() else [])}

    probe = None
    data = defaultdict(list)  # (dev, wl, comp) -> list of per-rep dicts
    n_jobs = 0
    job_log = []
    for run in runs:
        for j in run["jobs"]:
            n_jobs += 1
            job_log.append({"device": run["device"], "rep": run["rep"], "label": j["label"],
                            "job_id": j["job_id"], "submitted_at": j["submitted_at"],
                            "completed_at": j.get("completed_at"), "status": j.get("status")})
            if j.get("status") != "completed":
                continue
            counts = norm_counts(j["counts"], order)
            if j["label"] == "probe_bitorder":
                probe = {"raw": j["counts"], "job_id": j["job_id"]}
                continue
            wl, c = j["label"].split("|")
            e = entries[(run["device"], wl, c)]
            tgt = e["target"]
            N = sum(counts.values())
            k = counts.get(tgt, 0)
            data[(run["device"], wl, c)].append({
                "rep": run["rep"], "k": k, "n": N, "p": k / N,
                # derived from unpublished calibration data: read, not recomputed
                "p_rc": derived.get((run["device"], run["rep"], j["label"]), {}).get("p_rc"),
                "esp": derived.get((run["device"], run["rep"], j["label"]), {}).get("esp"),
                "counts": counts, "job_id": j["job_id"],
            })

    summary = {"bit_order": order, "probe": probe, "n_jobs": n_jobs, "jobs": job_log, "cells": []}
    for dev in DEVICES:
        for wl in WORKLOADS:
            for c in COMPILERS:
                reps = data.get((dev, wl, c), [])
                if not reps:
                    continue
                e = entries[(dev, wl, c)]
                K = sum(r["k"] for r in reps)
                N = sum(r["n"] for r in reps)
                ps = [r["p"] for r in reps]
                lo, hi = wilson(K, N)
                summary["cells"].append({
                    "device": dev, "workload": wl, "compiler": c, "n_reps": len(reps),
                    "k": K, "n": N, "p": K / N, "wilson_lo": lo, "wilson_hi": hi,
                    "rep_p": ps, "rep_sd": float(np.std(ps, ddof=1)) if len(ps) > 1 else None,
                    "p_rc": _mean_or_none([r["p_rc"] for r in reps]),
                    "esp": _mean_or_none([r["esp"] for r in reps]),
                    "n_cz": e["native"]["n_cz"], "n_su2": e["native"]["n_su2"],
                    "depth": e["native"]["depth"], "depth_cz": e["native"]["depth_cz"],
                    "job_ids": [r["job_id"] for r in reps],
                })
    cells = {(x["device"], x["workload"], x["compiler"]): x for x in summary["cells"]}

    comps = []
    for dev in DEVICES:
        for wl in WORKLOADS:
            a = data.get((dev, wl, "quspect_O3"))
            for base in ("qiskit_O3", "tket_O2"):
                b = data.get((dev, wl, base))
                if not a or not b:
                    continue
                R = min(len(a), len(b))
                mean, lo, hi, pval = hier_bootstrap([r["k"] for r in a[:R]], [r["n"] for r in a[:R]],
                                                    [r["k"] for r in b[:R]], [r["n"] for r in b[:R]])
                ca, cb = cells[(dev, wl, "quspect_O3")], cells[(dev, wl, base)]
                z, pz = ztest(ca["k"], ca["n"], cb["k"], cb["n"])
                wins = sum(1 for ra, rb in zip(a, b) if ra["p"] > rb["p"])
                comps.append({"device": dev, "workload": wl, "baseline": base,
                              "delta": ca["p"] - cb["p"], "ratio": ca["p"] / cb["p"] if cb["p"] else math.inf,
                              "boot_lo": lo, "boot_hi": hi, "boot_p": pval, "z": z, "z_p": pz,
                              "rep_wins": f"{wins}/{R}"})
    rej = bh_reject([two_sided(x["boot_p"]) for x in comps]) if comps else []
    for x, r in zip(comps, rej):
        x["p_two_sided"] = two_sided(x["boot_p"])
        x["verdict"] = "higher" if x["boot_lo"] > 0 else "lower" if x["boot_hi"] < 0 else "n.s."
        x["bh_two_sided"] = bool(r)
    summary["comparisons"] = comps
    summary["tally"] = {
        "n": len(comps), "higher": sum(x["delta"] > 0 for x in comps),
        "sig_higher": sum(x["verdict"] == "higher" for x in comps),
        "sig_lower": sum(x["verdict"] == "lower" for x in comps),
        "bh_two_sided_higher": sum(x["bh_two_sided"] and x["delta"] > 0 for x in comps),
        "bh_two_sided_lower": sum(x["bh_two_sided"] and x["delta"] < 0 for x in comps),
    }
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))

    # ---- Markdown tables ----
    print("\n| Graph | Circuit | Compiler | CZ | su2 | depth | p [95% Wilson] | per round | readout-corrected | ESP |")
    print("|---|---|---|--:|--:|--:|---|---|--:|--:|")
    for x in summary["cells"]:
        reps = " / ".join(f"{p:.3f}" for p in x["rep_p"])
        print(f"| {DNAME[x['device']]} | {WNAME[x['workload']]} | {CNAME[x['compiler']]} | {x['n_cz']} | {x['n_su2']} | "
              f"{x['depth']} | **{x['p']:.3f}** [{x['wilson_lo']:.3f}, {x['wilson_hi']:.3f}] | {reps} | "
              f"{_f3(x['p_rc'])} | {_f3(x['esp'])} |")
    print("\nreadout-corrected and ESP: derived from calibration data that are not published; read from "
          "derived_calibration.json, not recomputed" if derived else
          "\nreadout-corrected and ESP: not available (no derived_calibration.json in the run directory)")
    print("\n| Graph | Circuit | Baseline | delta p | ratio | bootstrap 95% CI | bootstrap p | z-test p | rounds won | BH (two-sided) |")
    print("|---|---|---|--:|--:|---|--:|--:|--:|---|")
    for x in comps:
        print(f"| {DNAME[x['device']]} | {WNAME[x['workload']]} | {CNAME[x['baseline']]} | {x['delta']:+.3f} | "
              f"{x['ratio']:.2f} | [{x['boot_lo']:+.3f}, {x['boot_hi']:+.3f}] | {_pfmt(x['boot_p'], 20000)} | {x['z_p']:.1e} | {x['rep_wins']} | "
              f"{'yes' if x['bh_two_sided'] else 'no'} |")
    print("\ntally:", json.dumps(summary["tally"]))
    print("jobs:", n_jobs)


def _mean_or_none(vals):
    return float(np.mean(vals)) if vals and all(v is not None for v in vals) else None


def _f3(v) -> str:
    return "n/a" if v is None else f"{v:.3f}"


def _pfmt(p: float, B: int) -> str:
    return f"<{1 / B:.0e}" if p == 0 else f"{p:.1e}"


if __name__ == "__main__":
    main()
