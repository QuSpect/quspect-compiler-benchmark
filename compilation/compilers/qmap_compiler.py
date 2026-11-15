"""Adapter for MQT QMAP 3.11.0 (TU Munich): mapper (layout + routing) for superconducting architectures.

- ``qmap``: heuristic mapping (A* search, ``gate_count_max_distance`` heuristic + 15-layer
  lookahead, static initial layout) with QMAP's own pre-/post-mapping optimizations enabled
  (single-qubit gate fusion, merging SWAPs with adjacent CX, etc.). This is the default
  (documented) heuristic configuration of ``compile_`` in the QMAP qiskit plugin; only the
  initial layout strategy differs (see ``_map`` for the reason).
- ``qmap_exact``: exact mapping based on SAT/MaxSAT (Z3); optimal in the number of SWAPs but
  exponential in size, so only suitable for very small circuits. It runs in a separate
  subprocess and is abandoned after ``EXACT_TIME_LIMIT`` seconds (the exact solver runs in
  native code and does not respond to SIGALRM; only a subprocess gives a reliable limit).

QMAP only accepts gates with at most one control, so the input is first decomposed with qiskit
``transpile(optimization_level=0)`` to common gates supported by QMAP (no optimization, no
layout/routing); the SWAP, CX and single-qubit gates in QMAP's output are rebased by
:mod:`._rebase`. QMAP is not a full optimizing compiler (it has no 2q resynthesis), which has
to be kept in mind when reading the results.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING

from compilation.compilers.base import CompileResult

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

    from compilation.topologies import Topology

EXACT_TIME_LIMIT = 120  # seconds
# angle of the marker gate on idle qubits (a non-Clifford angle, so that QMAP does not remove
# it as a trivial gate)
_MARK = 0.5
# Target gates of the pre-decomposition: single-qubit gates + CX. Limitations observed with
# QMAP 3.11:
# - a SWAP in the input is rejected as a multi-controlled gate;
# - a CZ in the input is mapped to CX but the H gates on both sides are dropped (output not
#   equivalent to the input); CP/CRZ are unreliable in the same way.
# Hence all 2q gates are first decomposed to CX by qiskit (no optimization), consistent with
# the CX architectures that QMAP natively targets.
_QMAP_GATES = (
    "id",
    "x",
    "y",
    "z",
    "h",
    "s",
    "sdg",
    "t",
    "tdg",
    "sx",
    "sxdg",
    "rx",
    "ry",
    "rz",
    "p",
    "u",
    "cx",
)
_REPO_ROOT = Path(__file__).resolve().parents[2]


def _prepare(qasm: str) -> QuantumCircuit:
    from qiskit import QuantumCircuit, transpile

    qc = QuantumCircuit.from_qasm_str(qasm)
    return transpile(qc, basis_gates=list(_QMAP_GATES), optimization_level=0)


def _map(qc: QuantumCircuit, edges: list[tuple[int, int]], n_phys: int, exact: bool):
    """Map with QMAP; return (physical circuit, initial[logical]=physical, final[logical]=physical).

    The layouts are read directly from ``initial_layout`` / ``output_permutation`` of mqt-core
    (physical -> logical). The TranspileLayout produced by ``mqt_to_qiskit(set_layout=True)``
    is not used: its final_layout was observed not to include the SWAPs inserted by routing
    (it equals the initial one), and in some configurations the initial layout is wrong too.
    """
    from mqt.core import load
    from mqt.core.plugins.qiskit import mqt_to_qiskit
    from mqt.qmap.sc import Architecture, Configuration, InitialLayout, Method, map_

    arch = Architecture(n_phys, {(a, b) for a, b in edges} | {(b, a) for a, b in edges})
    cfg = Configuration()
    cfg.add_measurements_to_mapped_circuit = False
    if exact:
        cfg.method = Method.exact
    else:
        # Same as the default heuristic configuration of mqt.qmap.plugins.qiskit.sc.compile_
        # (A* + 15-layer lookahead + automatic layer splitting); the only difference is the
        # static initial layout instead of the default dynamic one:
        # - with dynamic (on-demand placement) and more topology qubits than logical qubits,
        #   the initial_layout returned by QMAP 3.11 is inconsistent with the output circuit
        #   (many non-equivalent results observed on grid/heavy_hex), so no correct layout
        #   semantics can be given;
        # - iterative_bidirectional_routing is not enabled: with it, the returned
        #   initial_layout is still the layout before the improvement and likewise does not
        #   match the circuit.
        cfg.method = Method.heuristic
        cfg.initial_layout = InitialLayout.static
        cfg.automatic_layer_splits = True
        cfg.automatic_layer_splits_node_limit = 5000

    # QMAP's output_permutation does not contain logical qubits without any gate (they are
    # treated as garbage), and the post-mapping optimization merges some SWAPs into adjacent
    # CX gates so that they no longer appear explicitly and cannot be tracked from outside.
    # Therefore every idle logical qubit gets a marker gate Rz(theta); after mapping,
    # Rz(-theta) is prepended at its initial physical position and cancels it exactly (the
    # two are adjacent on the same wire and are merged to the identity and removed by the
    # rebase). This does not affect QMAP's mapping decisions.
    n = qc.num_qubits
    busy = {qc.find_bit(x).index for inst in qc.data for x in inst.qubits}
    idle = [q for q in range(n) if q not in busy]
    if idle:
        qc = qc.copy()
        for q in idle:
            qc.rz(_MARK, q)
    mapped, _ = map_(load(qc), arch, cfg)
    out = _strip_layout(mqt_to_qiskit(mapped))
    initial, final = [-1] * n, [-1] * n
    for p in mapped.initial_layout:  # physical -> logical; indices >= n are ancillas
        if (q := mapped.initial_layout[p]) < n:
            initial[q] = p
    for p in mapped.output_permutation:
        if (q := mapped.output_permutation[p]) < n:
            final[q] = p
    if -1 in initial or -1 in final:
        raise RuntimeError(f"QMAP layout incomplete: initial={initial} final={final}")
    if idle:
        from qiskit import QuantumCircuit

        pre = QuantumCircuit(out.num_qubits)
        for q in idle:
            pre.rz(-_MARK, initial[q])
        out = pre.compose(out)
    return out, initial, final


class QmapCompiler:
    def __init__(self, exact: bool = False) -> None:
        self.exact = exact
        self.name = "qmap_exact" if exact else "qmap"

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from qiskit import QuantumCircuit, qasm2

        from compilation.compilers._rebase import to_basis

        qc = _prepare(qasm)
        edges = [tuple(e) for e in topology.edges]
        if self.exact:
            t0 = time.perf_counter()
            res = _run_exact_subprocess(qasm2.dumps(qc), edges, topology.num_qubits)
            seconds = time.perf_counter() - t0
            mapped = QuantumCircuit.from_qasm_str(res["qasm"])
            initial, final = res["initial"], res["final"]
        else:
            t0 = time.perf_counter()
            mapped, initial, final = _map(qc, edges, topology.num_qubits, exact=False)
            seconds = time.perf_counter() - t0
        phys = QuantumCircuit(topology.num_qubits)
        phys.compose(mapped, qubits=list(range(mapped.num_qubits)), inplace=True)
        phys = to_basis(phys)
        swaps = sum(1 for i in mapped.data if i.operation.name == "swap")
        return CompileResult(phys, initial, final, seconds, {"swaps": swaps})


def _strip_layout(out: QuantumCircuit) -> QuantumCircuit:
    """Drop layout and measurements and keep only the gates; qubit i is physical qubit i."""
    from qiskit import QuantumCircuit

    plain = QuantumCircuit(out.num_qubits, global_phase=out.global_phase)
    for inst in out.data:
        if inst.operation.name in ("measure", "barrier"):
            continue
        plain.append(inst.operation, [out.find_bit(q).index for q in inst.qubits])
    return plain


def _run_exact_subprocess(qasm: str, edges: list[tuple[int, int]], n_phys: int) -> dict:
    payload = json.dumps({"qasm": qasm, "edges": edges, "n_phys": n_phys})
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        p for p in (str(_REPO_ROOT), env.get("PYTHONPATH", "")) if p
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "compilation.compilers.qmap_compiler"],
            input=payload,
            capture_output=True,
            text=True,
            timeout=EXACT_TIME_LIMIT,
            cwd=_REPO_ROOT,
            env=env,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise TimeoutError(f"QMAP exact mapping exceeded {EXACT_TIME_LIMIT}s") from exc
    if proc.returncode != 0:
        raise RuntimeError(f"QMAP exact mapping subprocess failed: {proc.stderr.strip()[-300:]}")
    return json.loads(proc.stdout.strip().splitlines()[-1])


def _exact_worker() -> None:
    """Subprocess entry point: reads {qasm, edges, n_phys} from stdin, writes the mapping result as JSON to stdout."""
    from qiskit import QuantumCircuit, qasm2

    req = json.loads(sys.stdin.read())
    qc = QuantumCircuit.from_qasm_str(req["qasm"])
    mapped, initial, final = _map(
        qc, [tuple(e) for e in req["edges"]], req["n_phys"], exact=True
    )
    print(json.dumps({"qasm": qasm2.dumps(mapped), "initial": initial, "final": final}))


if __name__ == "__main__":
    _exact_worker()
