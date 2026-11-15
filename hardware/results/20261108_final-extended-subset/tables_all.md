## Compiled circuits and success metric of each scenario (seed 0 / seed average)

| Graph | Circuit | Input | Compiler | CZ (s0/s1/s2) | depth (s0/s1/s2) | metric seed 0 [95% Wilson] | metric seed average |
|---|---|---|---|---|---|---|---|
| chain | Adder-8 | inputs seed 1 | quspect O3 | 45/45/45 | 72/72/72 | 0.153 [0.149, 0.158] | 0.153 |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.051 [0.048, 0.054] | 0.051 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 71/71/71 | 125/125/125 | 0.020 [0.018, 0.021] | 0.020 |
| chain | Adder-8 | inputs seed 3 | quspect O3 | 45/45/45 | 72/72/72 | 0.120 [0.116, 0.124] | 0.120 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.061 [0.058, 0.064] | 0.061 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 71/71/71 | 125/125/125 | 0.015 [0.014, 0.017] | 0.015 |
| chain | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 31/31/37 | 38/37/27 | 0.779 (Hellinger) | 0.764 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 51/51/51 | 44/42/42 | 0.754 (Hellinger) | 0.755 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 59/59/59 | 67/67/67 | 0.628 (Hellinger) | 0.628 |
| chain | Grover-3 | marked 101 | quspect O3 | 9/9/9 | 19/19/19 | 0.709 [0.703, 0.715] | 0.709 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.373 [0.366, 0.379] | 0.376 |
| chain | Grover-3 | marked 101 | tket O2 | 31/31/31 | 62/62/62 | 0.539 [0.533, 0.545] | 0.539 |
| chain | Grover-3 | marked 110 | quspect O3 | 9/9/9 | 19/19/19 | 0.760 [0.755, 0.765] | 0.760 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.373 [0.367, 0.379] | 0.375 |
| chain | Grover-3 | marked 110 | tket O2 | 31/31/31 | 62/62/62 | 0.513 [0.507, 0.519] | 0.513 |
| chain | Hidden-shift-6 | shift 101101 | quspect O3 | 28/28/28 | 42/42/42 | 0.335 [0.329, 0.341] | 0.335 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 42/42/42 | 51/51/54 | 0.158 [0.154, 0.163] | 0.164 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 59/59/59 | 83/83/83 | 0.063 [0.060, 0.066] | 0.063 |
| chain | Hidden-shift-6 | shift 011010 | quspect O3 | 26/26/26 | 39/39/39 | 0.471 [0.465, 0.478] | 0.471 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 42/42/42 | 52/52/55 | 0.188 [0.183, 0.193] | 0.180 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 59/59/59 | 83/83/83 | 0.102 [0.098, 0.106] | 0.102 |
| grid | Adder-8 | inputs seed 1 | quspect O3 | 43/39/39 | 79/73/67 | 0.040 [0.037, 0.042] | 0.064 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.114 [0.110, 0.118] | 0.092 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 72/72/72 | 114/114/114 | 0.020 [0.018, 0.021] | 0.020 |
| grid | Adder-8 | inputs seed 3 | quspect O3 | 43/40/38 | 77/73/66 | 0.078 [0.074, 0.081] | 0.071 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.115 [0.111, 0.119] | 0.085 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 72/72/72 | 114/114/114 | 0.014 [0.013, 0.016] | 0.014 |
| grid | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 25/24/25 | 27/31/21 | 0.907 (Hellinger) | 0.831 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 34/31/33 | 36/34/45 | 0.861 (Hellinger) | 0.849 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 37/37/37 | 41/41/41 | 0.793 (Hellinger) | 0.793 |
| grid | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 25/23/25 | 30/17/27 | 0.804 (Hellinger) | 0.873 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 33/33/33 | 37/42/42 | 0.857 (Hellinger) | 0.853 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 37/37/37 | 36/36/36 | 0.842 (Hellinger) | 0.842 |
| grid | Grover-3 | marked 101 | quspect O3 | 10/10/10 | 20/20/20 | 0.780 [0.775, 0.786] | 0.774 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.408 [0.401, 0.414] | 0.340 |
| grid | Grover-3 | marked 101 | tket O2 | 35/35/35 | 65/65/65 | 0.536 [0.530, 0.543] | 0.536 |
| grid | Grover-3 | marked 110 | quspect O3 | 9/9/9 | 19/19/19 | 0.754 [0.748, 0.759] | 0.764 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.325 [0.319, 0.331] | 0.284 |
| grid | Grover-3 | marked 110 | tket O2 | 35/35/35 | 65/65/65 | 0.488 [0.481, 0.494] | 0.488 |
| grid | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 22/22/22 | 31/31/31 | 0.669 [0.663, 0.675] | 0.628 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.482 [0.475, 0.488] | 0.514 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 36/36/36 | 55/55/55 | 0.302 [0.297, 0.308] | 0.302 |
| grid | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 22/20/22 | 31/30/31 | 0.613 [0.606, 0.619] | 0.514 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.524 [0.518, 0.530] | 0.482 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 36/36/36 | 55/55/55 | 0.344 [0.338, 0.350] | 0.344 |
| grid | Hidden-shift-6 | shift 011010 | quspect O3 | 22/17/17 | 37/30/30 | 0.203 [0.198, 0.208] | 0.383 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.132 [0.128, 0.137] | 0.216 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 27/27/27 | 41/41/41 | 0.367 [0.361, 0.373] | 0.367 |

## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% interval, one-sided p, two-sided BH at q = 0.05)

| Graph | Circuit | Input | Baseline | seed-average delta | 95% CI | p | verdict | BH | seed-0 delta | 95% CI | p | verdict | BH |
|---|---|---|---|--:|---|--:|---|---|--:|---|--:|---|---|
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | +0.102 | [+0.072, +0.136] | <5e-05 | **higher** | yes | +0.102 | [+0.072, +0.136] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 1 | tket O2 | +0.133 | [+0.103, +0.171] | <5e-05 | **higher** | yes | +0.133 | [+0.103, +0.171] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | +0.059 | [+0.029, +0.088] | 5.0e-05 | **higher** | yes | +0.059 | [+0.029, +0.087] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | tket O2 | +0.105 | [+0.075, +0.140] | <5e-05 | **higher** | yes | +0.105 | [+0.075, +0.140] | <5e-05 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.009 | [-0.008, +0.027] | 0.144 | n.s. | no | +0.025 | [+0.005, +0.050] | 9.2e-03 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.136 | [+0.121, +0.152] | <3e-04 | **higher** | yes | +0.151 | [+0.133, +0.174] | <3e-04 | **higher** | yes |
| chain | Grover-3 | marked 101 | Qiskit O3 | +0.333 | [+0.303, +0.368] | <5e-05 | **higher** | yes | +0.336 | [+0.302, +0.374] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | tket O2 | +0.170 | [+0.123, +0.230] | <5e-05 | **higher** | yes | +0.170 | [+0.123, +0.230] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | Qiskit O3 | +0.385 | [+0.354, +0.416] | <5e-05 | **higher** | yes | +0.387 | [+0.356, +0.419] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | tket O2 | +0.247 | [+0.192, +0.306] | <5e-05 | **higher** | yes | +0.247 | [+0.191, +0.306] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | +0.171 | [+0.109, +0.223] | <5e-05 | **higher** | yes | +0.176 | [+0.115, +0.227] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | +0.272 | [+0.199, +0.318] | <5e-05 | **higher** | yes | +0.272 | [+0.200, +0.319] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.291 | [+0.228, +0.350] | <5e-05 | **higher** | yes | +0.284 | [+0.218, +0.346] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | +0.369 | [+0.342, +0.398] | <5e-05 | **higher** | yes | +0.369 | [+0.342, +0.397] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | -0.028 | [-0.039, -0.017] | 1.000 | lower | yes | -0.075 | [-0.092, -0.058] | 1.000 | lower | yes |
| grid | Adder-8 | inputs seed 1 | tket O2 | +0.044 | [+0.033, +0.058] | <5e-05 | **higher** | yes | +0.020 | [+0.011, +0.030] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | -0.014 | [-0.021, -0.007] | 1.000 | lower | yes | -0.037 | [-0.052, -0.024] | 1.000 | lower | yes |
| grid | Adder-8 | inputs seed 3 | tket O2 | +0.057 | [+0.049, +0.065] | <5e-05 | **higher** | yes | +0.063 | [+0.048, +0.083] | <5e-05 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | -0.019 | [-0.034, -0.008] | 1.000 | lower | yes | +0.046 | [+0.033, +0.060] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.038 | [+0.021, +0.057] | <3e-04 | **higher** | yes | +0.114 | [+0.092, +0.136] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.020 | [+0.007, +0.038] | <3e-04 | **higher** | yes | -0.053 | [-0.075, -0.032] | 1.000 | lower | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.031 | [+0.014, +0.050] | 2.5e-04 | **higher** | yes | -0.037 | [-0.074, -0.002] | 0.981 | lower | yes |
| grid | Grover-3 | marked 101 | Qiskit O3 | +0.433 | [+0.420, +0.448] | <5e-05 | **higher** | yes | +0.373 | [+0.355, +0.395] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 101 | tket O2 | +0.237 | [+0.208, +0.265] | <5e-05 | **higher** | yes | +0.244 | [+0.216, +0.270] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 110 | Qiskit O3 | +0.480 | [+0.453, +0.504] | <5e-05 | **higher** | yes | +0.428 | [+0.412, +0.446] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 110 | tket O2 | +0.276 | [+0.252, +0.302] | <5e-05 | **higher** | yes | +0.266 | [+0.239, +0.294] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.114 | [+0.095, +0.129] | <5e-05 | **higher** | yes | +0.188 | [+0.153, +0.223] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.326 | [+0.305, +0.353] | <5e-05 | **higher** | yes | +0.367 | [+0.340, +0.397] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.032 | [+0.007, +0.059] | 1.6e-03 | **higher** | yes | +0.089 | [+0.063, +0.116] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.171 | [+0.119, +0.242] | <5e-05 | **higher** | yes | +0.269 | [+0.192, +0.373] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.167 | [+0.122, +0.206] | <5e-05 | **higher** | yes | +0.071 | [+0.021, +0.124] | 1.0e-04 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | +0.016 | [-0.042, +0.071] | 0.293 | n.s. | no | -0.164 | [-0.212, -0.115] | 1.000 | lower | yes |
