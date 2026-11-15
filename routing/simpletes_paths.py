"""Locate files in the user's own SimpleTES checkout.

Nothing from SimpleTES (https://github.com/wq-will/SimpleTES, AGPL-3.0-or-later) is bundled with this
package: no circuits, no device topology files, no evaluator code. The scripts in this directory read
them at run time from a checkout whose location is given by the environment variable SIMPLETES_ROOT
(or by a --simpletes argument where a script offers one). The results were produced with commit 47d3413.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

URL = "https://github.com/wq-will/SimpleTES"
COMMIT = "47d3413"
_SWAP_REDUCTION = Path("datasets") / "qubit_routing" / "swap_reduction"


def root(explicit: str | os.PathLike | None = None) -> Path:
    """Root of the SimpleTES checkout; raises SystemExit with instructions if it is not available."""
    value = str(explicit) if explicit else os.environ.get("SIMPLETES_ROOT", "")
    if not value:
        raise SystemExit(
            "SimpleTES checkout not found: set SIMPLETES_ROOT (or pass --simpletes) to a clone of "
            f"{URL} at commit {COMMIT}. Its circuits, device topologies and evaluator are not "
            "bundled with this package."
        )
    path = Path(value).expanduser()
    if not (path / _SWAP_REDUCTION).is_dir():
        raise SystemExit(
            f"SIMPLETES_ROOT={path} does not look like a SimpleTES checkout: {_SWAP_REDUCTION} is missing "
            f"(expected a clone of {URL} at commit {COMMIT})."
        )
    return path


def swap_reduction_dir(explicit=None) -> Path:
    return root(explicit) / _SWAP_REDUCTION


def benchmarks_dir(explicit=None) -> Path:
    """Directory with sabre_suite.json (the 72 instances), circuits/ and topologies/."""
    return swap_reduction_dir(explicit) / "python" / "benchmarks"


def evaluator_path(explicit=None) -> Path:
    return swap_reduction_dir(explicit) / "evaluator.py"


def topology_file(name: str, explicit=None) -> Path:
    """Path of topologies/<name>.json (q20, willow, heron_fez) in the checkout."""
    path = benchmarks_dir(explicit) / "topologies" / f"{name}.json"
    if not path.is_file():
        raise SystemExit(f"topology file {path} not found in the SimpleTES checkout (commit {COMMIT} expected)")
    return path


def load_topology(suite_dir: str | os.PathLike, topology_path: str) -> dict:
    """Topology ({"num_qubits": n, "edges": [[a, b], ...]}) of a suite case.

    A file next to the suite is used if it exists (SimpleTES's own suite, or the line topologies written by
    ablation/make_stress.py and ablation/make_line20.py); otherwise the file of the same name is read from
    the SimpleTES checkout (the three device topologies of suite_117/suite_117.json).
    """
    local = Path(suite_dir) / topology_path
    if local.is_file():
        return json.loads(local.read_text())
    return json.loads(topology_file(Path(topology_path).stem).read_text())
