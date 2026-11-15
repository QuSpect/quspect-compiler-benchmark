# External / standard benchmark circuits

42 circuits (5–25 logical qubits) added so the compilation benchmark is not tuned only to
the 7 synthetic families in `circuits.py` (GHZ, BV, QFT, 3-regular QAOA, 1D Heisenberg,
random, Cuccaro adder). Near-duplicates of those families were deliberately left out.

Every file is the output of `compilation.circuits.normalize_qasm` (final measurements and
barriers removed, non-`INPUT_GATES` gates translated by qiskit `transpile(optimization_level=0)`),
saved as a single `qreg q[n]` with no classical registers. Each file was checked to load in
quspect (`quspect.ir.qasm2_loads`), qiskit and pytket (`circuit_from_qasm_str`), and to contain
no `measure`/`reset`.

Columns: **2q** = two-qubit gates in the normalized file; **ccx** = Toffolis kept as `ccx`
(allowed input gate); **2q (ccx→6 cx)** = 2q + 6·ccx, a rough "after decomposition" size.

Naming: `<source>_<name>_<qubits>.qasm`.

## Sources and versions

| source | version | license | how obtained |
|---|---|---|---|
| Qiskit circuit library (`qiskit.circuit.library`) | qiskit 2.6.1 | Apache-2.0 | generated locally with fixed seeds (parameters listed below); parameterized ansätze bound to `numpy.random.default_rng(seed).uniform(-π, π)` |
| custom | qiskit 2.6.1 | this repo | hand-written textbook constructions (hidden shift, Simon) built with qiskit, fixed numpy seeds |
| [MQT Bench](https://github.com/cda-tum/mqt-bench) | `mqt.bench` 2.3.0 (PyPI) | MIT | `mqt.bench.get_benchmark_alg(name, n)` (algorithm level, unoptimized; MQT binds parameters with `default_rng(10)`), then qiskit O0 to a broad gate set before normalization |
| [QASMBench](https://github.com/pnnl/QASMBench) | commit `357b942396d5c2b7cbc1c229c585a6ef5ccaebac` (2025-01-19) | QASMBench license (BSD-style, © 2020 Battelle Memorial Institute; notice reproduced below) | upstream `<dir>/<name>/<name>.qasm` (not the `_transpiled` variant), normalized |

All generation was done with qiskit 2.6.1 (benchmark venv; MQT Bench in a separate venv also
with qiskit 2.6.1). Regenerating with other qiskit versions may change gate counts.

## Circuits by category

### arithmetic

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) |
|---|---|---|---|---|---|---|---|
| `qiskit_draper_adder_12.qasm` | Qiskit circuit library 2.6.1 | `DraperQFTAdder(6, kind='fixed')` | Apache-2.0 | 12 | 51 | 0 | 51 |
| `qiskit_exact_reciprocal_7.qasm` | Qiskit circuit library 2.6.1 | `ExactReciprocal(6, scaling=0.25)` | Apache-2.0 | 7 | 64 | 0 | 64 |
| `qiskit_hrs_multiplier_13.qasm` | Qiskit circuit library 2.6.1 | `HRSCumulativeMultiplier(3)` | Apache-2.0 | 13 | 162 | 147 | 1044 |
| `qiskit_poly_pauli_rot_9.qasm` | Qiskit circuit library 2.6.1 | `PolynomialPauliRotations(8, coeffs=[0.1,0.5,-0.3,0.2])` | Apache-2.0 | 9 | 1128 | 56 | 1464 |
| `qiskit_rgqft_multiplier_12.qasm` | Qiskit circuit library 2.6.1 | `RGQFTMultiplier(3)` | Apache-2.0 | 12 | 300 | 0 | 300 |
| `qiskit_vbe_adder_13.qasm` | Qiskit circuit library 2.6.1 | `VBERippleCarryAdder(4, kind='full')` | Apache-2.0 | 13 | 16 | 14 | 100 |
| `qiskit_weighted_adder_16.qasm` | Qiskit circuit library 2.6.1 | `WeightedAdder(6, weights=[1,2,3,5,7,11])` | Apache-2.0 | 16 | 458 | 34 | 662 |
| `mqt_modular_adder_12.qasm` | MQT Bench | `get_benchmark_alg('modular_adder', 12)` (random params, rng seed 10) | MIT | 12 | 83 | 0 | 83 |
| `mqt_multiplier_12.qasm` | MQT Bench | `get_benchmark_alg('multiplier', 12)` (random params, rng seed 10) | MIT | 12 | 196 | 30 | 376 |
| `qasmbench_bigadder_18.qasm` | QASMBench | `medium/bigadder_n18/bigadder_n18.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 18 | 34 | 16 | 130 |
| `qasmbench_multiplier_15.qasm` | QASMBench | `medium/multiplier_n15/multiplier_n15.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 15 | 30 | 36 | 246 |
| `qasmbench_qf21_15.qasm` | QASMBench | `medium/qf21_n15/qf21_n15.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 15 | 91 | 4 | 115 |

### QPE / amplitude estimation / HHL

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) |
|---|---|---|---|---|---|---|---|
| `qiskit_qpe_random_u_8.qasm` | Qiskit circuit library 2.6.1 | `PhaseEstimation(6, 2-qubit random_unitary(4, seed=7))` | Apache-2.0 | 8 | 1023 | 189 | 2157 |
| `mqt_ae_8.qasm` | MQT Bench | `get_benchmark_alg('ae', 8)` (random params, rng seed 10) | MIT | 8 | 41 | 0 | 41 |
| `mqt_hhl_6.qasm` | MQT Bench | `get_benchmark_alg('hhl', 6)` (random params, rng seed 10) | MIT | 6 | 28 | 0 | 28 |
| `mqt_qpeexact_10.qasm` | MQT Bench | `get_benchmark_alg('qpeexact', 10)` (random params, rng seed 10) | MIT | 10 | 47 | 0 | 47 |
| `mqt_qpeinexact_12.qasm` | MQT Bench | `get_benchmark_alg('qpeinexact', 12)` (random params, rng seed 10) | MIT | 12 | 71 | 0 | 71 |
| `qasmbench_qpe_9.qasm` | QASMBench | `small/qpe_n9/qpe_n9.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 9 | 31 | 2 | 43 |

### Grover / oracles / multi-controlled

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) |
|---|---|---|---|---|---|---|---|
| `mqt_grover_7.qasm` | MQT Bench | `get_benchmark_alg('grover', 7)` (random params, rng seed 10) | MIT | 7 | 618 | 0 | 618 |
| `qasmbench_qram_20.qasm` | QASMBench | `medium/qram_n20/qram_n20.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 20 | 16 | 20 | 136 |
| `qasmbench_sat_11.qasm` | QASMBench | `medium/sat_n11/sat_n11.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 11 | 0 | 42 | 252 |

### variational / QAOA / QNN

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) |
|---|---|---|---|---|---|---|---|
| `qiskit_efficient_su2_circular_16.qasm` | Qiskit circuit library 2.6.1 | `efficient_su2(16, reps=3, entanglement='circular'), params seed=2` | Apache-2.0 | 16 | 48 | 0 | 48 |
| `qiskit_excitation_preserving_10.qasm` | Qiskit circuit library 2.6.1 | `excitation_preserving(10, reps=2, entanglement='linear', mode='iswap'), params seed=3` | Apache-2.0 | 10 | 36 | 0 | 36 |
| `qiskit_qaoa_sk_10.qasm` | Qiskit circuit library 2.6.1 | `qaoa_ansatz(SK model n=10, J_ij=+-1 seed=6, reps=2), params seed=6` | Apache-2.0 | 10 | 90 | 0 | 90 |
| `qiskit_real_amplitudes_full_12.qasm` | Qiskit circuit library 2.6.1 | `real_amplitudes(12, reps=3, entanglement='full'), params U(-pi,pi) seed=1` | Apache-2.0 | 12 | 198 | 0 | 198 |
| `qiskit_zz_feature_map_full_10.qasm` | Qiskit circuit library 2.6.1 | `zz_feature_map(10, reps=2, entanglement='full'), params seed=5` | Apache-2.0 | 10 | 180 | 0 | 180 |
| `mqt_bmw_quark_cardinality_16.qasm` | MQT Bench | `get_benchmark_alg('bmw_quark_cardinality', 16)` (random params, rng seed 10) | MIT | 16 | 90 | 0 | 90 |
| `mqt_qnn_12.qasm` | MQT Bench | `get_benchmark_alg('qnn', 12)` (random params, rng seed 10) | MIT | 12 | 11 | 0 | 11 |
| `qasmbench_dnn_16.qasm` | QASMBench | `medium/dnn_n16/dnn_n16.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 16 | 384 | 0 | 384 |

### quantum volume / random / IQP

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) |
|---|---|---|---|---|---|---|---|
| `qiskit_iqp_12.qasm` | Qiskit circuit library 2.6.1 | `random_iqp(12, seed=12)` | Apache-2.0 | 12 | 50 | 0 | 50 |
| `qiskit_quantum_volume_12.qasm` | Qiskit circuit library 2.6.1 | `QuantumVolume(12, depth=12, seed=11)` | Apache-2.0 | 12 | 216 | 0 | 216 |

### Hamiltonian simulation / walks

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) |
|---|---|---|---|---|---|---|---|
| `qiskit_heisenberg_2d_trotter_9.qasm` | Qiskit circuit library 2.6.1 | `PauliEvolutionGate(2D Heisenberg 3x3 grid + staggered Z field 0.3, t=0.5, LieTrotter(reps=4))` | Apache-2.0 | 9 | 240 | 0 | 240 |
| `qiskit_tfim_2d_trotter_12.qasm` | Qiskit circuit library 2.6.1 | `PauliEvolutionGate(2D TFIM 3x4 grid J=1 h=0.7, t=1, SuzukiTrotter(order=2, reps=3))` | Apache-2.0 | 12 | 102 | 0 | 102 |
| `qiskit_xy_dipolar_trotter_10.qasm` | Qiskit circuit library 2.6.1 | `PauliEvolutionGate(XY ring n=10 + dipolar 1/r^3 ZZ, t=1, LieTrotter(reps=2))` | Apache-2.0 | 10 | 152 | 0 | 152 |
| `mqt_qwalk_8.qasm` | MQT Bench | `get_benchmark_alg('qwalk', 8)` (random params, rng seed 10) | MIT | 8 | 1212 | 6 | 1248 |

### graph state / hidden structure / state prep / QEC

| file | source | generator / upstream | license | qubits | 2q | ccx | 2q (ccx→6 cx) |
|---|---|---|---|---|---|---|---|
| `custom_hidden_shift_16.qasm` | custom (qiskit 2.6.1) | hidden shift, inner-product bent function, n=16, secret shift numpy seed=15 | this repo | 16 | 16 | 0 | 16 |
| `custom_simon_16.qasm` | custom (qiskit 2.6.1) | Simon's algorithm, n=8 input + 8 output, secret numpy seed=16, output scrambled by 16 random CX | this repo | 16 | 29 | 0 | 29 |
| `qiskit_graph_state_gnp_16.qasm` | Qiskit circuit library 2.6.1 | `GraphStateGate(G(n=16, p=0.25) rustworkx seed=13)` | Apache-2.0 | 16 | 27 | 0 | 27 |
| `qiskit_hidden_linear_function_14.qasm` | Qiskit circuit library 2.6.1 | `HiddenLinearFunction(random symmetric 14x14 0/1 matrix, numpy seed=14)` | Apache-2.0 | 14 | 54 | 0 | 54 |
| `mqt_wstate_20.qasm` | MQT Bench | `get_benchmark_alg('wstate', 20)` (random params, rng seed 10) | MIT | 20 | 38 | 0 | 38 |
| `qasmbench_swap_test_25.qasm` | QASMBench | `medium/swap_test_n25/swap_test_n25.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 25 | 24 | 12 | 96 |
| `qasmbench_qec9xz_17.qasm` | QASMBench | `medium/qec9xz_n17/qec9xz_n17.qasm` @ 357b942 | QASMBench license (BSD-style, © Battelle) | 17 | 32 | 0 | 32 |


## Candidates considered but not added

| candidate | reason |
|---|---|
| QASMBench `medium/cc_n12`, `medium/seca_n11` | mid-circuit measurement (`normalize_qasm` rejects) |
| QASMBench `medium/square_root_n18` | mid-circuit `reset` (not an allowed input gate) |
| QASMBench `small/vqe_uccsd_n6`, `small/vqe_uccsd_n8` (also `_transpiled`) | malformed upstream: `measure q[..]` refers to undeclared register `q` (qiskit parse error) |
| QASMBench `medium/hhl_n14`, `vqe_n24`, `factor247_n15`, `bwt_n21`, `small/hhl_n10` | far above the ~5k two-qubit-gate budget (1.4–85 MB QASM) |
| QASMBench `knn_n25` | same structure and gate counts as `swap_test_n25` |
| QASMBench `ising_n26`, `ising_n10` | 1D nearest-neighbour Trotter, near-duplicate of `heisenberg` family |
| QASMBench `simon_n6`, `sat_n7`, `pea_n5`, `multiply_n13`, `lpn_n5` | tiny / duplicate of a larger circuit already included |
| QASMBench `bv`, `ghz_state`, `cat_state`, `qft`, `wstate_n27`; MQT `bv`, `dj`, `ghz`, `qft`, `qftentangled`, `qaoa`, `randomcircuit`, `cdkm_ripple_carry_adder` | near-duplicates of existing families (or of `mqt_wstate_20`) |
| MQT dynamic / QEC (`dynamic_qft`, `ghz_dynamic`, `iqpe`, Steane/Shor codes), `shor` | mid-circuit measurement or too large |
| MQT `vqe_two_local`, `vqe_su2`, `bmw_quark_copula`; qiskit `pauli_two_design`, `grover` (MCX oracle) | near-duplicates of included ansatz/Grover circuits |
| qiskit `IntegerComparator`, `QuadraticForm` | generated and passed checks; dropped to keep the set ~40 |
| qiskit `PhaseEstimation` with a 3-qubit unitary | ~11k two-qubit gates; replaced by a 2-qubit unitary |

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

The generation scripts are in `generators/`: `gen_qiskit.py` (Qiskit circuit library and the custom circuits;
needs qiskit 2.6.1), `gen_mqt.py` (run in a separate virtual environment with `pip install mqt.bench==2.3.0`) and
`normalize_check.py` (normalises a file and checks that quspect, qiskit and pytket can read it). The QASMBench
files are taken from the commit listed above and are only parsed as text. Regenerating with another qiskit
version may change the gate counts.
