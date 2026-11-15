"""List of instances: n -> seeds. The QASM files are written to qasm/; all methods read the same text."""
from __future__ import annotations

from pathlib import Path

from qv_gen import qv_qasm

HERE = Path(__file__).resolve().parent
QASM_DIR = HERE / "qasm"
SEEDS = {6: 5, 8: 5, 10: 5, 12: 5, 16: 5, 20: 5, 32: 3, 50: 3}


def instances():
    QASM_DIR.mkdir(exist_ok=True)
    out = []
    for n, k in SEEDS.items():
        for s in range(k):
            p = QASM_DIR / f"qv_{n}_s{s}.qasm"
            if not p.exists():
                p.write_text(qv_qasm(n, s))
            out.append((n, s, p))
    return out
