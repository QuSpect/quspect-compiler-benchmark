"""Line-20 set of the ablation: the 39 circuits of ../suite_117 on a 20-qubit line
(column "Line-20" of Table "tab:beam-ablation").

Usage: python make_line20.py <output directory>   (writes circuits/, topologies/line20.json,
line_suite.json; the output is regenerated on demand and not part of the package)
"""
import json
import shutil
import sys
from pathlib import Path

src = Path(__file__).resolve().parents[1] / "suite_117"
out = Path(sys.argv[1])
(out / "circuits").mkdir(parents=True, exist_ok=True)
(out / "topologies").mkdir(exist_ok=True)
n = 20
(out / "topologies" / "line20.json").write_text(
    json.dumps({"num_qubits": n, "edges": [[i, i + 1] for i in range(n - 1)]}))
cases = []
for f in sorted((src / "circuits").glob("*.qasm")):
    shutil.copy(f, out / "circuits" / f.name)
    cases.append({"id": f"{f.stem}_line20", "qasm3_path": f"circuits/{f.name}",
                  "topology_path": "topologies/line20.json", "original_cnot_added": 0,
                  "weight": 1.0, "seed": 42})
(out / "line_suite.json").write_text(json.dumps({"cases": cases}, indent=1))
print(len(cases), "cases")
