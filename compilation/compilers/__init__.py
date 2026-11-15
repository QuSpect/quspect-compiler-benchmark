"""Compiler registry: maps each compiler label used in the result tables to its adapter.

Adapters wrap quspect (the version under test), Qiskit, pytket, BQSKit, MQT QMAP, Cirq,
the gate-level superoptimizers GUOQ / QUESO / Quartz and the Qiskit AI transpiler passes.
"""

from __future__ import annotations

from collections.abc import Callable

from compilation.compilers.base import Compiler, CompileResult
from compilation.compilers.bqskit_compiler import BqskitCompiler
from compilation.compilers.cirq_compiler import CirqCompiler
from compilation.compilers.qiskit_compiler import QiskitCompiler
from compilation.compilers.qmap_compiler import QmapCompiler
from compilation.compilers.quspect_ablation import (
    ABLATION_COMPONENTS,
    ABLATION_GROUPS,
    ABLATION_GROUPS_FINAL,
    QuspectAblationCompiler,
)
from compilation.compilers.quspect_compiler import (
    QuspectCompiler,
    QuspectTranspileCompiler,
)
from compilation.compilers.tket_compiler import TketCompiler

REGISTRY: dict[str, Callable[[], Compiler]] = {
    "quspect_O0": lambda: QuspectCompiler(optimize=False),
    "quspect_O1": lambda: QuspectCompiler(optimize=True),
    "quspect_O3": lambda: QuspectTranspileCompiler(3),
    "qiskit_O1": lambda: QiskitCompiler(1),
    "qiskit_O3": lambda: QiskitCompiler(3),
    "tket_O1": lambda: TketCompiler(1),
    "tket_O2": lambda: TketCompiler(2),
    # Additional external compilers that were never compared against while quspect
    # was being developed
    "bqskit_O1": lambda: BqskitCompiler(1),
    "bqskit_O2": lambda: BqskitCompiler(2),
    "bqskit_O3": lambda: BqskitCompiler(3),
    "qmap": lambda: QmapCompiler(exact=False),
    "qmap_exact": lambda: QmapCompiler(exact=True),
    "cirq": lambda: CirqCompiler(),
}
# Ablation: quspect O3 with one component disabled (needs a quspect source tree that
# has the ablation switches)
for _comp in ABLATION_COMPONENTS:
    REGISTRY[f"quspect_O3_no_{_comp}"] = (
        lambda c=_comp: QuspectAblationCompiler(c)  # type: ignore[misc]
    )
# Group ablation / contribution ladders: disable one group of components at a time
for _grp, _members in ABLATION_GROUPS.items():
    REGISTRY[f"quspect_O3_grp_{_grp}"] = (
        lambda g=_grp, m=_members: QuspectAblationCompiler(g, components=m)  # type: ignore[misc]
    )
for _grp, _members in ABLATION_GROUPS_FINAL.items():
    REGISTRY[f"quspect_O3_grp_final_{_grp}"] = (
        lambda g=_grp, m=_members: QuspectAblationCompiler(f"final_{g}", components=m)  # type: ignore[misc]
    )

# Gate-level superoptimizers (GUOQ / QUESO / Quartz); external dependencies are
# described in superopt_compiler.py
from compilation.compilers.superopt_compiler import SUPEROPT_COMPILERS  # noqa: E402

REGISTRY.update(SUPEROPT_COMPILERS)
# Qiskit AI transpiler passes (qiskit-ibm-transpiler in local mode, run as a subprocess
# in a separate venv)
from compilation.compilers.aitp_compiler import AiTranspilerCompiler  # noqa: E402

REGISTRY["qiskit_ai_O3"] = AiTranspilerCompiler

DEFAULT_COMPILERS = [
    "quspect_O0",
    "quspect_O1",
    "quspect_O3",
    "qiskit_O1",
    "qiskit_O3",
    "tket_O2",
]

# Additional external compilers (not in the default list; select them explicitly
# with --compilers)
EXTRA_COMPILERS = ["bqskit_O2", "qmap", "cirq"]

__all__ = [
    "DEFAULT_COMPILERS",
    "EXTRA_COMPILERS",
    "REGISTRY",
    "CompileResult",
    "Compiler",
]
