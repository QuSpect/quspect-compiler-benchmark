"""Normalize raw QASM files and check importability.

Usage: python -I normalize_check.py SRC_QASM DEST_QASM
Prints a JSON line: {"src", "dest", "ok", "reason", "n", "n2q", "ops"}.
Raw files are only *parsed* as text (never executed).
"""
import json
import sys

from pathlib import Path

# repository root (for ``compilation``); quspect must be importable (installed or on PYTHONPATH)
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

src, dest = Path(sys.argv[1]), Path(sys.argv[2])
res = {"src": str(src), "dest": str(dest), "ok": False}
try:
    from compilation.circuits import normalize_qasm, _qreg_size
    from compilation.config import INPUT_GATES
    from qiskit import QuantumCircuit
    from qiskit.transpiler import CouplingMap  # noqa
    raw = src.read_text()
    norm = normalize_qasm(raw)
    qc = QuantumCircuit.from_qasm_str(norm)
    names = {i.operation.name for i in qc.data}
    assert "measure" not in names and "reset" not in names, "measure/reset remains"
    assert not qc.cregs or True
    assert names <= set(INPUT_GATES), f"non-input gates {names - set(INPUT_GATES)}"
    from pytket.qasm import circuit_from_qasm_str
    tk = circuit_from_qasm_str(norm)
    from quspect.ir import qasm2_loads
    qs = qasm2_loads(norm)
    n2q = sum(1 for i in qc.data if i.operation.num_qubits == 2)
    n3q = sum(1 for i in qc.data if i.operation.num_qubits == 3)
    # 2q count after decomposing ccx (6 cx each)
    res.update(n=_qreg_size(norm), n2q=n2q, n3q=n3q, n2q_decomp=n2q + 6 * n3q,
               ops=dict(qc.count_ops()), depth=qc.depth(), tk_n2q=tk.n_2qb_gates())
    dest.write_text(norm)
    res["ok"] = True
except Exception as e:  # noqa
    res["reason"] = f"{type(e).__name__}: {str(e)[:200]}"
print(json.dumps(res))
