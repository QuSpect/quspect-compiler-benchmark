"""Generate LARGE MQT Bench algorithm-level circuits (mqt.bench 2.3.0) as QASM2.

Usage: mqtvenv/bin/python gen_mqt_large.py OUTDIR
(mqt.bench lives in a separate throwaway venv: `pip install mqt.bench==2.3.0`.)
"""
import json
import sys
from pathlib import Path

from mqt.bench import get_benchmark_alg
from qiskit import transpile, qasm2

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
BASIS = ["u3", "cx", "h", "x", "y", "z", "s", "sdg", "t", "tdg", "rx", "ry",
         "rz", "p", "cz", "cp", "crz", "swap", "ccx", "id"]
SPECS = [
    ("qpeinexact", 60),
    ("vqe_two_local", 60),
]
meta = {}
for name, n in SPECS:
    try:
        qc = get_benchmark_alg(name, n)
        qc = transpile(qc, basis_gates=BASIS, optimization_level=0)
        fn = f"mqt_{name}_{qc.num_qubits}"
        (OUT / f"{fn}.qasm").write_text(qasm2.dumps(qc))
        meta[fn] = f"mqt.bench 2.3.0 get_benchmark_alg('{name}', {n}) (random params, rng seed 10)"
        n2q = sum(1 for i in qc.data if i.operation.num_qubits == 2)
        print("ok", name, qc.num_qubits, n2q, flush=True)
    except Exception as e:  # noqa
        print("FAIL", name, type(e).__name__, str(e)[:200], flush=True)
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
