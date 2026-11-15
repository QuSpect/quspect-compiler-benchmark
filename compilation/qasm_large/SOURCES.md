# Large external / standard benchmark circuits (scalability set)

20 circuits with **40–100 logical qubits** and at most ~15k two-qubit gates after
normalization, for testing compiler scalability (`--suite large_std`). They complement the
small set in `../qasm/` (5–25 qubits), using the same conventions: every file is the output of
`compilation.circuits.normalize_qasm` (final measurements and barriers removed, non-`INPUT_GATES`
gates translated by qiskit `transpile(optimization_level=0)`), saved as a single `qreg q[n]`
with no classical registers, and checked to load in quspect (`quspect.ir.qasm2_loads`), qiskit
and pytket (`circuit_from_qasm_str`), with no `measure`/`reset`.

Columns: **2q** = two-qubit gates in the normalized file; **ccx** = Toffolis kept as `ccx`
(allowed input gate); **2q (ccx→6 cx)** = 2q + 6·ccx, a rough "after decomposition" size;
**depth** = qiskit depth of the normalized file.

Naming: `<source>_<name>_<qubits>.qasm`.

Topologies are built by the runner at the minimal size that fits (line/full n, grid
⌊√n⌋×⌈n/⌊√n⌋⌉ up to 10×10, heavy-hex d=5 (57 q) or d=7 (115 q)). All physical sizes are
> 20 qubits, so the state-vector equivalence check is skipped (`ok_unverified`).

## Sources and versions

| source | version | license | how obtained |
|---|---|---|---|
| Qiskit circuit library (`qiskit.circuit.library`) | qiskit 2.6.1 | Apache-2.0 | generated locally with fixed seeds (`generators/gen_qiskit_large.py`); parameterized circuits bound to `numpy.random.default_rng(seed).uniform(-π, π)` |
| custom | qiskit 2.6.1 | this repo | hand-written constructions built with qiskit, fixed numpy seeds (same script) |
| [MQT Bench](https://github.com/cda-tum/mqt-bench) | `mqt.bench` 2.3.0 (PyPI) | MIT | `mqt.bench.get_benchmark_alg(name, n)` (algorithm level; MQT binds parameters with `default_rng(10)`), then qiskit O0 to a broad gate set (`generators/gen_mqt_large.py`, separate venv) |
| [QASMBench](https://github.com/pnnl/QASMBench) | commit `357b942396d5c2b7cbc1c229c585a6ef5ccaebac` (2025-01-19, still HEAD on 2026-10-28; LICENSE unchanged) | QASMBench license (BSD-style, © 2020 Battelle Memorial Institute; notice reproduced below) | upstream `large/<name>/<name>.qasm`, parsed as text only and normalized |

All generation was done with qiskit 2.6.1. Regenerating with other qiskit versions may change
gate counts. Regenerating with the scripts here reproduces the Qiskit/custom/MQT files
byte-for-byte after normalization.

## Circuits by category

### QFT / QPE

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) | depth |
|---|---|---|---|---|---|---|---|---|
| `qiskit_aqft_80.qasm` | Qiskit 2.6.1 | `QFT(80, approximation_degree=64, do_swaps=True)` (approximate QFT) | Apache-2.0 | 80 | 1120 | 0 | 1120 | 160 |
| `qiskit_qpe_random_u_42.qasm` | Qiskit 2.6.1 | hand-built QPE: 40 evaluation qubits, `UnitaryGate(U^(2^j)).control(1)` with U = 2-qubit `random_unitary(4, seed=21)` (powers via Schur decomposition), then `QFT(40, inverse=True)` | Apache-2.0 | 42 | 1200 | 0 | 1200 | 913 |
| `mqt_qpeinexact_60.qasm` | MQT Bench 2.3.0 | `get_benchmark_alg('qpeinexact', 60)` | MIT | 60 | 1799 | 0 | 1799 | 178 |

### arithmetic

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) | depth |
|---|---|---|---|---|---|---|---|---|
| `qiskit_vbe_adder_73.qasm` | Qiskit 2.6.1 | `VBERippleCarryAdder(24, kind='full')` | Apache-2.0 | 73 | 96 | 94 | 660 | 144 |
| `qiskit_draper_adder_64.qasm` | Qiskit 2.6.1 | `DraperQFTAdder(32, kind='fixed')` | Apache-2.0 | 64 | 1520 | 0 | 1520 | 158 |
| `qiskit_rgqft_multiplier_40.qasm` | Qiskit 2.6.1 | `RGQFTMultiplier(10)` | Apache-2.0 | 40 | 10380 | 0 | 10380 | 16510 |
| `qiskit_hrs_multiplier_41.qasm` | Qiskit 2.6.1 | `HRSCumulativeMultiplier(10)` | Apache-2.0 | 41 | 1800 | 1610 | 11460 | 5201 |
| `qasmbench_multiplier_75.qasm` | QASMBench | `large/multiplier_n75/multiplier_n75.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 75 | 870 | 1080 | 7350 | 1307 |

### QAOA / variational / QML

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) | depth |
|---|---|---|---|---|---|---|---|---|
| `qiskit_qaoa_3reg_64.qasm` | Qiskit 2.6.1 | `qaoa_ansatz(MaxCut on random 3-regular graph n=64, configuration model numpy seed=31, reps=3)`, params seed=31 | Apache-2.0 | 64 | 288 | 0 | 288 | 44 |
| `qiskit_qaoa_sk_40.qasm` | Qiskit 2.6.1 | `qaoa_ansatz(SK model n=40, J_ij=±1 seed=32, reps=2)`, params seed=32 | Apache-2.0 | 40 | 1560 | 0 | 1560 | 237 |
| `mqt_vqe_two_local_60.qasm` | MQT Bench 2.3.0 | `get_benchmark_alg('vqe_two_local', 60)` | MIT | 60 | 5310 | 0 | 5310 | 241 |
| `qasmbench_qugan_71.qasm` | QASMBench | `large/qugan_n71/qugan_n71.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 71 | 274 | 35 | 484 | 276 |

### Hamiltonian simulation (2D)

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) | depth |
|---|---|---|---|---|---|---|---|---|
| `qiskit_tfim_2d_trotter_49.qasm` | Qiskit 2.6.1 | `PauliEvolutionGate(2D TFIM 7x7 grid J=1 h=0.7, t=1, SuzukiTrotter(order=2, reps=4))` | Apache-2.0 | 49 | 672 | 0 | 672 | 392 |
| `qiskit_heisenberg_2d_trotter_64.qasm` | Qiskit 2.6.1 | `PauliEvolutionGate(2D Heisenberg 8x8 grid + staggered Z field 0.3, t=0.5, LieTrotter(reps=3))` | Apache-2.0 | 64 | 1680 | 0 | 1680 | 435 |

### quantum volume / random

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) | depth |
|---|---|---|---|---|---|---|---|---|
| `qiskit_quantum_volume_48.qasm` | Qiskit 2.6.1 | `QuantumVolume(48, depth=16, seed=41)` | Apache-2.0 | 48 | 1152 | 0 | 1152 | 112 |
| `qasmbench_qv_100.qasm` | QASMBench | `large/QV_n100/100.qasm` @ 357b942 (100 qubits, depth 100) | QASMBench license (BSD-style, © Battelle) | 100 | 15000 | 0 | 15000 | 700 |
| `custom_clifford_t_60.qasm` | custom (qiskit 2.6.1) | random Clifford+T: 60 layers of a random gate from {h,s,t,sdg,tdg} on every qubit + CX on a random perfect matching (all-to-all), numpy seed=61 | this repo | 60 | 1800 | 0 | 1800 | 120 |

### graph / W states, hidden linear function

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) | depth |
|---|---|---|---|---|---|---|---|---|
| `qiskit_graph_state_gnp_80.qasm` | Qiskit 2.6.1 | `GraphStateGate(G(n=80, p=0.05) rustworkx seed=51)` | Apache-2.0 | 80 | 167 | 0 | 167 | 23 |
| `qiskit_hidden_linear_function_60.qasm` | Qiskit 2.6.1 | `HiddenLinearFunction(random symmetric 60x60 0/1 matrix, numpy seed=52)` | Apache-2.0 | 60 | 875 | 0 | 875 | 100 |
| `qasmbench_wstate_76.qasm` | QASMBench | `large/wstate_n76/wstate_n76.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 76 | 150 | 0 | 150 | 152 |

## Candidates considered but not added

| candidate | reason |
|---|---|
| QASMBench `large/cc_n64` | mid-circuit measurement (`normalize_qasm` rejects) |
| QASMBench `large/square_root_n45`, `square_root_n60` | mid-circuit `reset`; also 14k–109k 2q |
| QASMBench `large/bwt_*`, `vqe_uccsd_n28`, `qft_n160/n320`, `multiplier_n350/n400`, `QAOA_3SAT_N100_p100` (13 MB) and other `QAOA_3SAT_*`, `QV_n1000` | far above the ~20k two-qubit-gate budget, or > 100 qubits |
| QASMBench `large/*` with > 100 qubits (`adder_n118`, `ghz_n127`, `swap_test_n115`, `wstate_n118`, `knn_n129`, `qugan_n111`, ...) | > 100 logical qubits (heavy-hex d=7 has 115; grid/line would exceed ~100) |
| QASMBench `large/quantum_telecloning_N1_M100_*` | OpenQASM 3 only, 101+ qubits |
| QASMBench `large/qft_n63`, `ghz_n40/n78`, `cat_*`, `bv_*`, `adder_n28/n64`, `ising_n34/n42/n66/n98` | near-duplicates of the synthetic `qft` / `ghz` / `bv` / `adder` (Cuccaro) / 1D `heisenberg` families |
| QASMBench `large/multiplier_n45`, `knn_n67`, `swap_test_n83`, `dnn_n51` | generated and passed checks; dropped as near-duplicates (`multiplier_n75`) or to keep the set ~20 (`knn`≈`swap_test`, shallow single-layer cswap/Toffoli structure) |
| MQT `ae` 48 | MQT generation failed (`ValueError: Input matrix is not unitary` from repeated matrix powers) |
| MQT `qwalk` 40 | 69 792 two-qubit gates |
| MQT `hrs_cumulative_multiplier` 41 | identical counts to `qiskit_hrs_multiplier_41` (same Qiskit class) |
| MQT `modular_adder` 64, `multiplier` 40, `graphstate` 90, `bmw_quark_cardinality` 64, `qnn` 50 | generated and passed checks; dropped to keep ~20 circuits and avoid near-duplicates (Draper adder, multipliers, graph state, VQE ansatz) / trivially small (`qnn`: 49 2q) |
| qiskit `efficient_su2(50, full)` | passed checks; near-duplicate of `mqt_vqe_two_local_60` |
| qiskit `PhaseEstimation(40, …)` | `QuantumCircuit.power(2^j)` repeats the circuit 2^j times — infeasible; replaced by the hand-built QPE above |

## Licenses

### QASMBench notice (reproduced as required for redistribution)

```
Copyright © 2020, Battelle Memorial Institute

1.Battelle Memorial Institute (hereinafter Battelle) hereby grants permission
to any person or entity lawfully obtaining a copy of this software and associated
documentation files (hereinafter “the Software”) to redistribute and use the
Software in source and binary forms, with or without modification.  Such person
or entity may use, copy, modify, merge, publish, distribute, sublicense, and/or
sell copies of the Software, and may permit others to do so, subject to the
following conditions:

- Redistributions of source code must retain the above copyright notice, this list
of conditions and the following disclaimers.

- Redistributions in binary form must reproduce the above copyright notice, this list
of conditions and the following disclaimer in the documentation and/or other materials
provided with the distribution.

- Other than as used herein, neither the name Battelle Memorial Institute or Battelle
may be used in any form whatsoever without the express written consent of Battelle.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY
EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES
OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT
SHALL BATTELLE OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.


NOTICE:

This material was prepared as an account of work sponsored by an agency of the United
States Government. Neither the United States Government nor the United States Department
of Energy, nor Battelle, nor any of their employees, nor any jurisdiction or organization
that has cooperated in the development of these materials, makes any warranty, express or
implied, or assumes any legal liability or responsibility for the accuracy, completeness,
or usefulness or any information, apparatus, product, software, or process disclosed, or
represents that its use would not infringe privately owned rights.

Reference herein to any specific commercial product, process, or service by trade name,
trademark, manufacturer, or otherwise does not necessarily constitute or imply its
endorsement, recommendation, or favoring by the United States Government or any agency
thereof, or Battelle Memorial Institute. The views and opinions of authors expressed
herein do not necessarily state or reflect those of the United States Government or
any agency thereof.



                    PACIFIC NORTHWEST NATIONAL LABORATORY
                         operated by BATTELLE for the
                      UNITED STATES DEPARTMENT OF ENERGY
                       under Contract DE-AC05-76RL01830
```

### MQT Bench (MIT)

```
MIT License

Copyright (c) 2023 - 2026 Chair for Design Automation, TUM
Copyright (c) 2025 - 2026 Munich Quantum Software Company GmbH

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Regenerating

The generation scripts are in `generators/`: `gen_qiskit_large.py` (Qiskit circuit library and the custom
circuits; needs qiskit 2.6.1 and scipy), `gen_mqt_large.py` (run in a separate virtual environment with
`pip install mqt.bench==2.3.0`) and `normalize_check.py` (normalises a file, checks that quspect, qiskit and
pytket can read it, and rejects mid-circuit measurements). The QASMBench files are taken from the `large/`
directory of the commit listed above and are only parsed as text.

```bash
python gen_qiskit_large.py OUT; mqtvenv/bin/python gen_mqt_large.py OUT
python -I normalize_check.py OUT/<name>.qasm compilation/qasm_large/<name>.qasm
```
