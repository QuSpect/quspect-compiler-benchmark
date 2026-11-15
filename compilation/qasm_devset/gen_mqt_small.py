"""Generate the small MQT Bench circuits (mqt.bench 2.3.0, qiskit 2.6.1) of the development set as QASM2.

Usage (separate virtual environment with ``pip install mqt.bench==2.3.0``): python gen_mqt_small.py OUTDIR
"""
import json, sys
from pathlib import Path
from mqt.bench import get_benchmark_alg
from qiskit import transpile, qasm2
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
BASIS = ["u3","cx","h","x","y","z","s","sdg","t","tdg","rx","ry","rz","p","cz","cp","crz","swap","ccx","id"]
SPECS = [("ae",5),("qpeexact",5),("qpeinexact",6),("grover",4),("grover",5),("qwalk",5),("qftentangled",6),
 ("wstate",6),("dj",6),("qnn",6),("hhl",4),("cdkm_ripple_carry_adder",6),("cdkm_ripple_carry_adder",8),
 ("draper_qft_adder",6),("full_adder",4),("half_adder",3),("vbe_ripple_carry_adder",7),("hrs_cumulative_multiplier",5),
 ("rg_qft_multiplier",4),("rg_qft_multiplier",8),("multiplier",4),("modular_adder",6),("randomcircuit",5),
 ("vqe_real_amp",6),("vqe_two_local",5),("vqe_su2",5),("seven_qubit_steane_code",7),("shors_nine_qubit_code",9),
 ("bmw_quark_copula",4),("qaoa",6)]
meta = {}
for name, n in SPECS:
    try:
        qc = get_benchmark_alg(name, n)
        qc = transpile(qc, basis_gates=BASIS, optimization_level=0)
        fn = f"mqtb_{name}_{qc.num_qubits}"
        (OUT / f"{fn}.qasm").write_text(qasm2.dumps(qc))
        ops = dict(qc.count_ops())
        meta[fn] = {"generator": f"get_benchmark_alg('{name}', {n})", "n": qc.num_qubits,
                    "ops": {k: v for k, v in ops.items() if k in ("cx","cz","cp","crz","swap","ccx","measure","reset")}}
        print("ok", fn, meta[fn]["ops"])
    except Exception as e:
        print("FAIL", name, n, type(e).__name__, str(e)[:120])
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
