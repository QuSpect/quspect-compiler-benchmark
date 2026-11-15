## Compiled circuits and success metric of each scenario (seed 0 / seed average)

| Graph | Circuit | Input | Compiler | CZ (s0/s1/s2) | depth (s0/s1/s2) | metric seed 0 [95% Wilson] | metric seed average |
|---|---|---|---|---|---|---|---|
| chain | Adder-8 | inputs seed 1 | quspect O3 | 45/45/45 | 72/72/72 | 0.191 [0.184, 0.198] | 0.191 |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.056 [0.052, 0.060] | 0.056 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 71/71/71 | 125/125/125 | 0.024 [0.021, 0.027] | 0.024 |
| chain | Adder-8 | inputs seed 3 | quspect O3 | 45/45/45 | 72/72/72 | 0.152 [0.146, 0.159] | 0.152 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.068 [0.064, 0.073] | 0.068 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 71/71/71 | 125/125/125 | 0.017 [0.015, 0.019] | 0.017 |
| chain | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 31/31/37 | 38/37/27 | 0.793 (Hellinger) | 0.786 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 51/51/51 | 44/42/42 | 0.783 (Hellinger) | 0.789 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 59/59/59 | 67/67/67 | 0.662 (Hellinger) | 0.662 |
| chain | Grover-3 | marked 101 | quspect O3 | 9/9/9 | 19/19/19 | 0.712 [0.704, 0.720] | 0.712 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.412 [0.403, 0.420] | 0.411 |
| chain | Grover-3 | marked 101 | tket O2 | 31/31/31 | 62/62/62 | 0.573 [0.564, 0.582] | 0.573 |
| chain | Grover-3 | marked 110 | quspect O3 | 9/9/9 | 19/19/19 | 0.758 [0.750, 0.765] | 0.758 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.395 [0.387, 0.404] | 0.394 |
| chain | Grover-3 | marked 110 | tket O2 | 31/31/31 | 62/62/62 | 0.550 [0.541, 0.558] | 0.550 |
| chain | Hidden-shift-6 | shift 101101 | quspect O3 | 28/28/28 | 42/42/42 | 0.296 [0.288, 0.304] | 0.296 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 42/42/42 | 51/51/54 | 0.177 [0.170, 0.184] | 0.187 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 59/59/59 | 83/83/83 | 0.073 [0.068, 0.077] | 0.073 |
| chain | Hidden-shift-6 | shift 011010 | quspect O3 | 26/26/26 | 39/39/39 | 0.448 [0.439, 0.457] | 0.448 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 42/42/42 | 52/52/55 | 0.243 [0.235, 0.251] | 0.232 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 59/59/59 | 83/83/83 | 0.110 [0.105, 0.116] | 0.110 |
| grid | Adder-8 | inputs seed 1 | quspect O3 | 43/39/39 | 79/73/67 | 0.044 [0.040, 0.047] | 0.080 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.124 [0.118, 0.130] | 0.098 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 72/72/72 | 114/114/114 | 0.027 [0.024, 0.030] | 0.027 |
| grid | Adder-8 | inputs seed 3 | quspect O3 | 43/40/38 | 77/73/66 | 0.084 [0.079, 0.089] | 0.074 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.129 [0.123, 0.135] | 0.093 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 72/72/72 | 114/114/114 | 0.017 [0.015, 0.019] | 0.017 |
| grid | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 25/24/25 | 27/31/21 | 0.915 (Hellinger) | 0.842 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 34/31/33 | 36/34/45 | 0.863 (Hellinger) | 0.851 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 37/37/37 | 41/41/41 | 0.815 (Hellinger) | 0.815 |
| grid | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 25/23/25 | 30/17/27 | 0.846 (Hellinger) | 0.890 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 33/33/33 | 37/42/42 | 0.879 (Hellinger) | 0.868 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 37/37/37 | 36/36/36 | 0.843 (Hellinger) | 0.843 |
| grid | Grover-3 | marked 101 | quspect O3 | 10/10/10 | 20/20/20 | 0.789 [0.782, 0.797] | 0.783 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.426 [0.418, 0.435] | 0.350 |
| grid | Grover-3 | marked 101 | tket O2 | 35/35/35 | 65/65/65 | 0.547 [0.539, 0.556] | 0.547 |
| grid | Grover-3 | marked 110 | quspect O3 | 9/9/9 | 19/19/19 | 0.772 [0.765, 0.780] | 0.779 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.348 [0.339, 0.356] | 0.291 |
| grid | Grover-3 | marked 110 | tket O2 | 35/35/35 | 65/65/65 | 0.517 [0.508, 0.526] | 0.517 |
| grid | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 22/22/22 | 31/31/31 | 0.680 [0.672, 0.689] | 0.635 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.457 [0.448, 0.466] | 0.511 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 36/36/36 | 55/55/55 | 0.326 [0.318, 0.334] | 0.326 |
| grid | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 22/20/22 | 31/30/31 | 0.606 [0.597, 0.614] | 0.511 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.521 [0.513, 0.530] | 0.475 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 36/36/36 | 55/55/55 | 0.324 [0.316, 0.333] | 0.324 |
| grid | Hidden-shift-6 | shift 011010 | quspect O3 | 22/17/17 | 37/30/30 | 0.258 [0.250, 0.265] | 0.397 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.152 [0.146, 0.159] | 0.246 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 27/27/27 | 41/41/41 | 0.394 [0.385, 0.403] | 0.394 |

## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% interval, one-sided p, two-sided BH at q = 0.05)

| Graph | Circuit | Input | Baseline | seed-average delta | 95% CI | p | verdict | BH | seed-0 delta | 95% CI | p | verdict | BH |
|---|---|---|---|--:|---|--:|---|---|--:|---|--:|---|---|
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | +0.136 | [+0.109, +0.173] | <5e-05 | **higher** | yes | +0.136 | [+0.109, +0.173] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 1 | tket O2 | +0.167 | [+0.137, +0.215] | <5e-05 | **higher** | yes | +0.167 | [+0.137, +0.216] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | +0.084 | [+0.050, +0.107] | <5e-05 | **higher** | yes | +0.084 | [+0.050, +0.107] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | tket O2 | +0.135 | [+0.091, +0.179] | <5e-05 | **higher** | yes | +0.135 | [+0.091, +0.180] | <5e-05 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | -0.004 | [-0.026, +0.012] | 0.654 | n.s. | no | +0.011 | [-0.014, +0.033] | 0.186 | n.s. | no |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.123 | [+0.110, +0.136] | <3e-04 | **higher** | yes | +0.131 | [+0.118, +0.144] | <3e-04 | **higher** | yes |
| chain | Grover-3 | marked 101 | Qiskit O3 | +0.301 | [+0.281, +0.319] | <5e-05 | **higher** | yes | +0.301 | [+0.277, +0.323] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | tket O2 | +0.139 | [+0.101, +0.194] | <5e-05 | **higher** | yes | +0.139 | [+0.101, +0.194] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | Qiskit O3 | +0.364 | [+0.327, +0.404] | <5e-05 | **higher** | yes | +0.362 | [+0.328, +0.400] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | tket O2 | +0.208 | [+0.140, +0.265] | <5e-05 | **higher** | yes | +0.208 | [+0.140, +0.264] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | +0.109 | [+0.043, +0.155] | <5e-05 | **higher** | yes | +0.119 | [+0.046, +0.174] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | +0.223 | [+0.100, +0.298] | <5e-05 | **higher** | yes | +0.223 | [+0.101, +0.298] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.216 | [+0.185, +0.244] | <5e-05 | **higher** | yes | +0.205 | [+0.170, +0.232] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | +0.338 | [+0.323, +0.352] | <5e-05 | **higher** | yes | +0.338 | [+0.323, +0.352] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | -0.017 | [-0.028, -0.006] | 1.000 | lower | yes | -0.080 | [-0.099, -0.055] | 1.000 | lower | yes |
| grid | Adder-8 | inputs seed 1 | tket O2 | +0.053 | [+0.038, +0.074] | <5e-05 | **higher** | yes | +0.016 | [+0.005, +0.031] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | -0.019 | [-0.027, -0.011] | 1.000 | lower | yes | -0.044 | [-0.067, -0.021] | 1.000 | lower | yes |
| grid | Adder-8 | inputs seed 3 | tket O2 | +0.057 | [+0.045, +0.071] | <5e-05 | **higher** | yes | +0.067 | [+0.045, +0.104] | <5e-05 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | -0.009 | [-0.015, -0.001] | 0.991 | lower | yes | +0.052 | [+0.035, +0.076] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.027 | [+0.009, +0.059] | 2.5e-04 | **higher** | yes | +0.100 | [+0.077, +0.128] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.022 | [+0.002, +0.045] | 9.5e-03 | **higher** | yes | -0.033 | [-0.046, -0.018] | 1.000 | lower | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.047 | [+0.030, +0.071] | <3e-04 | **higher** | yes | +0.003 | [-0.020, +0.024] | 0.400 | n.s. | no |
| grid | Grover-3 | marked 101 | Qiskit O3 | +0.433 | [+0.410, +0.462] | <5e-05 | **higher** | yes | +0.363 | [+0.348, +0.379] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 101 | tket O2 | +0.235 | [+0.204, +0.260] | <5e-05 | **higher** | yes | +0.242 | [+0.205, +0.271] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 110 | Qiskit O3 | +0.488 | [+0.446, +0.516] | <5e-05 | **higher** | yes | +0.425 | [+0.407, +0.442] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 110 | tket O2 | +0.262 | [+0.244, +0.279] | <5e-05 | **higher** | yes | +0.255 | [+0.235, +0.274] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.123 | [+0.116, +0.131] | <5e-05 | **higher** | yes | +0.223 | [+0.197, +0.254] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.309 | [+0.298, +0.320] | <5e-05 | **higher** | yes | +0.355 | [+0.328, +0.388] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.036 | [+0.004, +0.074] | 8.1e-03 | **higher** | yes | +0.084 | [+0.046, +0.133] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.187 | [+0.094, +0.337] | <5e-05 | **higher** | yes | +0.281 | [+0.143, +0.500] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.151 | [+0.075, +0.202] | <5e-05 | **higher** | yes | +0.106 | [-0.000, +0.167] | 0.027 | n.s. | no |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | +0.004 | [-0.074, +0.062] | 0.419 | n.s. | no | -0.136 | [-0.221, -0.073] | 1.000 | lower | yes |
