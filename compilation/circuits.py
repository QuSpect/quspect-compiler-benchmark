"""Test circuits: parametrised generators and external QASM files.

Every circuit is handed to the compilers as the same OpenQASM 2.0 text.
The generators only use gates from :data:`compilation.config.INPUT_GATES`.
"""

from __future__ import annotations

import json
import math
import os
import random
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from compilation.config import INPUT_GATES

QASM_DIR = Path(__file__).parent / "qasm"


@dataclass(frozen=True)
class BenchCircuit:
    """One benchmark circuit."""

    name: str  # e.g. "qft_8"
    family: str  # e.g. "qft"
    num_qubits: int
    qasm: str


class _Builder:
    """Minimal QASM text builder."""

    def __init__(self, n: int) -> None:
        self.n = n
        self.lines: list[str] = []

    def g(self, name: str, *qubits: int, params: tuple[float, ...] = ()) -> None:
        p = f"({','.join(repr(float(x)) for x in params)})" if params else ""
        qs = ",".join(f"q[{q}]" for q in qubits)
        self.lines.append(f"{name}{p} {qs};")

    def qasm(self) -> str:
        head = ['OPENQASM 2.0;', 'include "qelib1.inc";', f"qreg q[{self.n}];"]
        return "\n".join(head + self.lines) + "\n"


# =============================================================================
# Generators
# =============================================================================


def ghz(n: int, seed: int = 0) -> str:
    b = _Builder(n)
    b.g("h", 0)
    for i in range(n - 1):
        b.g("cx", i, i + 1)
    return b.qasm()


def bv(n: int, seed: int = 0) -> str:
    """Bernstein-Vazirani; the last qubit is the oracle ancilla."""
    rng = random.Random(seed)
    b = _Builder(n)
    anc = n - 1
    b.g("x", anc)
    for q in range(n):
        b.g("h", q)
    for q in range(n - 1):
        if rng.random() < 0.5:
            b.g("cx", q, anc)
    for q in range(n - 1):
        b.g("h", q)
    return b.qasm()


def qft(n: int, seed: int = 0) -> str:
    b = _Builder(n)
    for i in range(n):
        b.g("h", i)
        for j in range(i + 1, n):
            b.g("cp", j, i, params=(math.pi / 2 ** (j - i),))
    for i in range(n // 2):
        b.g("swap", i, n - 1 - i)
    return b.qasm()


def qaoa_maxcut(n: int, seed: int = 0, p: int = 2) -> str:
    """QAOA on a random 3-regular graph (for odd n the graph has n-1 vertices)."""
    import networkx as nx

    m = n if n % 2 == 0 else n - 1
    graph = nx.random_regular_graph(3, m, seed=seed)
    rng = random.Random(seed)
    b = _Builder(n)
    for q in range(n):
        b.g("h", q)
    for _ in range(p):
        gamma, beta = rng.uniform(0, math.pi), rng.uniform(0, math.pi)
        for u, v in graph.edges():
            b.g("cx", u, v)
            b.g("rz", v, params=(2 * gamma,))
            b.g("cx", u, v)
        for q in range(n):
            b.g("rx", q, params=(2 * beta,))
    return b.qasm()


def heisenberg(n: int, seed: int = 0, steps: int = 3) -> str:
    """First-order Trotter steps of a 1D Heisenberg chain (XX + YY + ZZ)."""
    b = _Builder(n)
    dt = 0.1
    for _ in range(steps):
        for i in range(n - 1):
            j = i + 1
            # XX
            b.g("h", i)
            b.g("h", j)
            b.g("cx", i, j)
            b.g("rz", j, params=(2 * dt,))
            b.g("cx", i, j)
            b.g("h", i)
            b.g("h", j)
            # YY
            b.g("rx", i, params=(math.pi / 2,))
            b.g("rx", j, params=(math.pi / 2,))
            b.g("cx", i, j)
            b.g("rz", j, params=(2 * dt,))
            b.g("cx", i, j)
            b.g("rx", i, params=(-math.pi / 2,))
            b.g("rx", j, params=(-math.pi / 2,))
            # ZZ
            b.g("cx", i, j)
            b.g("rz", j, params=(2 * dt,))
            b.g("cx", i, j)
    return b.qasm()


def random_circuit(n: int, seed: int = 0) -> str:
    """Random circuit: n layers, each with random single-qubit gates and randomly paired CX."""
    rng = random.Random(seed)
    b = _Builder(n)
    for _ in range(n):
        for q in range(n):
            kind = rng.choice(("h", "t", "s", "rz", "ry"))
            if kind in ("rz", "ry"):
                b.g(kind, q, params=(rng.uniform(-math.pi, math.pi),))
            else:
                b.g(kind, q)
        qs = list(range(n))
        rng.shuffle(qs)
        for k in range(0, n - 1, 2):
            if rng.random() < 0.7:
                b.g("cx", qs[k], qs[k + 1])
    return b.qasm()


def cuccaro_adder(n: int, seed: int = 0) -> str:
    """Cuccaro ripple-carry adder on 2k+2 qubits (n is rounded down to that form).

    Layout: q[0] = carry in, a_i = q[2i+1], b_i = q[2i+2], q[n-1] = carry out.
    """
    k = (n - 2) // 2
    n_used = 2 * k + 2
    b = _Builder(n_used)
    a = [2 * i + 1 for i in range(k)]
    bb = [2 * i + 2 for i in range(k)]
    cin, cout = 0, n_used - 1
    rng = random.Random(seed)
    for q in a + bb:  # random input
        if rng.random() < 0.5:
            b.g("x", q)

    def maj(x: int, y: int, z: int) -> None:
        b.g("cx", z, y)
        b.g("cx", z, x)
        b.g("ccx", x, y, z)

    def uma(x: int, y: int, z: int) -> None:
        b.g("ccx", x, y, z)
        b.g("cx", z, x)
        b.g("cx", x, y)

    maj(cin, bb[0], a[0])
    for i in range(1, k):
        maj(a[i - 1], bb[i], a[i])
    b.g("cx", a[k - 1], cout)
    for i in range(k - 1, 0, -1):
        uma(a[i - 1], bb[i], a[i])
    uma(cin, bb[0], a[0])
    return b.qasm()


GENERATORS: dict[str, Callable[..., str]] = {
    "ghz": ghz,
    "bv": bv,
    "qft": qft,
    "qaoa": qaoa_maxcut,
    "heisenberg": heisenberg,
    "random": random_circuit,
    "adder": cuccaro_adder,
}


def generate(family: str, n: int, seed: int = 0) -> BenchCircuit:
    qasm = GENERATORS[family](n, seed=seed)
    n_real = _qreg_size(qasm)
    return BenchCircuit(f"{family}_{n_real}", family, n_real, qasm)


def _qreg_size(qasm: str) -> int:
    for line in qasm.splitlines():
        if line.startswith("qreg"):
            return int(line.split("[")[1].split("]")[0])
    raise ValueError("no qreg in the QASM text")


# =============================================================================
# External QASM files (QASMBench / MQT Bench etc.)
# =============================================================================


def normalize_qasm(source: str) -> str:
    """Normalise any QASM2 circuit into a form all compilers can read.

    Final measurements and barriers are removed; if the circuit contains gates outside
    INPUT_GATES it is translated to INPUT_GATES with qiskit O0 (gate translation only,
    no optimisation).
    """
    from qiskit import QuantumCircuit, qasm2, transpile

    qc = QuantumCircuit.from_qasm_str(source)
    qc.remove_final_measurements(inplace=True)
    names = {inst.operation.name for inst in qc.data}
    if "measure" in names:
        raise ValueError("contains mid-circuit measurements; skipped")
    stripped = QuantumCircuit(qc.num_qubits)
    for inst in qc.data:
        if inst.operation.name != "barrier":
            stripped.append(inst.operation, [qc.find_bit(q).index for q in inst.qubits])
    if not {i.operation.name for i in stripped.data} <= set(INPUT_GATES):
        stripped = transpile(
            stripped, basis_gates=list(INPUT_GATES), optimization_level=0
        )
    return qasm2.dumps(stripped)


class MissingCircuitsError(FileNotFoundError):
    """Circuits listed in a suite manifest are not present in the directory."""


def check_complete(directory: Path) -> None:
    """Raise if the directory's ``manifest.json`` lists circuits that are not redistributed with the
    package (``"redistributed": false``) and their files have not been fetched.

    Set ``QBENCH_ALLOW_INCOMPLETE=1`` to run on the files that are present anyway.
    """
    if (directory / "fetch.py").exists() and not any(directory.glob("*.qasm")):
        raise MissingCircuitsError(
            f"the circuits of {directory} are not copied into this package (see {directory / 'README.md'}); "
            f"fetch them with `python -m compilation.{directory.name}.fetch`."
        )
    manifest = directory / "manifest.json"
    if not manifest.exists() or os.environ.get("QBENCH_ALLOW_INCOMPLETE") == "1":
        return
    entries = json.loads(manifest.read_text()).get("circuits", [])
    missing = [
        c["name"]
        for c in entries
        if c.get("redistributed") is False and not (directory / f"{c['name']}.qasm").exists()
    ]
    if missing:
        raise MissingCircuitsError(
            f"{len(missing)} of the {len(entries)} circuits of {directory} are not redistributed with this "
            f"package and have not been fetched (e.g. {missing[0]}.qasm). See {directory / 'SOURCES.md'}; "
            f"recreate them with `python -m compilation.{directory.name}.fetch_external <GUOQ checkout at "
            f"commit 8c4c3a5>`, or set QBENCH_ALLOW_INCOMPLETE=1 to run on the circuits that are present."
        )


def load_qasm_dir(directory: Path = QASM_DIR) -> list[BenchCircuit]:
    check_complete(directory)
    out = []
    for path in sorted(directory.glob("*.qasm")):
        qasm = normalize_qasm(path.read_text())
        out.append(BenchCircuit(path.stem, "qasm", _qreg_size(qasm), qasm))
    return out
