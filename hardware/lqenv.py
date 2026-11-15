"""Shared environment of the hardware experiments: provider access, device data, output paths.

Access to the provider's cloud service needs the user's own credentials.  The API key is read
at run time from the environment variable ``HW_API_KEY`` and passed directly to the provider
object; it is never written to a file or a log.  The analysis scripts do not need it.

Paths can be overridden with environment variables:

- ``HW_RESULTS_DIR``: directory of one run (default ``hardware/results/20261030_previous-main``);
- ``HW_DEVICES_JSON``: device description with the coupling graphs (default ``hardware/devices.json``).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

HW_DIR = Path(__file__).resolve().parent
API_KEY_ENV = "HW_API_KEY"


def _path_env(var: str, default: Path) -> Path:
    v = os.environ.get(var)
    return Path(v).resolve() if v else default


DEVICES_JSON = _path_env("HW_DEVICES_JSON", HW_DIR / "devices.json")
RESULTS_DIR = _path_env("HW_RESULTS_DIR", HW_DIR / "results" / "20261030_previous-main")


def provider():
    """Provider object of the cloud service (needs the provider SDK and ``HW_API_KEY``)."""
    key = os.environ.get(API_KEY_ENV, "").strip()
    if not key:
        raise RuntimeError(
            f"{API_KEY_ENV} is not set: submitting jobs or listing devices needs your own API key "
            "for the provider's cloud service (the analysis scripts run offline without it)"
        )
    from quspect.backends.logicalqubit import LogicalQubitProvider

    return LogicalQubitProvider(api_key=key)


def load_device(name: str) -> dict:
    devs = json.loads(DEVICES_JSON.read_text())["backends"]
    for d in devs:
        if d["name"] == name:
            return d
    raise KeyError(name)


def device_edges(name: str) -> list[tuple[int, int]]:
    d = load_device(name)
    return sorted({(min(a, b), max(a, b)) for a, b in d["topology"]["coupling_map"]})


def software_versions() -> dict:
    """Versions written into the result files: commit of the quspect checkout in use, and the
    versions of the baseline compilers and of the provider SDK."""
    import importlib.metadata as md
    import subprocess

    import quspect

    root = Path(quspect.__file__).resolve().parent.parent
    out: dict = {}
    try:
        out["quspect_commit"] = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
        out["quspect_describe"] = subprocess.run(
            ["git", "-C", str(root), "describe", "--tags", "--always", "--dirty"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        pass
    for pkg in ("qiskit", "pytket", "lqcloud"):
        try:
            out[pkg] = md.version(pkg)
        except md.PackageNotFoundError:
            out[pkg] = None
    return out
