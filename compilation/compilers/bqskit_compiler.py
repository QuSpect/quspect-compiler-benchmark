"""Adapter for BQSKit (Berkeley Quantum Synthesis Toolkit) 1.2.1: ``bqskit.compile`` with mapping.

Uses the officially recommended one-stop entry point ``bqskit.compile`` with the target machine
model (coupling graph + native gate set); with ``with_mapping=True`` BQSKit does layout and
routing itself (SABRE-style layout/routing + partitioned resynthesis). The optimization level
is ``optimization_level``:

- O1: partitioning + resynthesis (fast);
- O2: O1 + more aggressive gate deletion/resynthesis (the regular level recommended by the
  BQSKit documentation);
- O3: search-based large-scale resynthesis (very slow, only suitable for small circuits such
  as the arXiv evaluation set).

BQSKit's resynthesis is numerically approximate (``synthesis_epsilon``); here it is tightened
from the default 1e-8 to 1e-10 so that the accumulated error stays far below the equivalence
check threshold of 1e-6. In very rare cases a result may still be classified as wrong_result;
that is the approximate nature of the framework and not a problem of this adapter.

Gate set: the model given to BQSKit is ``{target two-qubit gate, U3}``; the output is then
rebased by :mod:`._rebase` (each single-qubit U3 run is expanded to the target basis, the 2q
gates are kept as they are).

Runtime: every BQSKit compilation starts a local runtime subprocess. The benchmark already
runs jobs in parallel processes, so ``num_workers=1`` is fixed here and free ports are
allocated for every compilation, so that parallel jobs do not compete for BQSKit's default
ports 7472/7474.
"""

from __future__ import annotations

import socket
import time
from typing import TYPE_CHECKING

from compilation.compilers.base import CompileResult
from compilation.config import TWO_QUBIT_GATE

if TYPE_CHECKING:
    from compilation.topologies import Topology

SYNTHESIS_EPSILON = 1e-10
_RUNTIME_RETRIES = 3


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("localhost", 0))
        return s.getsockname()[1]


def _make_compiler():
    """Local BQSKit runtime with a single worker, listening on a random free port.

    ``Compiler._start_server`` of BQSKit 1.2.1 does not pass ``port`` to the attached server
    (the server always listens on the default 7472, so parallel jobs collide); the method is
    overridden here to pass ``port``.
    """
    import subprocess
    import sys

    from bqskit.compiler import Compiler

    class _PortCompiler(Compiler):
        def __init__(self, port: int, worker_port: int) -> None:
            self._server_port = port
            super().__init__(num_workers=1, port=port, worker_port=worker_port)

        def _start_server(
            self,
            num_workers: int,
            runtime_log_level: int,
            worker_port: int,
            num_blas_threads: int,
        ) -> None:
            launch = (
                "from bqskit.runtime.attached import start_attached_server; "
                f"start_attached_server({num_workers}, log_level={runtime_log_level}, "
                f"port={self._server_port}, worker_port={worker_port}, "
                f"num_blas_threads={num_blas_threads})"
            )
            self.p = subprocess.Popen([sys.executable, "-c", launch])

    return _PortCompiler(_free_port(), _free_port())


def _find_cause(exc: BaseException, name: str) -> BaseException | None:
    """Walk the __cause__/__context__ chain for an exception whose class name is ``name``."""
    seen: set[int] = set()
    cur: BaseException | None = exc
    while cur is not None and id(cur) not in seen:
        if type(cur).__name__ == name:
            return cur
        seen.add(id(cur))
        cur = cur.__cause__ or cur.__context__
    return None


def _load(qasm: str):
    """BQSKit's own QASM2 parser; on gates it does not support, first decompose to {cx, u3} with qiskit (no optimization)."""
    from bqskit.ir.lang.qasm2 import OPENQASM2Language

    try:
        return OPENQASM2Language().decode(qasm)
    except Exception:  # noqa: BLE001
        from qiskit import QuantumCircuit, qasm2, transpile

        qc = QuantumCircuit.from_qasm_str(qasm)
        qc = transpile(qc, basis_gates=["cx", "u3"], optimization_level=0)
        return OPENQASM2Language().decode(qasm2.dumps(qc))


class BqskitCompiler:
    def __init__(self, level: int) -> None:
        self.level = level
        self.name = f"bqskit_O{level}"

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from bqskit import MachineModel, compile
        from bqskit.ext import bqskit_to_qiskit
        from bqskit.ir.gates import CNOTGate, CZGate, U3Gate
        from qiskit import QuantumCircuit

        from compilation.compilers._rebase import to_basis

        circ = _load(qasm)
        n = circ.num_qudits
        two_q = CZGate() if TWO_QUBIT_GATE == "cz" else CNOTGate()
        model = MachineModel(
            topology.num_qubits,
            [tuple(e) for e in topology.edges],
            {two_q, U3Gate()},
        )
        # The local runtime occasionally fails to start/connect (port races etc., reported as
        # "Server connection unexpectedly closed"); retry with a fresh runtime on new ports.
        # The compilation itself is deterministic (fixed seed), so retrying does not change
        # the result.
        for attempt in range(_RUNTIME_RETRIES):
            try:
                with _make_compiler() as compiler:
                    t0 = time.perf_counter()
                    out, initial, final = compile(
                        circ,
                        model,
                        optimization_level=self.level,
                        synthesis_epsilon=SYNTHESIS_EPSILON,
                        seed=seed,
                        with_mapping=True,
                        compiler=compiler,
                    )
                    seconds = time.perf_counter() - t0
                break
            except RuntimeError as exc:
                # BQSKit wraps any exception received while waiting (including the SIGALRM
                # soft-timeout exception of run.py) into "Server connection unexpectedly
                # closed"; restore the soft timeout first and never retry it.
                cause = _find_cause(exc, "_Timeout")
                if cause is not None:
                    raise cause from None
                if (
                    "connection" not in str(exc).lower()
                    or attempt == _RUNTIME_RETRIES - 1
                ):
                    raise

        # qubit i of bqskit_to_qiskit is qubit i of the BQSKit output circuit (= physical qubit i)
        qk = bqskit_to_qiskit(out)
        phys = QuantumCircuit(topology.num_qubits)
        phys.compose(qk, qubits=list(range(qk.num_qubits)), inplace=True)
        phys = to_basis(phys)
        # initial/final[i] = j: logical qubit i starts/ends on physical qubit j (convention of
        # the BQSKit documentation)
        return CompileResult(phys, list(initial)[:n], list(final)[:n], seconds, {})
