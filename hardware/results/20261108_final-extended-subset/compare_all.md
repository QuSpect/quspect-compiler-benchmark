# Re-run of the extended study with the final circuits (rounds: all) against the v0.6.0 circuits of 2026-11-07 (seed average unless stated)

535 jobs (535 completed), 6 rounds; mean standard deviation of one circuit between rounds 0.040. The baseline circuits are byte-identical to those of 2026-11-07; change of their metric between the two days: mean +0.102, mean absolute 0.103, maximum absolute 0.275 (55 circuits).

| Graph | Circuit | Input | Baseline | CZ quspect (v0.6.0 -> final) / baseline | v0.6.0: quspect / baseline, delta [CI] | verdict | final: quspect / baseline, delta [CI] | verdict | seed-0 verdict v0.6.0 -> final | rounds won (final) |
|---|---|---|---|---|---|:-:|---|:-:|:-:|--:|
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 65.0 -> 45.0 / 82.0 | 0.042 / 0.037, +0.005 [-0.008, +0.017] | 0 | 0.153 / 0.051, +0.102 [+0.072, +0.136] | + | 0 -> + | 6/6 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 65.0 -> 45.0 / 71.0 | 0.042 / 0.021, +0.021 [+0.014, +0.030] | + | 0.153 / 0.020, +0.133 [+0.103, +0.171] | + | + -> + | 6/6 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 65.0 -> 45.0 / 82.0 | 0.033 / 0.039, -0.006 [-0.025, +0.012] | 0 | 0.120 / 0.061, +0.059 [+0.029, +0.088] | + | 0 -> + | 5/6 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 65.0 -> 45.0 / 71.0 | 0.033 / 0.013, +0.020 [+0.015, +0.026] | + | 0.120 / 0.015, +0.105 [+0.075, +0.140] | + | + -> + | 6/6 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 41.0 -> 33.0 / 51.0 | 0.746 / 0.650, +0.095 [+0.019, +0.188] | + | 0.764 / 0.755, +0.009 [-0.008, +0.027] | 0 | + -> + | 5/6 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 41.0 -> 33.0 / 59.0 | 0.746 / 0.660, +0.086 [+0.047, +0.122] | + | 0.764 / 0.628, +0.136 [+0.121, +0.152] | + | + -> + | 6/6 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 29.0 -> 9.0 / 45.0 | 0.424 / 0.236, +0.188 [+0.168, +0.209] | + | 0.709 / 0.376, +0.333 [+0.303, +0.368] | + | + -> + | 6/6 |
| chain | Grover-3 | marked 101 | tket O2 | 29.0 -> 9.0 / 31.0 | 0.424 / 0.440, -0.016 [-0.124, +0.092] | 0 | 0.709 / 0.539, +0.170 [+0.123, +0.230] | + | 0 -> + | 6/6 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 29.0 -> 9.0 / 45.0 | 0.326 / 0.236, +0.090 [+0.049, +0.128] | + | 0.760 / 0.375, +0.385 [+0.354, +0.416] | + | + -> + | 6/6 |
| chain | Grover-3 | marked 110 | tket O2 | 29.0 -> 9.0 / 31.0 | 0.326 / 0.314, +0.012 [-0.093, +0.115] | 0 | 0.760 / 0.513, +0.247 [+0.192, +0.306] | + | 0 -> + | 6/6 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 33.0 -> 28.0 / 42.0 | 0.024 / 0.057, -0.033 [-0.062, -0.009] | − | 0.335 / 0.164, +0.171 [+0.109, +0.223] | + | − -> + | 6/6 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 33.0 -> 28.0 / 59.0 | 0.024 / 0.033, -0.009 [-0.015, -0.001] | − | 0.335 / 0.063, +0.272 [+0.199, +0.318] | + | − -> + | 6/6 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 33.0 -> 26.0 / 42.0 | 0.023 / 0.063, -0.040 [-0.084, -0.002] | − | 0.471 / 0.180, +0.291 [+0.228, +0.350] | + | − -> + | 6/6 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 33.0 -> 26.0 / 59.0 | 0.023 / 0.034, -0.011 [-0.017, -0.005] | − | 0.471 / 0.102, +0.369 [+0.342, +0.398] | + | − -> + | 6/6 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 58.0 -> 40.3 / 74.0 | 0.028 / 0.029, -0.000 [-0.022, +0.013] | 0 | 0.064 / 0.092, -0.028 [-0.039, -0.017] | − | + -> − | 0/6 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 58.0 -> 40.3 / 72.0 | 0.028 / 0.015, +0.013 [+0.006, +0.022] | + | 0.064 / 0.020, +0.044 [+0.033, +0.058] | + | + -> + | 6/6 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 58.0 -> 40.3 / 74.0 | 0.046 / 0.050, -0.004 [-0.029, +0.018] | 0 | 0.071 / 0.085, -0.014 [-0.021, -0.007] | − | + -> − | 0/6 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 58.0 -> 40.3 / 72.0 | 0.046 / 0.022, +0.023 [+0.014, +0.034] | + | 0.071 / 0.014, +0.057 [+0.049, +0.065] | + | + -> + | 6/6 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 29.0 -> 24.7 / 32.7 | 0.821 / 0.712, +0.110 [+0.059, +0.181] | + | 0.831 / 0.849, -0.019 [-0.034, -0.008] | − | + -> + | 0/6 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 29.0 -> 24.7 / 37.0 | 0.821 / 0.682, +0.139 [+0.071, +0.225] | + | 0.831 / 0.793, +0.038 [+0.021, +0.057] | + | + -> + | 6/6 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 28.3 -> 24.3 / 33.0 | 0.832 / 0.683, +0.150 [+0.073, +0.236] | + | 0.873 / 0.853, +0.020 [+0.007, +0.038] | + | + -> − | 6/6 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 28.3 -> 24.3 / 37.0 | 0.832 / 0.760, +0.072 [+0.047, +0.119] | + | 0.873 / 0.842, +0.031 [+0.014, +0.050] | + | + -> − | 6/6 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 29.0 -> 10.0 / 45.0 | 0.394 / 0.244, +0.150 [+0.105, +0.208] | + | 0.774 / 0.340, +0.433 [+0.420, +0.448] | + | + -> + | 6/6 |
| grid | Grover-3 | marked 101 | tket O2 | 29.0 -> 10.0 / 35.0 | 0.394 / 0.422, -0.028 [-0.165, +0.126] | 0 | 0.774 / 0.536, +0.237 [+0.208, +0.265] | + | 0 -> + | 6/6 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 29.0 -> 9.0 / 45.0 | 0.280 / 0.225, +0.055 [-0.003, +0.108] | 0 | 0.764 / 0.284, +0.480 [+0.453, +0.504] | + | + -> + | 6/6 |
| grid | Grover-3 | marked 110 | tket O2 | 29.0 -> 9.0 / 35.0 | 0.280 / 0.416, -0.136 [-0.209, -0.067] | − | 0.764 / 0.488, +0.276 [+0.252, +0.302] | + | − -> + | 6/6 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 26.3 -> 22.0 / 33.0 | 0.461 / 0.354, +0.107 [+0.062, +0.163] | + | 0.628 / 0.514, +0.114 [+0.095, +0.129] | + | + -> + | 6/6 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 26.3 -> 22.0 / 36.0 | 0.461 / 0.203, +0.258 [+0.207, +0.295] | + | 0.628 / 0.302, +0.326 [+0.305, +0.353] | + | + -> + | 6/6 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 26.3 -> 21.3 / 33.0 | 0.389 / 0.301, +0.088 [+0.038, +0.137] | + | 0.514 / 0.482, +0.032 [+0.007, +0.059] | + | 0 -> + | 5/6 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 26.3 -> 21.3 / 36.0 | 0.389 / 0.230, +0.159 [+0.086, +0.237] | + | 0.514 / 0.344, +0.171 [+0.119, +0.242] | + | 0 -> + | 6/6 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 22.0 -> 18.7 / 28.0 | 0.066 / 0.033, +0.034 [+0.009, +0.062] | + | 0.383 / 0.216, +0.167 [+0.122, +0.206] | + | + -> + | 6/6 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 22.0 -> 18.7 / 27.0 | 0.066 / 0.172, -0.105 [-0.222, +0.007] | 0 | 0.383 / 0.367, +0.016 [-0.042, +0.071] | 0 | 0 -> − | 4/6 |

## Tally (32 comparisons; two-sided BH recomputed within the 32)

| Seeds | Circuits | Baseline | higher | sig. + | sig. - | n.s. | BH + / - |
|---|---|---|--:|--:|--:|--:|---|
| seed average | v0.6.0 (2026-11-07) | Qiskit O3 | 11 | 9 | 2 | 5 | 9 / 2 |
| seed average | v0.6.0 (2026-11-07) | tket O2 | 10 | 9 | 3 | 4 | 9 / 3 |
| seed average | v0.6.0 (2026-11-07) | both | 21 | 18 | 5 | 9 | 18 / 5 |
| seed average | final | Qiskit O3 | 13 | 12 | 3 | 1 | 12 / 3 |
| seed average | final | tket O2 | 16 | 15 | 0 | 1 | 15 / 0 |
| seed average | final | both | 29 | 27 | 3 | 2 | 27 / 3 |
| seed 0 | v0.6.0 (2026-11-07) | Qiskit O3 | 11 | 11 | 2 | 3 | 9 / 2 |
| seed 0 | v0.6.0 (2026-11-07) | tket O2 | 10 | 8 | 3 | 5 | 8 / 3 |
| seed 0 | v0.6.0 (2026-11-07) | both | 21 | 19 | 5 | 8 | 17 / 5 |
| seed 0 | final | Qiskit O3 | 13 | 13 | 3 | 0 | 13 / 3 |
| seed 0 | final | tket O2 | 14 | 14 | 2 | 0 | 14 / 2 |
| seed 0 | final | both | 27 | 27 | 5 | 0 | 27 / 5 |

Back-to-back pairs within a round in which quspect is higher: final, against Qiskit 75/96, against tket 94/96; v0.6.0 on the same scenarios, against Qiskit 74/96, against tket 65/96.

Changes of the verdict (seed average):

- chain Adder-8 inputs seed 1 vs Qiskit O3: 0 -> +
- chain Adder-8 inputs seed 3 vs Qiskit O3: 0 -> +
- chain QAOA-8 3-regular graph seed 0 vs Qiskit O3: + -> 0
- chain Grover-3 marked 101 vs tket O2: 0 -> +
- chain Grover-3 marked 110 vs tket O2: 0 -> +
- chain Hidden-shift-6 shift 101101 vs Qiskit O3: − -> +
- chain Hidden-shift-6 shift 101101 vs tket O2: − -> +
- chain Hidden-shift-6 shift 011010 vs Qiskit O3: − -> +
- chain Hidden-shift-6 shift 011010 vs tket O2: − -> +
- grid Adder-8 inputs seed 1 vs Qiskit O3: 0 -> −
- grid Adder-8 inputs seed 3 vs Qiskit O3: 0 -> −
- grid QAOA-8 3-regular graph seed 0 vs Qiskit O3: + -> −
- grid Grover-3 marked 101 vs tket O2: 0 -> +
- grid Grover-3 marked 110 vs Qiskit O3: 0 -> +
- grid Grover-3 marked 110 vs tket O2: − -> +
