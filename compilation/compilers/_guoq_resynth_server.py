# Adapted from ``resynth.py`` of GUOQ
#   upstream: https://github.com/qqq-wisc/guoq
#   commit:   8c4c3a5a6dfc9f7fc375ec16c2180139f0a8cb1a
#   licence:  Apache License 2.0 (http://www.apache.org/licenses/LICENSE-2.0)
#
# This file is a rewrite of the ``/bqskit`` code path of the upstream script (request
# format, the BQSKit ``compile`` call on the block unitary, translation with qiskit's
# ``BasisTranslator``, HTTP response) and replaces it in this benchmark. Modifications
# with respect to upstream:
#   - the listening port is a command-line argument and the server binds to 127.0.0.1
#     (upstream: fixed port 8080 on all interfaces); it prints "ready" once listening;
#   - the BQSKit runtime uses one worker on random free ports (upstream: default
#     ``Compiler()`` or 64 workers on the BQSKit default port);
#   - new ``--preserve-mapping`` option that restricts resynthesis to the qubit pairs
#     already used in the block (see the module docstring);
#   - a block whose resynthesis fails is returned unchanged;
#   - the ``/synthetiq`` endpoint, the ``ion`` gate set, the per-request statistics and
#     the logging of upstream are removed; all POST paths are served as ``/bqskit``.
"""Resynthesis server for GUOQ (commit 8c4c3a5): serves BQSKit 1.2.1 block resynthesis over HTTP.

It replaces ``resynth.py`` of the GUOQ repository and runs in ``.venv-superopt``.

The semantics are those of the ``/bqskit`` endpoint of the upstream ``resynth.py`` (BQSKit
``compile`` numerically resynthesizes the block unitary, then qiskit's ``BasisTranslator``
translates to GUOQ's gate set). Three things are changed so that it can be used in parallel
benchmark jobs and on already routed circuits:

1. The port is given on the command line (upstream uses the fixed port 8080; the Java side
   of GUOQ is patched to read the environment variable ``GUOQ_RESYNTH_PORT``).
2. The BQSKit runtime uses a single worker and random free ports (the attached server of
   BQSKit 1.2.1 always listens on 7472, so parallel jobs would collide; same approach as
   ``bqskit_compiler._make_compiler``).
3. With ``--preserve-mapping``, the machine model for resynthesis consists of the qubit pairs
   on which the block already has two-qubit gates (a coupling subgraph), so that the output
   introduces no new qubit pair. This matches the restriction that GUOQ's
   ``--preserve-mapping`` puts on rewrite rules (connectivity of the replacement is a subset
   of that of the pattern). Upstream resynthesis is not constrained by that switch and
   produces gates on non-coupled pairs when applied to a routed circuit. If the subgraph is
   disconnected or synthesis fails, the input block is returned unchanged (i.e. this
   resynthesis call changes nothing).

Usage::

    .venv-superopt/bin/python _guoq_resynth_server.py --port 18080 [--preserve-mapping]
"""

from __future__ import annotations

import argparse
import json
import socketserver
import sys
import warnings
from http.server import BaseHTTPRequestHandler

warnings.filterwarnings("ignore")

GATE_SET = {
    "nam": ["cx", "rz", "h", "x"],
    "ibm_new": ["cx", "rz", "sx", "x"],
}


def _make_bqskit_compiler():
    import socket
    import subprocess

    from bqskit.compiler import Compiler

    def free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("localhost", 0))
            return s.getsockname()[1]

    class _PortCompiler(Compiler):
        def __init__(self, port: int, worker_port: int) -> None:
            self._server_port = port
            super().__init__(num_workers=1, port=port, worker_port=worker_port)

        def _start_server(self, num_workers, runtime_log_level, worker_port, num_blas_threads):
            launch = (
                "from bqskit.runtime.attached import start_attached_server; "
                f"start_attached_server({num_workers}, log_level={runtime_log_level}, "
                f"port={self._server_port}, worker_port={worker_port}, "
                f"num_blas_threads={num_blas_threads})"
            )
            self.p = subprocess.Popen([sys.executable, "-c", launch])

    return _PortCompiler(free_port(), free_port())


def resynthesize(compiler, circuit_str: str, opt_level: int, epsilon: float,
                 target: str, preserve_mapping: bool) -> str:
    from bqskit import MachineModel, compile
    from bqskit.ext import bqskit_to_qiskit, qiskit_to_bqskit
    from qiskit import QuantumCircuit, qasm2
    from qiskit.circuit.equivalence_library import StandardEquivalenceLibrary
    from qiskit.transpiler import PassManager
    from qiskit.transpiler.passes import BasisTranslator

    qc = QuantumCircuit.from_qasm_str(circuit_str)
    model = None
    if preserve_mapping:
        edges = sorted(
            {
                tuple(sorted(qc.find_bit(q).index for q in inst.qubits))
                for inst in qc.data
                if len(inst.qubits) == 2
            }
        )
        if qc.num_qubits > 1:
            import networkx as nx

            g = nx.Graph()
            g.add_nodes_from(range(qc.num_qubits))
            g.add_edges_from(edges)
            if not nx.is_connected(g):
                return circuit_str
            model = MachineModel(qc.num_qubits, coupling_graph=edges)
    out = compile(
        qiskit_to_bqskit(qc).get_unitary(),
        model=model,
        optimization_level=opt_level,
        synthesis_epsilon=epsilon,
        compiler=compiler,
    )
    if preserve_mapping and model is not None:
        allowed = {tuple(sorted(e)) for e in model.coupling_graph}
        for op in out:
            if op.num_qudits == 2 and tuple(sorted(op.location)) not in allowed:
                return circuit_str
    res = bqskit_to_qiskit(out)
    res = PassManager([BasisTranslator(StandardEquivalenceLibrary, GATE_SET[target])]).run(res)
    return qasm2.dumps(res)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--preserve-mapping", action="store_true")
    args = ap.parse_args()

    compiler = _make_bqskit_compiler()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):  # keep quiet
            pass

        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            req = json.loads(body)
            try:
                out = resynthesize(
                    compiler,
                    req["circuit"],
                    int(req["opt_level"]),
                    float(req["epsilon"]),
                    req["target_gateset"],
                    args.preserve_mapping,
                )
            except Exception:  # noqa: BLE001  synthesis failed: leave the block unchanged
                out = req["circuit"]
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(out.encode("utf-8"))

        def do_GET(self):
            self.send_response(200)
            self.end_headers()

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", args.port), Handler) as httpd:
        print("ready", flush=True)
        try:
            httpd.serve_forever()
        finally:
            compiler.close()


if __name__ == "__main__":
    main()
