"""Export the QASMBench circuits used by Benchpress's abstract-topology transpile tests as inputs of this benchmark.

``abstract_transpile/test_qasmbench.py`` of Benchpress (Nation et al., Nat. Comput. Sci. 2025,
github.com/Qiskit/benchpress) compiles the circuits in ``benchpress/qasm/qasmbench-{small,medium,large}``
(file names without ``transpiled``) to 4 abstract topologies (all-to-all, square, heavy-hex,
linear) and records two-qubit gate count and depth. This script takes the files by the same rule and writes
them, after ``circuits.normalize_qasm`` (final measurements / barriers removed, other gates translated by
qiskit O0), to this directory as ``<set>_<name>_<qubits>.qasm``; files with mid-circuit measurement / reset /
classical control, or that cannot be read, are skipped and logged.

Usage::

    python -m compilation.qasm_benchpress.export /path/to/benchpress \
        [--max-qubits 100] [--max-2q 15000]

To bound the compilation cost, only circuits with <= 100 qubits and 2q + 6*ccx <= 15000 are kept by default
(the same limits as for ``qasm_large``); circuits without any multi-qubit gate are skipped too (ratios are
meaningless); the reasons are in ``export_log.json``.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from compilation.circuits import _qreg_size, normalize_qasm

HERE = Path(__file__).parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("benchpress_root")
    ap.add_argument("--max-qubits", type=int, default=100)
    # same limit as qasm_large: 2q + 6*ccx <= 15000 (roughly the two-qubit gate count after decomposition)
    ap.add_argument("--max-2q", type=int, default=15000)
    ap.add_argument("--sets", default="small,medium,large")
    args = ap.parse_args()
    root = Path(args.benchpress_root) / "benchpress" / "qasm"
    log: dict[str, list] = {"exported": [], "skipped": []}
    for size in args.sets.split(","):
        qdir = root / f"qasmbench-{size}"
        for dirpath, _, files in os.walk(qdir):
            for f in sorted(files):
                if not f.endswith(".qasm") or "transpiled" in f:
                    continue
                name = f.split(".")[0]
                src = Path(dirpath) / f
                try:
                    qasm = normalize_qasm(src.read_text())
                except Exception as exc:  # noqa: BLE001
                    log["skipped"].append([size, name, f"{type(exc).__name__}: {str(exc)[:120]}"])
                    continue
                n = _qreg_size(qasm)
                if n > args.max_qubits:
                    log["skipped"].append([size, name, f"{n} qubits > {args.max_qubits}"])
                    continue
                n2q = sum(
                    1 for ln in qasm.splitlines()
                    if ln.startswith(("cx ", "cz ", "cp(", "crz(", "swap "))
                )
                n3q = sum(1 for ln in qasm.splitlines() if ln.startswith("ccx "))
                if n2q + 6 * n3q > args.max_2q:
                    log["skipped"].append([size, name, f"2q+6*ccx = {n2q + 6 * n3q} > {args.max_2q}"])
                    continue
                if n2q + n3q == 0:
                    log["skipped"].append([size, name, "no multi-qubit gate"])
                    continue
                out = HERE / f"{size}_{name}_{n}.qasm"
                out.write_text(qasm)
                log["exported"].append([size, name, n, n2q, n3q])
    (HERE / "export_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
    print(f"exported {len(log['exported'])}, skipped {len(log['skipped'])}")


if __name__ == "__main__":
    main()
