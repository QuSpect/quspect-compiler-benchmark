"""Independent check of the hardware circuits in a ``compiled.json`` (Qiskit simulation only, no quspect).

For every entry:

- the TVD between the ideal distribution of the hardware circuit (with measurements) and that of
  the logical circuit;
- with the measurements removed, the state-vector fidelity to the logical circuit on 5 random
  product-state inputs (mapped through the initial / final layout).

Usage (from the package root)::

    PYTHONPATH=. python -m hardware.verify_compiled [path/to/compiled.json]

The default path is ``$HW_RESULTS_DIR/compiled.json``
(``hardware/results/20261030_previous-main/compiled.json`` when ``HW_RESULTS_DIR`` is not set).
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from hardware.lq_convert import ideal_distribution
from hardware.lqenv import RESULTS_DIR
from hardware.prepare import tvd
from hardware.workloads import WORKLOADS


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else RESULTS_DIR / "compiled.json"
    doc = json.loads(Path(path).read_text())
    rng = random.Random(7)
    bad = 0
    for e in doc["entries"]:
        hw = QuantumCircuit.from_qasm_str(e["qasm_hw"])
        d = tvd(ideal_distribution(hw), e["ideal"])
        logical = QuantumCircuit.from_qasm_str(WORKLOADS[e["workload"]]())
        n = logical.num_qubits
        N = hw.num_qubits
        body = hw.copy()
        body.remove_final_measurements(inplace=True)
        ini, fin = e["initial_layout"], e["final_layout"]
        worst = 1.0
        for _ in range(5):
            ang = [[rng.uniform(0, 2 * math.pi) for _ in range(3)] for _ in range(n)]
            p = QuantumCircuit(n)
            for q, (a, b, c) in enumerate(ang):
                p.u(a, b, c, q)
            ideal = QuantumCircuit(N).compose(p.compose(logical), qubits=fin[:n])
            act = QuantumCircuit(N)
            for q, (a, b, c) in enumerate(ang):
                act.u(a, b, c, ini[q])
            act.compose(body, inplace=True)
            worst = min(worst, abs(Statevector(ideal).inner(Statevector(act))) ** 2)
        ok = d < 1e-6 and worst > 1 - 1e-9
        bad += not ok
        print(
            f"{e['device']:22s} {e['workload']:11s} {e['compiler']:11s} tvd={d:.1e} fid={worst:.12f}"
            f"{'' if ok else '  FAIL'}"
        )
    print("all passed" if not bad else f"{bad} FAILED")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
