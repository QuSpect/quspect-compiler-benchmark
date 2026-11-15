"""Adapters for the gate-level superoptimizers GUOQ, QUESO (both from the GUOQ repository, commit 8c4c3a5) and Quartz (commit 2a5892e).

These three tools only optimize at the gate level and do no layout / routing. They are
combined with Qiskit in two ways:

``qiskit_O3_<tool>`` (two-stage, the main configuration)
    Qiskit O3 (exactly the same call and seed as ``qiskit_O3``, so its output is the existing
    qiskit_O3 result) -> pure basis change to the Nam gate set {cx, h, rz, x} -> the
    superoptimizer optimizes the physical circuit while preserving the coupling ->
    ``_rebase.to_basis`` changes the basis exactly to the target gate set. The initial / final
    layouts are those of Qiskit.

``<tool>_qiskit_O3`` (logical circuit optimized first, optional configuration)
    pure basis change of the input to Nam -> the superoptimizer optimizes the logical circuit
    (fully connected, no coupling constraint) -> Qiskit O3 layout and routing.

How the coupling is preserved (none of the tools is aware of a coupling graph):

- GUOQ / QUESO: ``--preserve-mapping`` (the qubit pairs of the replacement side of a rewrite
  rule are a subset of those of the pattern side). GUOQ's BQSKit resynthesis is not
  constrained by that switch; the resynthesis server of this adapter
  (``_guoq_resynth_server.py``) restricts the machine model for resynthesis to the qubit pairs
  already present in the block.
- Quartz: the driver program (``quartz_nam_opt.cpp``, see ``analysis/competitors/build/``)
  discards, in its greedy phase, rewrites that introduce a CX on a non-coupled pair, and in
  its search phase raises the cost of such circuits so that they are pruned.

The external dependencies are not installed into ``.venv``: JDK 21, the GUOQ jar, the Quartz
driver and ``.venv-superopt`` (BQSKit resynthesis server) all live under ``$SUPEROPT_HOME``
(required; see ``analysis/competitors/build/setup.sh`` for how to build them). The time limit
of each optimization is ``$SUPEROPT_SECONDS`` (default 300 s). GUOQ / QUESO are anytime
searches: when the limit is reached this adapter terminates them and reads the current best
solution that they keep writing out; Quartz returns its best solution by itself at the limit.
"""

from __future__ import annotations

import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from typing import TYPE_CHECKING

from compilation.compilers.base import CompileResult

if TYPE_CHECKING:
    from qiskit import QuantumCircuit

    from compilation.topologies import Topology

NAM = ["cx", "h", "rz", "x"]


def _home() -> Path:
    home = os.environ.get("SUPEROPT_HOME")
    if not home:
        raise RuntimeError(
            "set SUPEROPT_HOME to the directory that contains the GUOQ / Quartz builds "
            "(see analysis/competitors/build/setup.sh)"
        )
    return Path(home)


def _budget() -> float:
    return float(os.environ.get("SUPEROPT_SECONDS", "300"))


def _java() -> str:
    h = _home()
    for cand in (h / "jdk/Contents/Home/bin/java", h / "jdk/bin/java"):
        if cand.exists():
            return str(cand)
    return "java"


def _to_nam_qasm(qc: QuantumCircuit) -> str:
    from qiskit import qasm2, transpile

    nam = transpile(qc, basis_gates=NAM, optimization_level=0)
    return qasm2.dumps(nam)


def _kill(proc: subprocess.Popen | None) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass


def _free_port() -> int:
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


TRACE_POINTS = (10.0, 30.0, 60.0, 120.0, 300.0, 600.0, 1200.0)


def _cx_count(out_dir: Path) -> int | None:
    sols = sorted(out_dir.glob("latest_sol*"))
    if not sols:
        return None
    try:
        return sum(1 for ln in sols[-1].read_text().splitlines() if ln.startswith("cx "))
    except OSError:
        return None


def _write_trace(tool: str, qasm: str, topology: Topology, seed: int, info: dict) -> None:
    """If ``$SUPEROPT_TRACE_DIR`` is set, append the extra information of each optimization to ``<dir>/<tool>.jsonl``."""
    d = os.environ.get("SUPEROPT_TRACE_DIR")
    if not d:
        return
    import hashlib
    import json

    rec = {
        "qasm_sha1": hashlib.sha1(qasm.encode()).hexdigest(),
        "topology": topology.name,
        "seed": seed,
        **info,
    }
    Path(d).mkdir(parents=True, exist_ok=True)
    with open(Path(d) / f"{tool}.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")


def _run_guoq(qasm: str, work: Path, seed: int, preserve: bool, queso: bool) -> tuple[str, float, dict]:
    """GUOQ (BQSKit resynthesis + rules) or QUESO (rules only, beam search); returns (best qasm, seconds, info)."""
    h = _home()
    jar = h / "src/guoq/target/GUOQ-1.0-jar-with-dependencies.jar"
    rules = h / "src/guoq/rules"
    inp = work / "in.qasm"
    inp.write_text(qasm)
    env = dict(os.environ)
    server = None
    java = None
    try:
        args = [
            _java(), "-Xmx6g", "-XX:ActiveProcessorCount=2",
            "-Djava.net.preferIPv4Stack=true",
            "-cp", str(jar), "qoptimizer.Optimizer",
            "-g", "NAM", "-opt", "TWO_Q", "--rules-dir", str(rules),
            "--seed", str(seed), "-out", str(work / "out"),
        ]
        if preserve:
            args.append("--preserve-mapping")
        if queso:
            # recommended QUESO parameters (GUOQ README): beam search, temperature 0,
            # queue 8000, no resynthesis
            args += ["-search", "BEAM", "-temp", "0", "-q", "8000", "-resynth", "NONE"]
        else:
            port = _free_port()
            env["GUOQ_RESYNTH_PORT"] = str(port)
            srv_cmd = [
                str(h / ".venv-superopt/bin/python"),
                str(Path(__file__).with_name("_guoq_resynth_server.py")),
                "--port", str(port),
            ]
            if preserve:
                srv_cmd.append("--preserve-mapping")
            server = subprocess.Popen(
                srv_cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                start_new_session=True, text=True,
            )
            line = server.stdout.readline() if server.stdout else ""
            if "ready" not in line:
                raise RuntimeError("GUOQ resynthesis server failed to start")
        args.append(str(inp))
        err_path = work / "java.err"
        t0 = time.perf_counter()
        with open(err_path, "w") as err:
            java = subprocess.Popen(
                args, stdout=subprocess.DEVNULL, stderr=err, env=env,
                cwd=str(work), start_new_session=True,
            )
            # poll; at a few time points record the CX count of the current best solution
            # (convergence trace, does not affect the result)
            checkpoints = [c for c in TRACE_POINTS if c < _budget()] + [_budget()]
            trace: dict[str, int | None] = {}
            rc = None
            while True:
                el = time.perf_counter() - t0
                while checkpoints and el >= checkpoints[0]:
                    trace[f"{checkpoints.pop(0):g}"] = _cx_count(work / "out")
                rc = java.poll()
                if rc is not None or not checkpoints:
                    break
                time.sleep(0.2)
            if rc is None:
                _kill(java)  # time limit reached: the normal way to stop
        seconds = time.perf_counter() - t0
        sols = sorted((work / "out").glob("latest_sol*"))
        err_txt = err_path.read_text(errors="replace")
        info = {
            "tool_exit": rc,
            "tool_stderr_exceptions": err_txt.count("Exception"),
            "trace_cx": trace,
            "input_cx": sum(1 for ln in qasm.splitlines() if ln.startswith("cx ")),
        }
        if rc not in (None, 0):
            raise RuntimeError(f"GUOQ exit code {rc}: {err_txt[-300:]}")
        if not sols:
            # no solution written yet: equivalent to no improvement found, use the input
            info["no_solution_file"] = True
            return qasm, seconds, info
        return sols[-1].read_text(), seconds, info
    finally:
        _kill(java)
        _kill(server)


def _run_quartz(qasm: str, work: Path, topology: Topology | None) -> tuple[str, float, dict]:
    h = _home()
    exe = h / "build-quartz/quartz_nam_opt"
    ecc = h / "src/quartz/eccset/Nam_5_3_complete_ECC_set.json"
    inp, out = work / "in.qasm", work / "out.qasm"
    inp.write_text(qasm)
    args = [str(exe), str(inp), str(out), str(ecc), str(_budget())]
    if topology is not None:
        ef = work / "edges.txt"
        ef.write_text("".join(f"{a} {b}\n" for a, b in topology.edges))
        args.append(str(ef))
    proc = None
    t0 = time.perf_counter()
    try:
        proc = subprocess.Popen(
            args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            start_new_session=True, text=True,
        )
        try:
            # Quartz checks the time limit only in its search phase; if the greedy phase
            # takes too long, kill it after a 60 s margin
            _, err = proc.communicate(timeout=_budget() + 60)
        except subprocess.TimeoutExpired:
            _kill(proc)
            raise TimeoutError(f"Quartz did not return within {_budget() + 60:.0f}s") from None
        seconds = time.perf_counter() - t0
        if proc.returncode != 0 or not out.exists():
            raise RuntimeError(f"Quartz exit code {proc.returncode}: {err[-300:]}")
        return out.read_text(), seconds, {}
    finally:
        _kill(proc)


class SuperoptCompiler:
    """``tool`` is one of {guoq, queso, quartz}; ``post=True`` is the two-stage flow (Qiskit O3 -> superoptimizer)."""

    def __init__(self, tool: str, post: bool = True) -> None:
        self.tool = tool
        self.post = post
        self.name = f"qiskit_O3_{tool}" if post else f"{tool}_qiskit_O3"

    def _optimize(self, nam_qasm: str, seed: int, topology: Topology | None) -> tuple[str, float, dict]:
        with tempfile.TemporaryDirectory(prefix=f"opponents-{self.tool}-") as d:
            work = Path(d)
            if self.tool == "quartz":
                return _run_quartz(nam_qasm, work, topology)
            return _run_guoq(
                nam_qasm, work, seed, preserve=topology is not None,
                queso=self.tool == "queso",
            )

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from qiskit import QuantumCircuit

        from compilation.compilers._rebase import to_basis
        from compilation.compilers.qiskit_compiler import QiskitCompiler

        if self.post:
            stage1 = QiskitCompiler(3).compile(qasm, topology, seed)
            n_in = stage1.circuit.num_nonlocal_gates()
            text, secs, info = self._optimize(_to_nam_qasm(stage1.circuit), seed, topology)
            opt = QuantumCircuit.from_qasm_str(text)
            phys = QuantumCircuit(topology.num_qubits)
            phys.compose(opt, qubits=list(range(opt.num_qubits)), inplace=True)
            phys = to_basis(phys)
            info.update(stage1_n_2q=n_in, superopt_seconds=round(secs, 2))
            _write_trace(self.name, qasm, topology, seed, info)
            return CompileResult(
                phys, stage1.initial_layout, stage1.final_layout,
                stage1.seconds + secs, info,
            )
        # optimize the logical circuit first, then hand it to Qiskit O3 for layout and routing
        logical = QuantumCircuit.from_qasm_str(qasm)
        text, secs, info = self._optimize(_to_nam_qasm(logical), seed, None)
        opt = QuantumCircuit.from_qasm_str(text)
        if opt.num_qubits < logical.num_qubits:
            full = QuantumCircuit(logical.num_qubits)
            full.compose(opt, qubits=list(range(opt.num_qubits)), inplace=True)
            opt = full
        from qiskit import qasm2

        stage2 = QiskitCompiler(3).compile(qasm2.dumps(opt), topology, seed)
        info.update(superopt_seconds=round(secs, 2))
        _write_trace(self.name, qasm, topology, seed, info)
        return CompileResult(
            stage2.circuit, stage2.initial_layout, stage2.final_layout,
            stage2.seconds + secs, info,
        )


SUPEROPT_COMPILERS = {
    f"qiskit_O3_{t}": (lambda t=t: SuperoptCompiler(t, post=True)) for t in ("guoq", "queso", "quartz")
}
SUPEROPT_COMPILERS.update(
    {f"{t}_qiskit_O3": (lambda t=t: SuperoptCompiler(t, post=False)) for t in ("guoq", "queso", "quartz")}
)
