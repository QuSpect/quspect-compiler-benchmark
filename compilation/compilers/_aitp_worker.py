"""Worker process for the Qiskit AI transpiler passes (qiskit-ibm-transpiler 0.18.0, local mode).

Runs in a separate venv (``.venv-aitp``, qiskit 2.4.0) and is driven by ``aitp_compiler.py``.

qiskit-ibm-transpiler 0.18.0 is incompatible with the qiskit 2.6.1 of the benchmark ``.venv``
(it imports ``qiskit.synthesis.linear.linear_matrix_utils``, which has been removed), so it is
run as a subprocess in a separate venv (qiskit 2.4.0): JSON is read from stdin (qasm, number
of physical qubits, coupling edges, basis gates, seed) and JSON is written to stdout (output
qasm, layouts, compile time). The models come from the public Hugging Face repositories
``qiskit/ai-transpiler_*``; no IBM account is needed.

The pipeline has the same stages as the official ``generate_ai_pass_manager(
optimization_level=3, ai_optimization_level=3, ai_layout_mode="optimize",
include_ai_synthesis=True)``, but does not go through its ``AIRouting`` pass wrapper: that
wrapper takes the initial layout returned by the local routing (``init[physical] = virtual``)
as ``init[virtual] = physical`` when writing it to the property_set, and the later stages
(ApplyLayout etc.) permute accordingly, so the layout metadata of the output is wrong (qiskit's
own ``Operator.from_circuit`` also reports non-equivalence; the convention was confirmed by
enumerating all 4! x 4! permutations on 4-qubit random circuits). Here the same local routing
is called directly (``AILocalRouting.routing``, O3 parameters, same optimization preferences)
and the layouts are tracked by this script:

1. the init stage of the Qiskit O3 preset pipeline (unrolls gates on 3 or more qubits,
   ElidePermutations, etc.; the elided trailing permutation is folded into the final layout);
2. AI layout + routing (``layout_mode="optimize"``);
3. AI linear-function synthesis after routing (collection as at O3: forward / backward, with
   commutation analysis, repeated twice);
4. the translation and optimization stages of Qiskit O3 (on the physical circuit; the layout
   is not changed any more).
"""

from __future__ import annotations

import json
import sys
import time

PREFS = ["cnot_layers", "n_cnots", "layers", "n_gates"]  # defaults of generate_ai_pass_manager


def main() -> None:
    req = json.load(sys.stdin)
    from qiskit import QuantumCircuit, qasm2
    from qiskit.transpiler import CouplingMap, PassManager
    from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
    from qiskit_ibm_transpiler.ai.collection import CollectLinearFunctions
    from qiskit_ibm_transpiler.ai.synthesis import AILinearFunctionSynthesis
    from qiskit_ibm_transpiler.wrappers import AILocalRouting

    qc0 = QuantumCircuit.from_qasm_str(req["qasm"])
    n = qc0.num_qubits
    n_phys = req["n_physical"]
    qc = QuantumCircuit(n_phys)  # pad with idle qubits up to the device size
    qc.compose(qc0, qubits=list(range(n)), inplace=True)
    directed = [list(e) for e in req["edges"]] + [[b, a] for a, b in req["edges"]]
    cm = CouplingMap(directed)
    t0 = time.perf_counter()
    pm = generate_preset_pass_manager(
        optimization_level=3, basis_gates=req["basis"], coupling_map=cm,
        seed_transpiler=req["seed"],
    )
    pre = pm.init.run(qc)
    # The O3 init stage contains ElidePermutations: trailing permutations such as SWAPs are
    # removed and only recorded in the property_set.
    # pos[v] = virtual position holding the state of logical qubit v after the init stage.
    # ElidePermutations of qiskit 2.4 writes it to final_layout (Qubit -> end position); newer
    # versions write it to virtual_permutation_layout (Qubit at the end -> index at the start,
    # i.e. the opposite convention). Both are handled.
    pos = list(range(n_phys))
    ps = pm.init.property_set
    if ps["final_layout"] is not None:
        pos = [ps["final_layout"][q] for q in pre.qubits]
    elif ps["virtual_permutation_layout"] is not None:
        for w, q in enumerate(pre.qubits):
            pos[ps["virtual_permutation_layout"][q]] = w
    routed, init, final = AILocalRouting().routing(
        circuit=pre, coupling_map=cm, optimization_level=3,
        layout_mode="optimize", optimization_preferences=PREFS,
    )
    phys = QuantumCircuit(n_phys)
    phys.compose(routed, qubits=list(range(routed.num_qubits)), inplace=True)
    synth = AILinearFunctionSynthesis(coupling_map=cm, local_mode=True)
    front = CollectLinearFunctions(do_commutative_analysis=True)
    back = CollectLinearFunctions(do_commutative_analysis=True, collect_from_back=True)
    phys = PassManager([front, synth, back, synth] * 2).run(phys)
    out = pm.translation.run(phys)
    out = pm.optimization.run(out)
    seconds = time.perf_counter() - t0
    # init[physical] = virtual (convention verified by enumeration);
    # final[virtual] = physical qubit at the end
    initial = [0] * len(init)
    for p, v in enumerate(init):
        initial[v] = p
    json.dump(
        {
            "qasm": qasm2.dumps(out),
            "initial": [int(x) for x in initial[:n]],
            "final": [int(final[pos[v]]) for v in range(n)],
            "seconds": seconds,
        },
        sys.stdout,
    )


if __name__ == "__main__":
    main()
