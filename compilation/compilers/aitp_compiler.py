"""Adapter for the Qiskit AI transpiler passes (qiskit-ibm-transpiler 0.18.0, local mode).

The pipeline is the official ``generate_ai_pass_manager(optimization_level=3,
ai_optimization_level=3, ai_layout_mode="optimize", include_ai_synthesis=True)``: in the Qiskit
O3 preset pipeline, SabreLayout + routing are replaced by AIRouting (reinforcement-learning
routing that does layout and routing together), AI linear-function synthesis is inserted after
routing, and the other stages (translation to the target basis, O3 optimization) are unchanged.
It runs as a subprocess in a separate venv (see ``_aitp_worker.py``).

Environment: ``$AITP_PYTHON`` is the interpreter of that venv (if unset,
``$SUPEROPT_HOME/.venv-aitp/bin/python`` is used); the models are cached in ``$HF_HOME`` (if
unset and ``$SUPEROPT_HOME`` is set, ``$SUPEROPT_HOME/hf``).
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from compilation.compilers.base import CompileResult
from compilation.config import BASIS_GATES

if TYPE_CHECKING:
    from compilation.topologies import Topology


class AiTranspilerCompiler:
    name = "qiskit_ai_O3"

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from qiskit import QuantumCircuit

        home = os.environ.get("SUPEROPT_HOME")
        py = os.environ.get("AITP_PYTHON")
        if not py:
            if not home:
                raise RuntimeError(
                    "set AITP_PYTHON to the Python interpreter of the venv with "
                    "qiskit-ibm-transpiler (or SUPEROPT_HOME to the directory that "
                    "contains .venv-aitp)"
                )
            py = str(Path(home) / ".venv-aitp/bin/python")
        env = dict(os.environ)
        if home:
            env.setdefault("HF_HOME", str(Path(home) / "hf"))
        # the models are already cached; keeps parallel jobs from going online
        env["HF_HUB_OFFLINE"] = env.get("HF_HUB_OFFLINE", "1")
        # keep the benchmark / quspect source trees out of that venv
        env.pop("PYTHONPATH", None)
        req = {
            "qasm": qasm,
            "n_physical": topology.num_qubits,
            "edges": [list(e) for e in topology.edges],
            "basis": list(BASIS_GATES),
            "seed": seed,
        }
        proc = subprocess.run(
            [py, "-I", str(Path(__file__).with_name("_aitp_worker.py"))],
            input=json.dumps(req), capture_output=True, text=True, env=env,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"AI transpiler failed: {proc.stderr.strip()[-300:]}")
        res = json.loads(proc.stdout)
        out = QuantumCircuit.from_qasm_str(res["qasm"])
        phys = QuantumCircuit(topology.num_qubits)
        phys.compose(out, qubits=list(range(out.num_qubits)), inplace=True)
        return CompileResult(phys, res["initial"], res["final"], res["seconds"], {})
