"""Rebuild the data package from the raw results.

Usage (from the repository root)::

    python data_package/make_all.py --version final      # -> data_package/data_final/
    python data_package/make_all.py --version previous   # -> data_package/data_previous/

Inputs: ``compilation/results/*`` (``results.csv`` + ``meta.json`` of the main-comparison runs),
``compilation/qasm_arxiv/`` (manifest and circuits) and ``hardware/results/`` (summary of the hardware run).

Output files (per version):

- ``comparison.csv``           one row per (suite, compiler): geometric-mean ratios to Qiskit O3, win/tie/loss, failures;
- ``per_case.csv``             seed medians of every compiler on every (circuit, topology) case;
- ``sources.json``             which result directory every number comes from;
- ``arxiv_dataset_stats.json`` statistics of the arXiv evaluation set;
- ``hardware.json``            hardware experiment (cells, pairwise comparisons, compile-only recompilation).

``final``: the quspect rows come from the ``*_final-*`` runs (evaluated version, commit be4ecda); all other
compilers are reused case by case from the ``*_previous-*`` runs.  ``previous``: everything from the
``*_previous-*`` runs (previous version of quspect, commit 8ec73d8).
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", choices=["final", "previous"], default="final",
                    help="final -> data_package/data_final/ (default); previous -> data_package/data_previous/")
    a = ap.parse_args(argv)

    from data_package.lib import data

    data.set_version(a.version)
    t0 = time.time()
    data.build_all()
    print(f"done in {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
