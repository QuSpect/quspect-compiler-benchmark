"""Shared by the benchmarks: run-environment metadata and result directories."""

from __future__ import annotations

import datetime as _dt
import importlib.metadata
import json
import os
import platform
import subprocess
from pathlib import Path
from typing import Any

# Third-party compilers of the compilation benchmark and their key dependencies; their versions
# are written into the meta.json of every run
COMPILER_PACKAGES: list[str] = [
    "qiskit",
    "pytket",
    "pytket-qiskit",
    # further compilers (requirements-opponents.txt)
    "bqskit",
    "bqskitrs",
    "mqt.qmap",
    "mqt.core",
    "cirq-core",
    "numpy",
    "scipy",
    "networkx",
]


def package_versions(names: list[str]) -> dict[str, str]:
    out = {}
    for name in names:
        try:
            out[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            out[name] = "not installed"
    return out


def _git_commit(path: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(path), "rev-parse", "--short", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def _git(path: Path, *args: str) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(path), *args], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def module_source(module_name: str) -> dict[str, Any]:
    """Origin of the package under test; if it comes from a git work tree, record the commit."""
    import importlib

    mod = importlib.import_module(module_name)
    pkg_dir = Path(mod.__file__).resolve().parent
    info: dict[str, Any] = {"path": str(pkg_dir)}
    root = _git(pkg_dir, "rev-parse", "--show-toplevel")
    # a package installed into a virtual environment inside some other git repository is not a work tree
    if root and not _git(pkg_dir, "ls-files", "__init__.py"):
        root = ""
    if not root:
        info["source"] = "installed package"
        return info
    fmt = "%H%n%h%n%s%n%aI"
    full, short, subject, date = _git(Path(root), "log", "-1", f"--format={fmt}").split("\n")
    info.update(
        source="git",
        commit=full,
        commit_short=short,
        subject=subject,
        date=date,
        branch=_git(Path(root), "rev-parse", "--abbrev-ref", "HEAD"),
        describe=_git(Path(root), "describe", "--always", "--tags", "--dirty"),
        dirty=bool(_git(Path(root), "status", "--porcelain", "--untracked-files=no")),
        remote=_git(Path(root), "remote", "get-url", "origin"),
    )
    return info


def _cpu_name() -> str:
    if platform.system() == "Darwin":
        name = _sysctl("machdep.cpu.brand_string")
        if name:
            return name
    return platform.processor() or "unknown"


def _sysctl(key: str) -> str:
    try:
        return subprocess.check_output(["sysctl", "-n", key], text=True).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def run_metadata(packages: list[str], extra: dict[str, Any] | None = None) -> dict:
    return {
        "timestamp": _dt.datetime.now().isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu": _cpu_name(),
        "cpu_count": os.cpu_count(),
        "benchmark_commit": _git_commit(Path(__file__).parent),
        "packages": package_versions(packages),
        **(extra or {}),
    }


def new_result_dir(root: Path, tag: str) -> Path:
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = root / f"{stamp}_{tag}"
    path.mkdir(parents=True, exist_ok=False)
    return path


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
