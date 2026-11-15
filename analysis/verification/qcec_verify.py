"""Equivalence checking of the compiled outputs saved by compile_dump.py (MQT QCEC + exact Clifford comparison).

Runs in a separate virtual environment (mqt.qcec / mqt.core 3.11.0, qiskit 2.6.1, stim 1.16); quspect is not needed::

    python analysis/verification/qcec_verify.py analysis/verification/previous/outputs/cz-large_std \
        --out analysis/verification/previous/results/full-x.jsonl --workers 2 --nthreads 4 --timeout 600

Criterion (the same as the benchmark's state-vector check, but exact / formal): logical qubit i starts at
initial_layout[i] and all other physical qubits are |0>; the compiled output must equal the original circuit
followed by moving logical qubit i to final_layout[i], with the other qubits back in |0>, up to global phase.

Circuit construction (build_circuits, exact transformations):
* Compact renumbering: the initial physical position of logical qubit i -> i; the other physical qubits used by
  the compiled output (work qubits borrowed by routing) -> n, n+1, ...; physical qubits untouched on both sides
  are dropped. Ideal circuit = logical circuit + final SWAP network (absorbed by QCEC's elide_permutations).
* The compiled output is first rewritten with explicit SWAPs (extract_swaps): after a two-qubit block U for which
  SWAP*U is cheaper, ``cx;cx;cx;swap`` (identity) is appended, so that QCEC's permutation tracking follows routing.

Order of checks (mode=full):
1. Clifford cases: exact stabilizer comparison with stim (Choi state); its verdict is final.
2. With work qubits and SWAP tracking consistent with final_layout, a "full unitary" comparison is tried first
   (work qubits paired by the tracking, no ancillaries, ZX usable); if it fails, fall back to ancillaries.
3. QCEC: alternating + simulation (random_1q_basis, at most 30 runs) + ZX (only without ancillaries;
   the ZX checker of QCEC 3.11 does not support ancillaries and crashes in parallel mode). If ZX reports
   probably_not_equivalent (incomplete simplification, not a counterexample), ZX is switched off and the rest of
   the time is used for a re-run. trace_threshold is tightened to 1e-13 and fidelity_threshold to 1e-12 (the
   default 1e-8 accepts a single rz off by 1e-3 in a 76-qubit circuit, see mutation_test.py).

mode=sv: dense state-vector check with random inputs for cases with <= 26 qubits after compaction (3 random
product states, 1-F <= 1e-10).

Each case runs in a subprocess that is killed after ``timeout + 300`` s and recorded as timeout (QCEC does not
always honour its own timeout). Results are appended to ``--out``; finished cases (<directory>/<key>) are skipped.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import multiprocessing as mp
import os
import sys
import time
import traceback
from pathlib import Path
from typing import Any

HARD_GRACE = 300  # seconds

CLIFFORD_1Q = {"h", "s", "sdg", "x", "y", "z", "sx", "sxdg", "id"}
CLIFFORD_2Q = {"cx", "cz", "swap", "cy"}


# --------------------------------------------------------------------------- circuit construction
def load_case(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        case = json.load(fh)
    if not case.get("logical_qasm"):
        # Inputs that are not copied into this package are stored without their text: the arXiv evaluation
        # set (compilation/qasm_arxiv/README.md) and 42 development-set circuits
        # (compilation/qasm_devset/SOURCES.md). Read them from the suite directory after fetching.
        comp = Path(__file__).resolve().parents[2] / "compilation"
        if case["circuit"].startswith("arxiv"):
            src, how = comp / "qasm_arxiv", "python -m compilation.qasm_arxiv.fetch"
        else:
            src, how = comp / "qasm_devset", "python -m compilation.qasm_devset.fetch_external <GUOQ checkout>"
        src = src / f"{case['circuit']}.qasm"
        if not src.exists():
            raise FileNotFoundError(f"{case['circuit']}: the input circuit is not part of this package; run `{how}` first")
        case["logical_qasm"] = src.read_text()
    return case


def complete_layout(layout: list[int], n: int, big_n: int) -> list[int]:
    """Same as compilation.metrics._complete_layout: pad a layout shorter than n with free physical qubits."""
    out = list(layout[:n])
    free = [p for p in range(big_n) if p not in out]
    while len(out) < n:
        out.append(free.pop(0))
    return out


def build_circuits(case: dict[str, Any], spare_dest: dict[int, int] | None = None
                   ) -> tuple[Any, Any, int]:
    """Return (ideal circuit, compiled output, n), both rewritten on M qubits in compact logical order.

    ``spare_dest``: destination of work qubit w (compact index >= n) in the final permutation of the ideal
    circuit; by default they are paired arbitrarily (any pairing is correct when the work qubits start in |0>).

    For the "full unitary" comparison it is given by the actual SWAP tracking of the compiled output.
    Renumbering: the initial physical position of logical qubit i -> i (i < n); physical qubits used by the
    compiled output but not in the initial layout (work qubits borrowed by routing) -> n, n+1, ... (ancillaries,
    input |0>). Physical qubits never touched and not in the initial layout are dropped. This is exact (renaming
    and removal of idle qubits), keeps the decision-diagram variable order of the logical circuit, and matters for QCEC.
    """
    from qiskit import QuantumCircuit

    logical = QuantumCircuit.from_qasm_str(case["logical_qasm"])
    logical.remove_final_measurements()
    compiled = QuantumCircuit.from_qasm_str(case["compiled_qasm"])
    n, big_n = logical.num_qubits, case["n_physical"]
    if compiled.num_qubits != big_n:
        raise ValueError(f"compiled output has {compiled.num_qubits} qubits, topology has {big_n}")
    initial = complete_layout(case["initial_layout"], n, big_n)
    final = complete_layout(case["final_layout"], n, big_n)

    used = {compiled.find_bit(q).index for ins in compiled.data for q in ins.qubits}
    work = sorted(used - set(initial))
    order = initial + work
    idx = {p: i for i, p in enumerate(order)}
    m = len(order)
    if not set(final) <= set(order):
        raise ValueError("final_layout contains a physical qubit that is untouched and not in the initial layout")

    comp = QuantumCircuit(m)
    for ins in compiled.data:
        comp.append(ins.operation, [idx[compiled.find_bit(q).index] for q in ins.qubits])

    ideal = QuantumCircuit(m)
    ideal.compose(logical, qubits=list(range(n)), inplace=True)
    # final permutation: logical qubit i goes to final[i]; work qubits (all |0>) are paired with the remaining positions
    dest = {i: idx[final[i]] for i in range(n)}
    if spare_dest is not None:
        dest.update(spare_dest)
    else:
        spare_src = [q for q in range(m) if q not in dest]
        taken = set(dest.values())
        spare_dst = [q for q in range(m) if q not in taken]
        dest.update(zip(spare_src, spare_dst))
    if sorted(dest.values()) != list(range(m)):
        raise ValueError("final permutation is not a bijection")
    pos = [dest[q] for q in range(m)]  # pos[q]: where the content now at q must end up
    for q in range(m):
        while pos[q] != q:
            t = pos[q]
            ideal.swap(q, t)
            pos[q], pos[t] = pos[t], pos[q]
    return ideal, comp, n


def final_positions(case: dict[str, Any], n: int) -> list[int]:
    """Final position of logical qubit i in compact numbering (consistent with build_circuits)."""
    from qiskit import QuantumCircuit

    compiled = QuantumCircuit.from_qasm_str(case["compiled_qasm"])
    big_n = case["n_physical"]
    initial = complete_layout(case["initial_layout"], n, big_n)
    final = complete_layout(case["final_layout"], n, big_n)
    used = {compiled.find_bit(q).index for ins in compiled.data for q in ins.qubits}
    order = initial + sorted(used - set(initial))
    idx = {p: i for i, p in enumerate(order)}
    return [idx[final[i]] for i in range(n)]


def swap_tracking(qc: Any) -> list[int]:
    """Track the explicit swap gates: loc[c] = final position of the content initially on qubit c."""
    at = list(range(qc.num_qubits))  # at[position] = content
    for ins in qc.data:
        if ins.operation.name == "swap":
            a, b = (qc.find_bit(q).index for q in ins.qubits)
            at[a], at[b] = at[b], at[a]
    loc = [0] * qc.num_qubits
    for p, c in enumerate(at):
        loc[c] = p
    return loc


def extract_swaps(qc: Any) -> tuple[Any, int]:
    """Rewrite the compiled output into an equivalent form with explicit SWAPs, to help QCEC track permutations.

    Routing SWAPs in quspect outputs are decomposed into CZ and merged with neighbouring gates (mirroring), so
    QCEC's reconstruct_swaps does not recognise them, and the intermediate decision diagrams of the alternating
    checker grow. Two-qubit blocks U are collected with qiskit's Collect2qBlocks (original gates are kept); if
    SWAP*U needs fewer two-qubit gates than U, ``cx a,b; cx b,a; cx a,b; swap a,b`` is appended after the block.
    Three CX equal a SWAP and cancel the following swap, so the rewrite is strictly exact (no numerical synthesis);
    QCEC turns the explicit swap into an output permutation (elide_permutations) and the three CX restore it.
    QCEC's reconstruct_swaps must be off, otherwise the three CX would be recognised as a SWAP and removed too.
    """
    import numpy as np
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import CXGate
    from qiskit.converters import circuit_to_dag
    from qiskit.quantum_info import Operator
    from qiskit.synthesis import TwoQubitBasisDecomposer
    from qiskit.transpiler.passes import Collect2qBlocks

    sw = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=complex)
    dec = TwoQubitBasisDecomposer(CXGate(), euler_basis="U")
    dag = circuit_to_dag(qc)
    collector = Collect2qBlocks()
    collector.run(dag)
    qidx = {q: i for i, q in enumerate(dag.qubits)}
    # as in ConsolidateBlocks: contract each block to one node (original gates as its definition)
    for k, blk in enumerate(collector.property_set["block_list"]):
        wires = sorted({q for node in blk for q in node.qargs}, key=qidx.get)
        if len(wires) != 2:
            continue
        sub = QuantumCircuit(2)
        for nd in blk:
            sub.append(nd.op, [wires.index(q) for q in nd.qargs])
        gate = sub.to_gate(label=f"blk{k}")
        gate.name = "blk2q"
        dag.replace_block_with_op(blk, gate, {q: i for i, q in enumerate(wires)}, cycle_check=True)
    out = QuantumCircuit(qc.num_qubits)
    n_sw = 0
    for node in dag.topological_op_nodes():
        qs = [qidx[q] for q in node.qargs]
        if node.op.name != "blk2q":
            out.append(node.op, qs)
            continue
        sub = node.op.definition
        for ins in sub.data:
            out.append(ins.operation, [qs[sub.find_bit(q).index] for q in ins.qubits])
        u = Operator(sub).data
        n2 = sum(1 for ins in sub.data if len(ins.qubits) == 2)
        if n2 >= 2 and dec.num_basis_gates(sw @ u) < dec.num_basis_gates(u):
            a, b = qs
            out.cx(a, b)
            out.cx(b, a)
            out.cx(a, b)
            out.swap(a, b)
            n_sw += 1
    return out, n_sw


def _to_mqt(qc: Any, ancillary: list[int]) -> Any:
    from mqt.core.ir import QuantumComputation
    from qiskit import qasm2

    qc = qc.copy()
    qc.global_phase = 0
    out = QuantumComputation.from_qasm_str(qasm2.dumps(qc))
    for q in ancillary:
        out.set_circuit_qubit_ancillary(q)
    return out


# --------------------------------------------------------------------------- Clifford
def _clifford_k(angle: float) -> int | None:
    k = angle / (math.pi / 2)
    r = round(k)
    return r % 4 if abs(k - r) < 1e-9 else None


def to_stim(qc: Any) -> Any:
    """qiskit -> stim; returns None on a non-Clifford gate."""
    import stim

    out = stim.Circuit()
    for inst in qc.data:
        name = inst.operation.name
        qs = [qc.find_bit(q).index for q in inst.qubits]
        if name in ("barrier", "id"):
            continue
        if name in ("rz", "p", "u1"):
            k = _clifford_k(float(inst.operation.params[0]))
            if k is None:
                return None
            for _ in range(k):
                out.append("S", qs)
        elif name in CLIFFORD_1Q:
            out.append({"sdg": "S_DAG", "sx": "SQRT_X", "sxdg": "SQRT_X_DAG"}.get(name, name.upper()), qs)
        elif name in CLIFFORD_2Q:
            out.append({"cx": "CX", "cz": "CZ", "swap": "SWAP", "cy": "CY"}[name], qs)
        else:
            return None
    return out


def clifford_check(ideal: Any, compiled: Any, n: int) -> str | None:
    """Return 'equal' / 'differ' if both circuits are Clifford, otherwise None.

    Qubits 0..n-1 are logical, the others are work qubits with input |0>. Each logical qubit forms a Bell pair
    with a reference qubit; apply the compiled output and the inverse of the ideal circuit: the canonical
    stabilizer group is unchanged iff the two agree up to global phase on the subspace with work qubits in |0>.
    """
    import stim

    s_ideal, s_comp = to_stim(ideal), to_stim(compiled)
    if s_ideal is None or s_comp is None:
        return None
    m = ideal.num_qubits
    prep = stim.Circuit()
    for i in range(n):
        prep.append("H", [m + i])
        prep.append("CX", [m + i, i])
    tot = m + n
    ref = stim.TableauSimulator()
    ref.set_num_qubits(tot)
    ref.do(prep)
    sim = stim.TableauSimulator()
    sim.set_num_qubits(tot)
    sim.do(prep)
    sim.do(s_comp)
    sim.do(s_ideal.inverse())
    return "equal" if ref.canonical_stabilizers() == sim.canonical_stabilizers() else "differ"


# --------------------------------------------------------------------------- QCEC
TRACE_THRESHOLD = float(os.environ.get("QCEC_TRACE_THRESHOLD", "1e-13"))
FIDELITY_THRESHOLD = float(os.environ.get("QCEC_FIDELITY_THRESHOLD", "1e-12"))


def _qcec_run(ideal: Any, compiled: Any, anc: list[int], timeout: float, nthreads: int,
              alt: bool, sim: bool, zx: bool, max_sims: int) -> dict[str, Any]:
    from mqt import qcec
    from mqt.qcec.pyqcec import StateType

    t0 = time.perf_counter()
    res = qcec.verify(
        _to_mqt(ideal, anc), _to_mqt(compiled, anc),
        timeout=timeout, nthreads=nthreads, parallel=True,
        run_alternating_checker=alt, run_simulation_checker=sim, run_zx_checker=zx,
        max_sims=max_sims, state_type=StateType.random_1q_basis, seed=12345,
        reconstruct_swaps=False,
        # QCEC's default trace_threshold=1e-8 accepts a single rz off by 1e-3 in a 76-qubit circuit (see
        # mutation_test.py); at 1e-13 an error of 1e-5 is detected too, and the original outputs still pass
        trace_threshold=TRACE_THRESHOLD, fidelity_threshold=FIDELITY_THRESHOLD,
    )
    out: dict[str, Any] = {
        "qcec": str(res.equivalence).split(".")[-1],
        "qcec_seconds": round(time.perf_counter() - t0, 3),
        "qcec_sims": res.performed_simulations,
        "qcec_zx": zx,
        "trace_threshold": TRACE_THRESHOLD,
        "fidelity_threshold": FIDELITY_THRESHOLD,
    }
    try:
        info = res.json()
        info = json.loads(info) if isinstance(info, str) else info
        out["qcec_checkers"] = ";".join(
            f"{c.get('checker', '?')}={c.get('equivalence', '?')}" for c in info.get("checkers", [])
        )
    except Exception:  # noqa: BLE001
        pass
    return out


def qcec_check(ideal: Any, compiled: Any, n: int, timeout: float, nthreads: int,
               mode: str, max_sims: int, ancilla: bool = True) -> dict[str, Any]:
    """mode=full: alternating + simulation (+ ZX, only without work qubits); mode=sim: simulation only.

    The ZX checker of QCEC 3.11 does not support ancillaries (it crashes in parallel mode), so it is off with
    work qubits. When ZX cannot reduce the diagram to the identity it reports probably_not_equivalent, which
    is not a counterexample but stops QCEC early; alternating + simulation are then re-run without ZX.
    """
    anc = list(range(n, ideal.num_qubits)) if ancilla else []
    if mode == "sim":
        return _qcec_run(ideal, compiled, anc, timeout, nthreads, False, True, False, max_sims)
    out = _qcec_run(ideal, compiled, anc, timeout, nthreads, True, True, not anc, max_sims)
    if out["qcec"] == "probably_not_equivalent" and out["qcec_zx"]:
        first = {f"zx_pass_{k}": v for k, v in out.items()}
        rest = max(60.0, timeout - out["qcec_seconds"])  # the two runs together stay within timeout (at least 60 s)
        out = _qcec_run(ideal, compiled, anc, rest, nthreads, True, True, False, max_sims)
        out.update(first)
    return out


SV_MAX_QUBITS = int(os.environ.get("SV_MAX_QUBITS", "26"))
SV_TOL = 1e-10  # the benchmark uses 1e-6; stricter here


def sv_check(ideal: Any, compiled: Any, n: int, trials: int = 3, seed: int = 2026) -> float:
    """Dense state-vector check (the benchmark's criterion): random single-qubit states on the logical qubits,
    work qubits in |0>; returns the minimum fidelity. Only for cases with at most SV_MAX_QUBITS qubits."""
    import random

    import numpy as np
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    rng = random.Random(seed)
    m = ideal.num_qubits
    worst = 1.0
    for _ in range(trials):
        prep = QuantumCircuit(m)
        for q in range(n):
            prep.u(rng.uniform(0, math.pi), rng.uniform(0, 2 * math.pi),
                   rng.uniform(0, 2 * math.pi), q)
        a = Statevector(prep.compose(ideal)).data
        b = Statevector(prep.compose(compiled)).data
        worst = min(worst, float(abs(np.vdot(a, b)) ** 2))
        del a, b
    return worst


def check_case(path: str, timeout: float, nthreads: int, mode: str, max_sims: int) -> dict[str, Any]:
    case = load_case(Path(path))
    row: dict[str, Any] = {k: case[k] for k in ("key", "circuit", "family", "topology",
                                                 "n_logical", "n_physical", "seed")}
    row["set"] = Path(path).parent.name  # e.g. cz-large_std
    row["id"] = f"{row['set']}/{row['key']}"
    row["n_2q"] = case["metrics"]["n_2q"]
    row["mode"] = mode
    t0 = time.perf_counter()
    ideal, compiled, n = build_circuits(case)
    row["n_active"] = ideal.num_qubits
    row["n_work"] = ideal.num_qubits - n
    if mode == "full":
        try:
            row["clifford"] = clifford_check(ideal, compiled, n) or "n/a"
        except Exception as exc:  # noqa: BLE001
            row["clifford"] = "error"
            row["error"] = f"clifford: {type(exc).__name__}: {exc}"[:300]
        row["clifford_seconds"] = round(time.perf_counter() - t0, 3)
        if row["clifford"] in ("equal", "differ"):
            # stim gave an exact verdict; QCEC ignores its timeout on some large Clifford cases, so skip it
            row["qcec"] = "skipped"
            return row
    if mode == "sv":
        if ideal.num_qubits > SV_MAX_QUBITS:
            row["qcec"] = "skipped"
            return row
        t1 = time.perf_counter()
        fid = sv_check(ideal, compiled, n)
        row["sv_fidelity"] = fid
        row["sv_seconds"] = round(time.perf_counter() - t1, 3)
        row["qcec"] = "probably_equivalent" if fid >= 1 - SV_TOL else "not_equivalent"
        return row
    compiled_x, row["swaps_extracted"] = extract_swaps(compiled)
    loc = swap_tracking(compiled_x)
    fpos = final_positions(case, n)
    # does the explicit SWAP tracking agree with the final_layout reported by the compiler (independent check)
    row["perm_consistent"] = all(loc[i] == fpos[i] for i in range(n))
    if mode == "zx":
        # ZX only (low memory, fast), for cases where the DD checkers ran out of memory or time; full-unitary form only
        if row["n_work"] > 0 and not row["perm_consistent"]:
            row["qcec"] = "skipped"
            return row
        m = ideal.num_qubits
        ideal_u = ideal if row["n_work"] == 0 else build_circuits(
            case, {w: loc[w] for w in range(n, m)})[0]
        try:
            row.update(_qcec_run(ideal_u, compiled_x, [], timeout, nthreads, False, False, True,
                                 max_sims))
        except Exception as exc:  # noqa: BLE001
            row["qcec"] = "error"
            row["error"] = f"qcec: {type(exc).__name__}: {exc}"[:300]
        row["unitary_mode"] = "full_unitary"
        return row
    try:
        if mode == "full" and row["n_work"] > 0 and row["perm_consistent"]:
            # full-unitary comparison first: work qubits paired by SWAP tracking, no ancillaries, so ZX can be used;
            # full-unitary equivalence implies equivalence with work qubits in |0>. If it fails (the compiler may have
            # used |0>), fall back to the ancillary criterion.
            m = ideal.num_qubits
            ideal_u, _, _ = build_circuits(case, {w: loc[w] for w in range(n, m)})
            res = qcec_check(ideal_u, compiled_x, n, timeout, nthreads, mode, max_sims,
                             ancilla=False)
            row["unitary_mode"] = "full_unitary"
            if res["qcec"] == "not_equivalent":
                row.update({f"fullu_{k}": v for k, v in res.items()})
                res = qcec_check(ideal, compiled_x, n, timeout, nthreads, mode, max_sims)
                row["unitary_mode"] = "ancilla"
        else:
            res = qcec_check(ideal, compiled_x, n, timeout, nthreads, mode, max_sims)
            row["unitary_mode"] = "ancilla" if row["n_work"] > 0 else "full_unitary"
        row.update(res)
    except Exception as exc:  # noqa: BLE001
        row["qcec"] = "error"
        row["error"] = f"qcec: {type(exc).__name__}: {exc}"[:300]
    return row


def final_status(row: dict[str, Any]) -> str:
    """Reduce to five classes: equivalent / equivalent_up_to_global_phase / not_equivalent /
    probably_equivalent / timeout (and error)."""
    q = row.get("qcec")
    cl = row.get("clifford")
    if cl == "differ" or q in ("not_equivalent", "equivalent_up_to_phase"):
        return "not_equivalent"
    if q in ("equivalent", "equivalent_up_to_global_phase"):
        return q
    if cl == "equal":  # exact stim comparison passed (up to global phase)
        return "equivalent_up_to_global_phase"
    if q == "probably_equivalent":
        return "probably_equivalent"
    if q in ("no_information", "timeout", "probably_not_equivalent", None):
        # probably_not_equivalent can only come from a failed ZX simplification (still inconclusive after the re-run)
        return "timeout"
    return "error"


# --------------------------------------------------------------------------- scheduling
def _exit_with_parent() -> None:
    """Exit at once when the parent process is killed (getppid changes), to avoid orphan processes."""
    import threading

    parent = os.getppid()

    def watch() -> None:
        while True:
            time.sleep(5)
            if os.getppid() != parent:
                os._exit(1)

    threading.Thread(target=watch, daemon=True).start()


def _worker(conn: Any, timeout: float, nthreads: int, mode: str, max_sims: int) -> None:
    _exit_with_parent()
    while True:
        path = conn.recv()
        if path is None:
            return
        try:
            conn.send(check_case(path, timeout, nthreads, mode, max_sims))
        except Exception:  # noqa: BLE001
            conn.send({"id": _case_id(Path(path)), "key": Path(path).name.removesuffix(".json.gz"),
                       "set": Path(path).parent.name, "qcec": "error",
                       "error": traceback.format_exc()[-400:]})


def _case_id(path: Path) -> str:
    return f"{path.parent.name}/{path.name.removesuffix('.json.gz')}"


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="QCEC / Clifford equivalence check")
    p.add_argument("case_dirs", nargs="+", help="output directories of compile_dump.py (or single .json.gz files)")
    p.add_argument("--out", required=True, help="result jsonl (appended; finished cases are skipped)")
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--nthreads", type=int, default=3, help="threads per QCEC instance")
    p.add_argument("--timeout", type=float, default=1800)
    p.add_argument("--shard", default="0/1", help="i/k or i,j,.../k: only cases whose index (sorted by file name) mod k is listed")
    p.add_argument("--skip-from", nargs="*", default=[],
                   help="also skip the cases already finished in these jsonl files (for sharding over machines)")
    p.add_argument("--only", help="only cases whose key contains one of these comma-separated substrings")
    p.add_argument("--mode", choices=["full", "sim", "sv", "zx"], default="full",
                   help="full: Clifford + QCEC (alternating + simulation + ZX); sim: QCEC simulation checker only; "
                        "sv: dense state-vector check with random inputs (<= 26 qubits after compaction); "
                        "zx: ZX checker only. The last three are for cases left inconclusive by full")
    p.add_argument("--max-sims", type=int, default=30)
    p.add_argument("--trace-threshold", type=float, default=TRACE_THRESHOLD)
    p.add_argument("--fidelity-threshold", type=float, default=FIDELITY_THRESHOLD)
    args = p.parse_args(argv)

    paths: list[Path] = []
    for d in map(Path, args.case_dirs):
        paths += [d] if d.is_file() else sorted(d.glob("*.json.gz"))
    os.environ["QCEC_TRACE_THRESHOLD"] = repr(args.trace_threshold)  # read by the spawned workers
    os.environ["QCEC_FIDELITY_THRESHOLD"] = repr(args.fidelity_threshold)
    sel, k = args.shard.split("/")
    sel_set, k = {int(x) for x in sel.split(",")}, int(k)
    paths = [pth for j, pth in enumerate(sorted(paths, key=lambda x: x.name)) if j % k in sel_set]
    if args.only:
        subs = args.only.split(",")
        paths = [pth for pth in paths if any(s in pth.name for s in subs)]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done: set[str] = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["id"])
    for extra in args.skip_from:
        for line in Path(extra).read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["id"])
    # small cases first (by file size)
    todo = sorted((pth for pth in paths if _case_id(pth) not in done),
                  key=lambda x: x.stat().st_size)
    print(f"{len(todo)} cases to check ({len(done)} done) -> {out}", flush=True)

    ctx = mp.get_context("spawn")
    fh = out.open("a", encoding="utf-8")
    limit = args.timeout + HARD_GRACE
    pending = list(reversed(todo))

    def spawn() -> dict[str, Any]:
        parent, child = ctx.Pipe()
        proc = ctx.Process(target=_worker,
                           args=(child, args.timeout, args.nthreads, args.mode, args.max_sims), daemon=True)
        proc.start()
        return {"proc": proc, "conn": parent, "path": None, "start": 0.0}

    def record(row: dict[str, Any]) -> None:
        row["status"] = final_status(row)
        row["host"] = os.environ.get("VERIFY_HOST", "local")
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        fh.flush()
        print(f"{row['id']:<72} {row['status']:<30} clifford={row.get('clifford')} "
              f"qcec={row.get('qcec')} {row.get('qcec_seconds')}s {row.get('qcec_checkers', '')}",
              flush=True)

    workers = [spawn() for _ in range(min(args.workers, len(todo)))]

    def on_term(signum: int, frame: Any) -> None:  # kill the workers when the main process is terminated
        for w in workers:
            w["proc"].kill()
        os._exit(1)

    import signal

    signal.signal(signal.SIGTERM, on_term)
    while pending or any(w["path"] is not None for w in workers):
        for idx, w in enumerate(workers):
            if w["path"] is None and pending:
                w["path"], w["start"] = pending.pop(), time.monotonic()
                w["conn"].send(str(w["path"]))
            if w["path"] is None:
                continue
            key = w["path"].name.removesuffix(".json.gz")
            base = {"id": _case_id(w["path"]), "key": key, "set": w["path"].parent.name,
                    "mode": args.mode}
            if w["conn"].poll():
                try:
                    record(w["conn"].recv())
                    w["path"] = None
                except EOFError:
                    record({**base, "qcec": "error", "error": "worker process exited unexpectedly"})
                    workers[idx] = spawn()
            elif not w["proc"].is_alive():
                record({**base, "qcec": "error",
                        "error": f"worker process exited, exitcode={w['proc'].exitcode} (possibly out of memory)"})
                workers[idx] = spawn()
            elif time.monotonic() - w["start"] > limit:
                w["proc"].kill()
                w["proc"].join()
                record({**base, "qcec": "timeout", "error": f"killed after >{limit:.0f}s"})
                workers[idx] = spawn()
        time.sleep(0.2)
    for w in workers:
        try:
            w["conn"].send(None)
        except (BrokenPipeError, OSError):
            pass
        w["proc"].join(timeout=5)
    fh.close()
    print("done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
