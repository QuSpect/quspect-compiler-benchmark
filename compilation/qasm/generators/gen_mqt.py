"""Generate MQT Bench algorithm-level circuits (mqt.bench 2.3.0) as QASM2.

Usage: mqtvenv/bin/python gen_mqt.py OUTDIR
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
    ("ae", 8, {}),
    ("qpeexact", 10, {}),
    ("qpeinexact", 12, {}),
    ("grover", 7, {}),
    ("qwalk", 8, {}),
    ("wstate", 20, {}),
    ("qnn", 12, {}),
    ("hhl", 6, {}),
    ("vqe_two_local", 10, {}),
    ("vqe_su2", 12, {}),
    ("bmw_quark_cardinality", 16, {}),
    ("bmw_quark_copula", 12, {}),
    ("modular_adder", 12, {}),
    ("multiplier", 12, {}),
]
meta = {}
for name, n, kw in SPECS:
    try:
        qc = get_benchmark_alg(name, n, **kw)
        qc = transpile(qc, basis_gates=BASIS, optimization_level=0)
        fn = f"mqt_{name}"
        (OUT / f"{fn}.qasm").write_text(qasm2.dumps(qc))
        meta[fn] = f"mqt.bench 2.3.0 get_benchmark_alg('{name}', {n}) (random_parameters=True, rng seed 10)"
        print("ok", name, qc.num_qubits, dict(qc.count_ops()).get("cx"))
    except Exception as e:  # noqa
        print("FAIL", name, type(e).__name__, str(e)[:200])
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
