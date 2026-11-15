"""Fetch the arXiv evaluation set (55 circuits, manifest, review log) into this directory.

The set is published at https://github.com/QuSpect/arxiv-circuits (CC BY 4.0) and is not copied into this
repository. This script takes the files of the pinned commit, either from a local checkout or by
downloading the commit archive from GitHub, places them in the layout the benchmark expects
(``<name>.qasm``, ``manifest.csv``, ``manifest.jsonl``, ``review_log.jsonl``, ``LICENSE`` next to this file)
and verifies every file against ``checksums.sha256``.

    python -m compilation.qasm_arxiv.fetch                 # download the pinned commit
    python -m compilation.qasm_arxiv.fetch <checkout>      # use a local clone (any state; contents are verified)
    python -m compilation.qasm_arxiv.fetch --check         # verify the files that are present
"""

from __future__ import annotations

import argparse
import hashlib
import io
import sys
import tarfile
import urllib.request
from pathlib import Path

REPO_URL = "https://github.com/QuSpect/arxiv-circuits"
COMMIT = "af9ce51818c31e827a8ee02e230607d9296eebea"
HERE = Path(__file__).resolve().parent


def expected() -> dict[str, str]:
    out = {}
    for line in (HERE / "checksums.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        out[name] = digest
    return out


def local_name(upstream: str) -> str:
    """Upstream ``circuits/<name>.qasm`` is stored flat; the other files keep their names."""
    return Path(upstream).name


def from_checkout(root: Path) -> dict[str, bytes]:
    return {name: (root / name).read_bytes() for name in expected()}


def from_github() -> dict[str, bytes]:
    url = f"{REPO_URL}/archive/{COMMIT}.tar.gz"
    print(f"downloading {url}")
    with urllib.request.urlopen(url, timeout=120) as resp:
        blob = resp.read()
    want = expected()
    out = {}
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for member in tar.getmembers():
            if not member.isfile():
                continue
            name = member.name.split("/", 1)[1] if "/" in member.name else member.name
            if name in want:
                out[name] = tar.extractfile(member).read()
    return out


def check(files: dict[str, bytes]) -> list[str]:
    bad = []
    for name, digest in expected().items():
        if name not in files:
            bad.append(f"missing: {name}")
        elif hashlib.sha256(files[name]).hexdigest() != digest:
            bad.append(f"checksum mismatch: {name}")
    return bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("checkout", nargs="?", help=f"local clone of {REPO_URL} (default: download commit {COMMIT[:7]})")
    ap.add_argument("--check", action="store_true", help="only verify the files already in this directory")
    a = ap.parse_args(argv)
    if a.check:
        files = {n: (HERE / local_name(n)).read_bytes() for n in expected() if (HERE / local_name(n)).exists()}
    else:
        files = from_checkout(Path(a.checkout)) if a.checkout else from_github()
    bad = check(files)
    if bad:
        print("\n".join(bad), file=sys.stderr)
        print(f"the files do not match commit {COMMIT} of {REPO_URL}", file=sys.stderr)
        return 1
    if not a.check:
        for name, data in files.items():
            (HERE / local_name(name)).write_bytes(data)
    print(f"{len(files)} files verified against commit {COMMIT[:7]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
