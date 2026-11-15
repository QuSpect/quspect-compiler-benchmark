"""Validate our routed circuits with SimpleTES's own equivalence checker.

The checker (evaluator._apply_equivalence_validation) is loaded at run time from the user's SimpleTES
checkout (SIMPLETES_ROOT or --simpletes, see simpletes_paths.py); it is not bundled with this package.

Usage: python routing/stes_validate.py <suite> <dump_dir> [--simpletes /path/to/SimpleTES]
  <suite>     "72" for SimpleTES's own sabre_suite.json, or a suite file such as suite_117/suite_117.json
  <dump_dir>  directory written by run_beam.py --dump
"""
import argparse
import importlib.util
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import simpletes_paths

ap = argparse.ArgumentParser()
ap.add_argument("suite")
ap.add_argument("dump_dir")
ap.add_argument("--simpletes", default="", help="SimpleTES checkout (default: $SIMPLETES_ROOT)")
a = ap.parse_args()
stes = a.simpletes or None
ev_path = simpletes_paths.evaluator_path(stes)
suite_path = simpletes_paths.benchmarks_dir(stes) / "sabre_suite.json" if a.suite == "72" else Path(a.suite)
dump_dir = Path(a.dump_dir)

tmp = None
suite = json.loads(suite_path.read_text())
if any(not (suite_path.parent / c["topology_path"]).is_file() for c in suite["cases"]):
    # The evaluator resolves circuit and topology paths next to the suite file. Our suites do not ship the
    # device topologies, so assemble a temporary suite directory with the topologies of the checkout.
    tmp = tempfile.TemporaryDirectory()
    work = Path(tmp.name)
    for rel in sorted({c["qasm3_path"] for c in suite["cases"]}):
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(suite_path.parent / rel, work / rel)
    for rel in sorted({c["topology_path"] for c in suite["cases"]}):
        (work / rel).parent.mkdir(parents=True, exist_ok=True)
        src = suite_path.parent / rel
        shutil.copy(src if src.is_file() else simpletes_paths.topology_file(Path(rel).stem, stes), work / rel)
    shutil.copy(suite_path, work / suite_path.name)
    suite_path = work / suite_path.name

spec = importlib.util.spec_from_file_location("stes_evaluator", ev_path)
ev = importlib.util.module_from_spec(spec)
sys.modules["stes_evaluator"] = ev
spec.loader.exec_module(ev)
meta = ev._load_suite_metadata(suite_path)
cases = []
for f in sorted(dump_dir.glob("*.json")):
    d = json.loads(f.read_text())
    cid = f.stem
    declared = int(re.search(r"qubit\[(\d+)\]", meta[cid].qasm3_path.read_text()).group(1))
    l2p = list(d["initial_layout"])
    free = [p for p in range(d["n_phys"]) if p not in set(l2p)]
    l2p += free[: declared - len(l2p)]
    lines = ["OPENQASM 3.0;", 'include "stdgates.inc";', f"qubit[{d['n_phys']}] q;"]
    for name, par, ps in d["physical_ops"]:
        args = ", ".join(f"q[{p}]" for p in ps)
        lines.append(f"{name}({par}) {args};" if par else f"{name} {args};")
    cases.append({"id": cid, "ok": True, "initial_mapping": l2p, "output_circuit": "\n".join(lines) + "\n",
                  "swaps": sum(1 for o in d["physical_ops"] if o[0] == "swap")})
res = {"cases": cases}
ev._apply_equivalence_validation(res, meta)
bad = [(c["id"], c.get("validation_error")) for c in cases if not c["ok"]]
print("validated", len(cases), "cases; failures:", len(bad))
for b in bad[:10]:
    print("  ", b)
print("total swaps", sum(c["swaps"] for c in cases))
if tmp is not None:
    tmp.cleanup()
