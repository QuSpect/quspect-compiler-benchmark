"""Recreate the 42 development-set circuits that are not redistributed with this package.

The development set (suite ``devset``) contains 14 Toffoli benchmark circuits of Nam et al. (``nam_*``) and
28 RevLib reversible circuits (``revlib_*``) that were taken from the benchmark directory of the GUOQ
repository. Their licence is not stated upstream, so the files are not part of this package. This script
rebuilds them from a GUOQ checkout, exactly as ``build.py`` did, and checks every file against the SHA-256
recorded in ``manifest.json``.

Usage (from the repository root)::

    git clone https://github.com/qqq-wisc/guoq && git -C guoq checkout 8c4c3a5
    python -m compilation.qasm_devset.fetch_external guoq [--out DIR] [--check]

``GUOQ_DIR`` is the checkout (or its ``benchmarks/`` directory). The files are written next to this script
(or to ``--out``); ``--check`` only verifies files that are already present. Needs qiskit 2.6.1 (the
normalisation is a qiskit O0 translation; another version may emit different, equivalent text, which the
checksum comparison reports).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ORIGIN_PREFIX = "guoq@8c4c3a5:benchmarks/"


def external_entries() -> list[dict]:
    """Manifest entries of the circuits that are not redistributed."""
    manifest = json.loads((HERE / "manifest.json").read_text())
    return [c for c in manifest["circuits"] if c.get("redistributed") is False]


def missing(directory: Path = HERE) -> list[str]:
    """Names of the non-redistributed circuits whose files are absent from ``directory``."""
    return [c["name"] for c in external_entries() if not (directory / f"{c['name']}.qasm").exists()]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("guoq_dir", nargs="?", help="GUOQ checkout at commit 8c4c3a5 (or its benchmarks/ directory)")
    ap.add_argument("--out", type=Path, default=HERE, help="output directory (default: this directory)")
    ap.add_argument("--check", action="store_true", help="only verify the checksums of the files in --out")
    args = ap.parse_args(argv)
    entries = external_entries()

    if not args.check:
        if not args.guoq_dir:
            ap.error("GUOQ_DIR is required unless --check is given")
        from compilation.circuits import normalize_qasm
        from compilation.qasm_devset.build import _compact

        bench = Path(args.guoq_dir)
        if (bench / "benchmarks").is_dir():
            bench = bench / "benchmarks"
        args.out.mkdir(parents=True, exist_ok=True)
        for c in entries:
            assert c["origin"].startswith(ORIGIN_PREFIX), c["origin"]
            src = bench / c["origin"][len(ORIGIN_PREFIX):]
            if not src.exists():
                sys.exit(f"not found: {src} (is {args.guoq_dir} a GUOQ checkout at commit 8c4c3a5?)")
            (args.out / f"{c['name']}.qasm").write_text(_compact(normalize_qasm(src.read_text())))

    bad = 0
    for c in entries:
        path = args.out / f"{c['name']}.qasm"
        if not path.exists():
            print(f"MISSING   {path.name}")
            bad += 1
        elif _sha(path) != c["sha256"]:
            print(f"MISMATCH  {path.name}: sha256 {_sha(path)} != manifest {c['sha256']}")
            bad += 1
    print(f"{len(entries) - bad} of {len(entries)} files match manifest.json")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
