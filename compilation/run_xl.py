"""Device-scale experiment: compilation quality on fixed devices of current IBM size.

Differs from ``compilation.run`` in two points only; everything else (compilers, metrics, checks,
parallel execution and hard timeout) is reused:

1. The topology is a **fixed device** instead of the smallest instance that fits the circuit:

   - ``ibm_eagle_127``: IBM Eagle, 127-qubit heavy-hex (coupling map of FakeSherbrooke / FakeBrisbane)
   - ``ibm_heron_156``: IBM Heron r2, 156-qubit heavy-hex (coupling map of FakeFez / FakeMarrakesh)
   - ``grid_12x12``: 144-qubit square grid

   The coupling maps are stored in ``compilation/qasm_xl/devices.json`` (exported from
   qiskit_ibm_runtime 0.51.0), so qiskit_ibm_runtime is not needed at run time.
   Combinations where the circuit is wider than the device are skipped.

2. Additional suites (single seed, hard timeout 1800 s):

   - ``xl_large``: the Large-20 circuits of ``qasm_large/`` (40-100 qubits) embedded in the large devices
   - ``xl_wide``: the 28 circuits of ``qasm_xl/`` with 120-156 qubits
   - ``xl``: both

Usage (select the gate set with the environment variable ``QBENCH_BASIS``, not with ``--basis``,
which re-executes the process as
``compilation.run`` and thereby loses the registration done here)::

    QBENCH_BASIS=cz python -m compilation.run_xl --suite xl \\
        --compilers quspect_O3 --jobs 5 --tag previous-xl-cz-quspect
    QBENCH_BASIS=ibm python -m compilation.run_xl --suite xl \\
        --topologies ibm_eagle_127,ibm_heron_156 --compilers qiskit_O3,tket_O2 ...
"""

from __future__ import annotations

import json
import sys
from functools import cache
from pathlib import Path

from compilation import run, topologies

XL_DIR = Path(__file__).parent / "qasm_xl"
LARGE_DIR = Path(__file__).parent / "qasm_large"
XL_TOPOLOGIES = ["ibm_eagle_127", "ibm_heron_156", "grid_12x12"]
XL_TIMEOUT = 1800


@cache
def _devices() -> dict[str, dict]:
    return json.loads((XL_DIR / "devices.json").read_text())


def _ibm_device(name: str) -> topologies.Topology:
    dev = _devices()[name]
    return topologies.Topology(
        name, "heavy_hex", dev["num_qubits"], tuple((a, b) for a, b in dev["edges"])
    )


def _grid12(_n: int) -> topologies.Topology:
    t = topologies.grid(144)
    assert t.name == "grid_12x12"
    return t


# Fixed devices: the circuit width n is ignored (combinations wider than the device are filtered in
# build_jobs)
XL_BUILDERS = {
    "ibm_eagle_127": lambda _n: _ibm_device("ibm_eagle_127"),
    "ibm_heron_156": lambda _n: _ibm_device("ibm_heron_156"),
    "grid_12x12": _grid12,
}


def _seg(qdir: Path) -> dict:
    return {
        "families": [],
        "use_qasm_dir": True,
        "qasm_dir": str(qdir),
        "sizes": [],
        "topologies": XL_TOPOLOGIES,
        "seeds": [0],
        "timeout": XL_TIMEOUT,
    }


XL_SUITES = {
    "xl_large": [_seg(LARGE_DIR)],
    "xl_wide": [_seg(XL_DIR)],
    "xl": [_seg(LARGE_DIR), _seg(XL_DIR)],
}

_orig_build_jobs = run.build_jobs


def _build_jobs_fit(args):
    """The original build_jobs, minus the combinations where the circuit is wider than the device."""
    jobs, refs = _orig_build_jobs(args)
    kept = [j for j in jobs if j.circuit.num_qubits <= j.topology.num_qubits]
    return kept, {k: v for k, v in refs.items() if any(j.circuit.name == k for j in kept)}


def register() -> None:
    topologies.BUILDERS.update(XL_BUILDERS)
    run.SUITES.update(XL_SUITES)
    run.build_jobs = _build_jobs_fit


def main(argv: list[str] | None = None) -> Path:
    args = sys.argv[1:] if argv is None else argv
    if any(a == "--basis" or a.startswith("--basis=") for a in args):
        sys.exit("run_xl does not support --basis: set the gate set with the environment variable QBENCH_BASIS")
    register()
    return run.main(args)


__all__ = ["XL_BUILDERS", "XL_SUITES", "XL_TOPOLOGIES", "main", "register"]

if __name__ == "__main__":
    main()
