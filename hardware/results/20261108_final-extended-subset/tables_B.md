## Compiled circuits and success metric of each scenario (seed 0 / seed average)

| Graph | Circuit | Input | Compiler | CZ (s0/s1/s2) | depth (s0/s1/s2) | metric seed 0 [95% Wilson] | metric seed average |
|---|---|---|---|---|---|---|---|
| chain | Adder-8 | inputs seed 1 | quspect O3 | 45/45/45 | 72/72/72 | 0.115 [0.109, 0.121] | 0.115 |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.046 [0.042, 0.050] | 0.046 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 71/71/71 | 125/125/125 | 0.015 [0.013, 0.018] | 0.015 |
| chain | Adder-8 | inputs seed 3 | quspect O3 | 45/45/45 | 72/72/72 | 0.088 [0.083, 0.094] | 0.088 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.054 [0.050, 0.059] | 0.054 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 71/71/71 | 125/125/125 | 0.014 [0.012, 0.016] | 0.014 |
| chain | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 31/31/37 | 38/37/27 | 0.759 (Hellinger) | 0.735 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 51/51/51 | 44/42/42 | 0.715 (Hellinger) | 0.708 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 59/59/59 | 67/67/67 | 0.582 (Hellinger) | 0.582 |
| chain | Grover-3 | marked 101 | quspect O3 | 9/9/9 | 19/19/19 | 0.705 [0.697, 0.713] | 0.705 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.333 [0.325, 0.342] | 0.340 |
| chain | Grover-3 | marked 101 | tket O2 | 31/31/31 | 62/62/62 | 0.505 [0.496, 0.514] | 0.505 |
| chain | Grover-3 | marked 110 | quspect O3 | 9/9/9 | 19/19/19 | 0.762 [0.754, 0.770] | 0.762 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.350 [0.342, 0.359] | 0.355 |
| chain | Grover-3 | marked 110 | tket O2 | 31/31/31 | 62/62/62 | 0.476 [0.468, 0.485] | 0.476 |
| chain | Hidden-shift-6 | shift 101101 | quspect O3 | 28/28/28 | 42/42/42 | 0.374 [0.365, 0.383] | 0.374 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 42/42/42 | 51/51/54 | 0.140 [0.134, 0.146] | 0.141 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 59/59/59 | 83/83/83 | 0.054 [0.050, 0.058] | 0.054 |
| chain | Hidden-shift-6 | shift 011010 | quspect O3 | 26/26/26 | 39/39/39 | 0.495 [0.486, 0.504] | 0.495 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 42/42/42 | 52/52/55 | 0.132 [0.126, 0.138] | 0.128 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 59/59/59 | 83/83/83 | 0.094 [0.089, 0.100] | 0.094 |
| grid | Adder-8 | inputs seed 1 | quspect O3 | 43/39/39 | 79/73/67 | 0.036 [0.032, 0.039] | 0.047 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.104 [0.099, 0.110] | 0.086 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 72/72/72 | 114/114/114 | 0.012 [0.010, 0.014] | 0.012 |
| grid | Adder-8 | inputs seed 3 | quspect O3 | 43/40/38 | 77/73/66 | 0.071 [0.067, 0.076] | 0.068 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.102 [0.096, 0.107] | 0.077 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 72/72/72 | 114/114/114 | 0.012 [0.010, 0.014] | 0.012 |
| grid | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 25/24/25 | 27/31/21 | 0.886 (Hellinger) | 0.806 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 34/31/33 | 36/34/45 | 0.851 (Hellinger) | 0.839 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 37/37/37 | 41/41/41 | 0.758 (Hellinger) | 0.758 |
| grid | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 25/23/25 | 30/17/27 | 0.746 (Hellinger) | 0.840 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 33/33/33 | 37/42/42 | 0.816 (Hellinger) | 0.816 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 37/37/37 | 36/36/36 | 0.826 (Hellinger) | 0.826 |
| grid | Grover-3 | marked 101 | quspect O3 | 10/10/10 | 20/20/20 | 0.771 [0.764, 0.779] | 0.764 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.389 [0.380, 0.398] | 0.331 |
| grid | Grover-3 | marked 101 | tket O2 | 35/35/35 | 65/65/65 | 0.525 [0.516, 0.534] | 0.525 |
| grid | Grover-3 | marked 110 | quspect O3 | 9/9/9 | 19/19/19 | 0.735 [0.727, 0.743] | 0.749 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.303 [0.295, 0.311] | 0.278 |
| grid | Grover-3 | marked 110 | tket O2 | 35/35/35 | 65/65/65 | 0.459 [0.450, 0.468] | 0.459 |
| grid | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 22/22/22 | 31/31/31 | 0.658 [0.649, 0.666] | 0.621 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.506 [0.497, 0.515] | 0.516 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 36/36/36 | 55/55/55 | 0.279 [0.271, 0.287] | 0.279 |
| grid | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 22/20/22 | 31/30/31 | 0.620 [0.611, 0.628] | 0.517 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.526 [0.517, 0.535] | 0.489 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 36/36/36 | 55/55/55 | 0.363 [0.355, 0.372] | 0.363 |
| grid | Hidden-shift-6 | shift 011010 | quspect O3 | 22/17/17 | 37/30/30 | 0.149 [0.143, 0.155] | 0.368 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.113 [0.107, 0.119] | 0.186 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 27/27/27 | 41/41/41 | 0.340 [0.331, 0.348] | 0.340 |

## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% interval, one-sided p, two-sided BH at q = 0.05)

| Graph | Circuit | Input | Baseline | seed-average delta | 95% CI | p | verdict | BH | seed-0 delta | 95% CI | p | verdict | BH |
|---|---|---|---|--:|---|--:|---|---|--:|---|--:|---|---|
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | +0.069 | [+0.055, +0.086] | <5e-05 | **higher** | yes | +0.069 | [+0.055, +0.086] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 1 | tket O2 | +0.100 | [+0.085, +0.112] | <5e-05 | **higher** | yes | +0.100 | [+0.085, +0.112] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | +0.034 | [+0.001, +0.065] | 0.020 | **higher** | yes | +0.034 | [+0.002, +0.065] | 0.018 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | tket O2 | +0.074 | [+0.063, +0.089] | <5e-05 | **higher** | yes | +0.074 | [+0.063, +0.089] | <5e-05 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.027 | [+0.011, +0.042] | 2.5e-04 | **higher** | yes | +0.044 | [+0.017, +0.075] | <3e-04 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.153 | [+0.138, +0.170] | <3e-04 | **higher** | yes | +0.177 | [+0.161, +0.194] | <3e-04 | **higher** | yes |
| chain | Grover-3 | marked 101 | Qiskit O3 | +0.366 | [+0.337, +0.404] | <5e-05 | **higher** | yes | +0.372 | [+0.340, +0.411] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | tket O2 | +0.201 | [+0.139, +0.303] | <5e-05 | **higher** | yes | +0.201 | [+0.139, +0.303] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | Qiskit O3 | +0.407 | [+0.368, +0.440] | <5e-05 | **higher** | yes | +0.412 | [+0.374, +0.444] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | tket O2 | +0.286 | [+0.233, +0.370] | <5e-05 | **higher** | yes | +0.286 | [+0.233, +0.371] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | +0.233 | [+0.218, +0.247] | <5e-05 | **higher** | yes | +0.234 | [+0.216, +0.254] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | +0.320 | [+0.311, +0.330] | <5e-05 | **higher** | yes | +0.320 | [+0.311, +0.330] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.367 | [+0.354, +0.379] | <5e-05 | **higher** | yes | +0.363 | [+0.345, +0.381] | <5e-05 | **higher** | yes |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | +0.401 | [+0.382, +0.421] | <5e-05 | **higher** | yes | +0.401 | [+0.381, +0.421] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | -0.039 | [-0.049, -0.031] | 1.000 | lower | yes | -0.069 | [-0.097, -0.049] | 1.000 | lower | yes |
| grid | Adder-8 | inputs seed 1 | tket O2 | +0.036 | [+0.027, +0.048] | <5e-05 | **higher** | yes | +0.024 | [+0.013, +0.038] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | -0.009 | [-0.017, -0.002] | 0.996 | lower | yes | -0.031 | [-0.043, -0.018] | 1.000 | lower | yes |
| grid | Adder-8 | inputs seed 3 | tket O2 | +0.056 | [+0.048, +0.065] | <5e-05 | **higher** | yes | +0.059 | [+0.047, +0.077] | <5e-05 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | -0.033 | [-0.054, -0.015] | 1.000 | lower | yes | +0.035 | [+0.020, +0.051] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.048 | [+0.032, +0.061] | <3e-04 | **higher** | yes | +0.128 | [+0.108, +0.149] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.024 | [+0.007, +0.048] | 1.0e-03 | **higher** | yes | -0.070 | [-0.106, -0.042] | 1.000 | lower | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.014 | [-0.002, +0.029] | 0.050 | n.s. | no | -0.080 | [-0.111, -0.053] | 1.000 | lower | yes |
| grid | Grover-3 | marked 101 | Qiskit O3 | +0.433 | [+0.425, +0.441] | <5e-05 | **higher** | yes | +0.383 | [+0.353, +0.420] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 101 | tket O2 | +0.239 | [+0.187, +0.286] | <5e-05 | **higher** | yes | +0.246 | [+0.199, +0.286] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 110 | Qiskit O3 | +0.471 | [+0.432, +0.498] | <5e-05 | **higher** | yes | +0.432 | [+0.407, +0.462] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 110 | tket O2 | +0.290 | [+0.244, +0.324] | <5e-05 | **higher** | yes | +0.276 | [+0.221, +0.317] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.105 | [+0.074, +0.133] | <5e-05 | **higher** | yes | +0.152 | [+0.123, +0.180] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.342 | [+0.305, +0.385] | <5e-05 | **higher** | yes | +0.379 | [+0.338, +0.424] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.028 | [-0.002, +0.074] | 0.045 | n.s. | no | +0.093 | [+0.067, +0.124] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.154 | [+0.136, +0.175] | <5e-05 | **higher** | yes | +0.256 | [+0.237, +0.277] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.183 | [+0.124, +0.217] | <5e-05 | **higher** | yes | +0.036 | [+0.016, +0.062] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | +0.029 | [-0.078, +0.101] | 0.258 | n.s. | no | -0.191 | [-0.241, -0.154] | 1.000 | lower | yes |
