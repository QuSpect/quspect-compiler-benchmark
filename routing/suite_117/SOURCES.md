# Sources of the circuits in `suite_117/circuits/`

The 39 files are derived from the Standard-42 circuits of the same name in `../../compilation/qasm/`
by `../make_suite_117.py`: final measurements and barriers removed, gates lowered to {cx, rz, sx, x}
with Qiskit 2.6.1 (`transpile(optimization_level=0)`), idle wires dropped, written as OpenQASM 3.
A circuit is included if it uses at most 20 qubits and has at least 20 two-qubit gates.

The file-name prefix gives the origin:

| prefix | origin | licence |
|---|---|---|
| `mqt_` | MQT Bench | MIT |
| `qasmbench_` | QASMBench | QASMBench licence (BSD-style, (c) Battelle Memorial Institute) |
| `qiskit_` | built from the Qiskit circuit library | Apache-2.0 |
| `custom_` | written for this benchmark with Qiskit | licence of this package |

Versions, upstream commits, generator parameters and the full licence notices are in
`../../compilation/qasm/SOURCES.md`; they apply to the derived files here as well.

`suite_117.json` lists the 117 cases (39 circuits x the devices `q20`, `willow`, `heron_fez`). It refers
to the device topologies by name only (`topologies/<device>.json`); the topology files are not part of
this package and are read from the user's SimpleTES checkout (see `../README.md`).
