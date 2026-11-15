# Re-run of the extended study with the final circuits (rounds: A) against the v0.6.0 circuits of 2026-11-07 (seed average unless stated)

268 jobs (268 completed), 3 rounds; mean standard deviation of one circuit between rounds 0.039. The baseline circuits are byte-identical to those of 2026-11-07; change of their metric between the two days: mean +0.116, mean absolute 0.117, maximum absolute 0.339 (55 circuits).

| Graph | Circuit | Input | Baseline | CZ quspect (v0.6.0 -> final) / baseline | v0.6.0: quspect / baseline, delta [CI] | verdict | final: quspect / baseline, delta [CI] | verdict | seed-0 verdict v0.6.0 -> final | rounds won (final) |
|---|---|---|---|---|---|:-:|---|:-:|:-:|--:|
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 65.0 -> 45.0 / 82.0 | 0.042 / 0.037, +0.005 [-0.008, +0.017] | 0 | 0.191 / 0.056, +0.136 [+0.109, +0.173] | + | 0 -> + | 3/3 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 65.0 -> 45.0 / 71.0 | 0.042 / 0.021, +0.021 [+0.014, +0.030] | + | 0.191 / 0.024, +0.167 [+0.137, +0.215] | + | + -> + | 3/3 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 65.0 -> 45.0 / 82.0 | 0.033 / 0.039, -0.006 [-0.025, +0.012] | 0 | 0.152 / 0.068, +0.084 [+0.050, +0.107] | + | 0 -> + | 3/3 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 65.0 -> 45.0 / 71.0 | 0.033 / 0.013, +0.020 [+0.015, +0.026] | + | 0.152 / 0.017, +0.135 [+0.091, +0.179] | + | + -> + | 3/3 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 41.0 -> 33.0 / 51.0 | 0.746 / 0.650, +0.095 [+0.019, +0.188] | + | 0.786 / 0.789, -0.004 [-0.026, +0.012] | 0 | + -> 0 | 2/3 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 41.0 -> 33.0 / 59.0 | 0.746 / 0.660, +0.086 [+0.047, +0.122] | + | 0.786 / 0.662, +0.123 [+0.110, +0.136] | + | + -> + | 3/3 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 29.0 -> 9.0 / 45.0 | 0.424 / 0.236, +0.188 [+0.168, +0.209] | + | 0.712 / 0.411, +0.301 [+0.281, +0.319] | + | + -> + | 3/3 |
| chain | Grover-3 | marked 101 | tket O2 | 29.0 -> 9.0 / 31.0 | 0.424 / 0.440, -0.016 [-0.124, +0.092] | 0 | 0.712 / 0.573, +0.139 [+0.101, +0.194] | + | 0 -> + | 3/3 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 29.0 -> 9.0 / 45.0 | 0.326 / 0.236, +0.090 [+0.049, +0.128] | + | 0.758 / 0.394, +0.364 [+0.327, +0.404] | + | + -> + | 3/3 |
| chain | Grover-3 | marked 110 | tket O2 | 29.0 -> 9.0 / 31.0 | 0.326 / 0.314, +0.012 [-0.093, +0.115] | 0 | 0.758 / 0.550, +0.208 [+0.140, +0.265] | + | 0 -> + | 3/3 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 33.0 -> 28.0 / 42.0 | 0.024 / 0.057, -0.033 [-0.062, -0.009] | − | 0.296 / 0.187, +0.109 [+0.043, +0.155] | + | − -> + | 3/3 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 33.0 -> 28.0 / 59.0 | 0.024 / 0.033, -0.009 [-0.015, -0.001] | − | 0.296 / 0.073, +0.223 [+0.100, +0.298] | + | − -> + | 3/3 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 33.0 -> 26.0 / 42.0 | 0.023 / 0.063, -0.040 [-0.084, -0.002] | − | 0.448 / 0.232, +0.216 [+0.185, +0.244] | + | − -> + | 3/3 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 33.0 -> 26.0 / 59.0 | 0.023 / 0.034, -0.011 [-0.017, -0.005] | − | 0.448 / 0.110, +0.338 [+0.323, +0.352] | + | − -> + | 3/3 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 58.0 -> 40.3 / 74.0 | 0.028 / 0.029, -0.000 [-0.022, +0.013] | 0 | 0.080 / 0.098, -0.017 [-0.028, -0.006] | − | + -> − | 0/3 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 58.0 -> 40.3 / 72.0 | 0.028 / 0.015, +0.013 [+0.006, +0.022] | + | 0.080 / 0.027, +0.053 [+0.038, +0.074] | + | + -> + | 3/3 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 58.0 -> 40.3 / 74.0 | 0.046 / 0.050, -0.004 [-0.029, +0.018] | 0 | 0.074 / 0.093, -0.019 [-0.027, -0.011] | − | + -> − | 0/3 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 58.0 -> 40.3 / 72.0 | 0.046 / 0.022, +0.023 [+0.014, +0.034] | + | 0.074 / 0.017, +0.057 [+0.045, +0.071] | + | + -> + | 3/3 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 29.0 -> 24.7 / 32.7 | 0.821 / 0.712, +0.110 [+0.059, +0.181] | + | 0.842 / 0.851, -0.009 [-0.015, -0.001] | − | + -> + | 0/3 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 29.0 -> 24.7 / 37.0 | 0.821 / 0.682, +0.139 [+0.071, +0.225] | + | 0.842 / 0.815, +0.027 [+0.009, +0.059] | + | + -> + | 3/3 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 28.3 -> 24.3 / 33.0 | 0.832 / 0.683, +0.150 [+0.073, +0.236] | + | 0.890 / 0.868, +0.022 [+0.002, +0.045] | + | + -> − | 3/3 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 28.3 -> 24.3 / 37.0 | 0.832 / 0.760, +0.072 [+0.047, +0.119] | + | 0.890 / 0.843, +0.047 [+0.030, +0.071] | + | + -> 0 | 3/3 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 29.0 -> 10.0 / 45.0 | 0.394 / 0.244, +0.150 [+0.105, +0.208] | + | 0.783 / 0.350, +0.433 [+0.410, +0.462] | + | + -> + | 3/3 |
| grid | Grover-3 | marked 101 | tket O2 | 29.0 -> 10.0 / 35.0 | 0.394 / 0.422, -0.028 [-0.165, +0.126] | 0 | 0.783 / 0.547, +0.235 [+0.204, +0.260] | + | 0 -> + | 3/3 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 29.0 -> 9.0 / 45.0 | 0.280 / 0.225, +0.055 [-0.003, +0.108] | 0 | 0.779 / 0.291, +0.488 [+0.446, +0.516] | + | + -> + | 3/3 |
| grid | Grover-3 | marked 110 | tket O2 | 29.0 -> 9.0 / 35.0 | 0.280 / 0.416, -0.136 [-0.209, -0.067] | − | 0.779 / 0.517, +0.262 [+0.244, +0.279] | + | − -> + | 3/3 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 26.3 -> 22.0 / 33.0 | 0.461 / 0.354, +0.107 [+0.062, +0.163] | + | 0.635 / 0.511, +0.123 [+0.116, +0.131] | + | + -> + | 3/3 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 26.3 -> 22.0 / 36.0 | 0.461 / 0.203, +0.258 [+0.207, +0.295] | + | 0.635 / 0.326, +0.309 [+0.298, +0.320] | + | + -> + | 3/3 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 26.3 -> 21.3 / 33.0 | 0.389 / 0.301, +0.088 [+0.038, +0.137] | + | 0.511 / 0.475, +0.036 [+0.004, +0.074] | + | 0 -> + | 3/3 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 26.3 -> 21.3 / 36.0 | 0.389 / 0.230, +0.159 [+0.086, +0.237] | + | 0.511 / 0.324, +0.187 [+0.094, +0.337] | + | 0 -> + | 3/3 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 22.0 -> 18.7 / 28.0 | 0.066 / 0.033, +0.034 [+0.009, +0.062] | + | 0.397 / 0.246, +0.151 [+0.075, +0.202] | + | + -> 0 | 3/3 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 22.0 -> 18.7 / 27.0 | 0.066 / 0.172, -0.105 [-0.222, +0.007] | 0 | 0.397 / 0.394, +0.004 [-0.074, +0.062] | 0 | 0 -> − | 2/3 |

## Tally (32 comparisons; two-sided BH recomputed within the 32)

| Seeds | Circuits | Baseline | higher | sig. + | sig. - | n.s. | BH + / - |
|---|---|---|--:|--:|--:|--:|---|
| seed average | v0.6.0 (2026-11-07) | Qiskit O3 | 11 | 9 | 2 | 5 | 9 / 2 |
| seed average | v0.6.0 (2026-11-07) | tket O2 | 10 | 9 | 3 | 4 | 9 / 3 |
| seed average | v0.6.0 (2026-11-07) | both | 21 | 18 | 5 | 9 | 18 / 5 |
| seed average | final | Qiskit O3 | 12 | 12 | 3 | 1 | 12 / 3 |
| seed average | final | tket O2 | 16 | 15 | 0 | 1 | 15 / 0 |
| seed average | final | both | 28 | 27 | 3 | 2 | 27 / 3 |
| seed 0 | v0.6.0 (2026-11-07) | Qiskit O3 | 11 | 11 | 2 | 3 | 9 / 2 |
| seed 0 | v0.6.0 (2026-11-07) | tket O2 | 10 | 8 | 3 | 5 | 8 / 3 |
| seed 0 | v0.6.0 (2026-11-07) | both | 21 | 19 | 5 | 8 | 17 / 5 |
| seed 0 | final | Qiskit O3 | 13 | 11 | 3 | 2 | 11 / 3 |
| seed 0 | final | tket O2 | 15 | 14 | 1 | 1 | 14 / 1 |
| seed 0 | final | both | 28 | 25 | 4 | 3 | 25 / 4 |

Back-to-back pairs within a round in which quspect is higher: final, against Qiskit 38/48, against tket 47/48; v0.6.0 on the same scenarios, against Qiskit 74/96, against tket 65/96.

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
