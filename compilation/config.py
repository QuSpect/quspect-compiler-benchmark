"""Global conventions of the compilation benchmark.

All compilers compile to the same target gate set so that the metrics are comparable.

The target gate set is selected by the environment variable ``QBENCH_BASIS`` (default ``cz``):

- ``cz``: ``{cz, h, rz, s, sdg, t, tdg, x, y, z}`` (CZ as the native two-qubit gate)
- ``cx``: ``{cx, h, rz, s, sdg, t, tdg, x, y, z}`` (CX as the native two-qubit gate; checks whether
  a compiler's synthesis flow depends on a particular two-qubit gate)
- ``ibm``: ``{cx, rz, sx, x}`` (the gate set of the paper's IBM-style target)

``run.py --basis`` sets the variable; worker processes inherit the environment, so every process
sees the same gate set.
"""

from __future__ import annotations

import os

_ONE_QUBIT: tuple[str, ...] = ("h", "rz", "s", "sdg", "t", "tdg", "x", "y", "z")

BASIS_PRESETS: dict[str, tuple[str, ...]] = {
    "cz": ("cz", *_ONE_QUBIT),
    "cx": ("cx", *_ONE_QUBIT),
    "ibm": ("cx", "rz", "sx", "x"),
}

BASIS_NAME: str = os.environ.get("QBENCH_BASIS", "cz")
if BASIS_NAME not in BASIS_PRESETS:
    raise ValueError(f"unknown QBENCH_BASIS={BASIS_NAME!r}; choose from: {', '.join(BASIS_PRESETS)}")

# Target native gate set (qiskit gate names)
BASIS_GATES: tuple[str, ...] = BASIS_PRESETS[BASIS_NAME]

TWO_QUBIT_GATE: str = BASIS_GATES[0]

# Gates allowed in input circuits (the intersection of what the quspect QASM2 importer, qiskit and
# tket accept)
INPUT_GATES: tuple[str, ...] = (
    "id",
    "h",
    "x",
    "y",
    "z",
    "s",
    "sdg",
    "t",
    "tdg",
    "rx",
    "ry",
    "rz",
    "p",
    "u3",
    "cx",
    "cz",
    "cp",
    "crz",
    "swap",
    "ccx",
)

# Correctness check: state-vector equivalence is checked when the number of physical qubits does
# not exceed this value
DEFAULT_EQUIV_MAX_QUBITS = 20
EQUIV_FIDELITY_TOL = 1e-6
