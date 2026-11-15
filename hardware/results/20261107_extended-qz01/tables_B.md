## Compiled circuits and success metric of each scenario (seed 0 / seed average)

| Graph | Circuit | Input | Compiler | CZ (s0/s1/s2) | depth (s0/s1/s2) | metric seed 0 [95% Wilson] | metric seed average |
|---|---|---|---|---|---|---|---|
| chain | BV-10 | secret 111111111 | quspect O3 | 16/16/16 | 22/22/22 | 0.230 [0.222, 0.237] | 0.149 |
| chain | BV-10 | secret 111111111 | Qiskit O3 | 30/30/30 | 60/60/60 | 0.000 [0.000, 0.000] | 0.000 |
| chain | BV-10 | secret 111111111 | tket O2 | 25/25/25 | 48/48/48 | 0.024 [0.021, 0.027] | 0.024 |
| chain | BV-10 | secret 110101111 | quspect O3 | 12/12/12 | 18/18/18 | 0.345 [0.336, 0.353] | 0.329 |
| chain | BV-10 | secret 110101111 | Qiskit O3 | 25/22/25 | 44/38/39 | 0.029 [0.026, 0.032] | 0.022 |
| chain | BV-10 | secret 110101111 | tket O2 | 14/14/14 | 28/28/28 | 0.116 [0.110, 0.122] | 0.116 |
| chain | IQFT-6 | x = 101101 | quspect O3 | 40/40/40 | 48/48/48 | 0.187 [0.180, 0.194] | 0.187 |
| chain | IQFT-6 | x = 101101 | Qiskit O3 | 57/63/63 | 69/84/77 | 0.028 [0.025, 0.031] | 0.041 |
| chain | IQFT-6 | x = 101101 | tket O2 | 45/45/45 | 53/53/53 | 0.058 [0.054, 0.062] | 0.058 |
| chain | IQFT-6 | x = 110010 | quspect O3 | 40/40/40 | 48/48/48 | 0.138 [0.132, 0.144] | 0.138 |
| chain | IQFT-6 | x = 110010 | Qiskit O3 | 57/63/63 | 69/84/77 | 0.067 [0.062, 0.071] | 0.088 |
| chain | IQFT-6 | x = 110010 | tket O2 | 45/45/45 | 53/53/53 | 0.044 [0.041, 0.048] | 0.044 |
| chain | Adder-8 | inputs seed 1 | quspect O3 | 65/65/65 | 115/115/115 | 0.027 [0.024, 0.030] | 0.030 |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.023 [0.020, 0.026] | 0.023 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 71/71/71 | 125/125/125 | 0.009 [0.007, 0.011] | 0.009 |
| chain | Adder-8 | inputs seed 3 | quspect O3 | 65/65/65 | 115/115/115 | 0.022 [0.019, 0.025] | 0.028 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.022 [0.020, 0.025] | 0.022 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 71/71/71 | 125/125/125 | 0.007 [0.006, 0.009] | 0.007 |
| chain | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 41/41/41 | 31/30/31 | 0.746 (Hellinger) | 0.735 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 51/51/51 | 44/42/42 | 0.577 (Hellinger) | 0.578 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 59/59/59 | 67/67/67 | 0.661 (Hellinger) | 0.661 |
| chain | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 41/41/41 | 42/42/42 | 0.680 (Hellinger) | 0.673 |
| chain | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 57/58/57 | 58/65/60 | 0.619 (Hellinger) | 0.621 |
| chain | QAOA-8 | 3-regular graph seed 1 | tket O2 | 63/63/63 | 82/82/82 | 0.629 (Hellinger) | 0.629 |
| chain | GHZ-10 (tree) | random tree seed 3 | quspect O3 | 12/12/12 | 13/13/13 | 0.231 [0.224, 0.239] | 0.232 |
| chain | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | 19/22/18 | 19/23/22 | 0.363 [0.355, 0.372] | 0.247 |
| chain | GHZ-10 (tree) | random tree seed 3 | tket O2 | 16/16/16 | 21/21/21 | 0.247 [0.239, 0.254] | 0.247 |
| chain | GHZ-10 (tree) | random tree seed 11 | quspect O3 | 18/18/18 | 28/28/30 | 0.188 [0.181, 0.195] | 0.196 |
| chain | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | 22/22/22 | 31/31/31 | 0.135 [0.129, 0.141] | 0.142 |
| chain | GHZ-10 (tree) | random tree seed 11 | tket O2 | 42/42/42 | 51/51/51 | 0.068 [0.063, 0.072] | 0.068 |
| chain | Grover-3 | marked 101 | quspect O3 | 29/29/29 | 58/58/58 | 0.414 [0.405, 0.423] | 0.414 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.239 [0.231, 0.247] | 0.236 |
| chain | Grover-3 | marked 101 | tket O2 | 31/31/31 | 62/62/62 | 0.440 [0.431, 0.449] | 0.440 |
| chain | Grover-3 | marked 110 | quspect O3 | 29/29/29 | 59/59/59 | 0.334 [0.325, 0.342] | 0.334 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.237 [0.230, 0.245] | 0.221 |
| chain | Grover-3 | marked 110 | tket O2 | 31/31/31 | 62/62/62 | 0.311 [0.302, 0.319] | 0.311 |
| chain | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 31/31/31 | 40/40/40 | 0.460 [0.451, 0.469] | 0.460 |
| chain | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 45/45/45 | 63/65/61 | 0.356 [0.347, 0.364] | 0.366 |
| chain | QFT-adder-6 | a = 3, b = 6 | tket O2 | 48/48/48 | 73/73/73 | 0.276 [0.268, 0.284] | 0.276 |
| chain | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 31/31/31 | 40/40/40 | 0.383 [0.374, 0.392] | 0.383 |
| chain | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 45/45/45 | 63/65/61 | 0.298 [0.290, 0.306] | 0.298 |
| chain | QFT-adder-6 | a = 5, b = 7 | tket O2 | 48/48/48 | 73/73/73 | 0.228 [0.220, 0.235] | 0.228 |
| chain | W-8 (tree) | n = 8 | quspect O3 | 20/20/20 | 19/19/19 | 0.547 [0.538, 0.556] | 0.538 |
| chain | W-8 (tree) | n = 8 | Qiskit O3 | 20/20/23 | 19/19/25 | 0.403 [0.394, 0.412] | 0.387 |
| chain | W-8 (tree) | n = 8 | tket O2 | 20/20/20 | 19/19/19 | 0.479 [0.470, 0.488] | 0.479 |
| chain | W-8 (tree) | n = 7 | quspect O3 | 15/15/15 | 19/19/18 | 0.647 [0.639, 0.656] | 0.663 |
| chain | W-8 (tree) | n = 7 | Qiskit O3 | 15/15/15 | 19/19/19 | 0.624 [0.615, 0.632] | 0.600 |
| chain | W-8 (tree) | n = 7 | tket O2 | 15/15/15 | 19/19/19 | 0.617 [0.608, 0.626] | 0.617 |
| chain | Hidden-shift-6 | shift 101101 | quspect O3 | 33/33/33 | 48/48/48 | 0.030 [0.027, 0.033] | 0.030 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 42/42/42 | 51/51/54 | 0.075 [0.071, 0.080] | 0.067 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 59/59/59 | 83/83/83 | 0.036 [0.033, 0.039] | 0.036 |
| chain | Hidden-shift-6 | shift 011010 | quspect O3 | 33/33/33 | 49/49/49 | 0.028 [0.025, 0.031] | 0.028 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 42/42/42 | 52/52/55 | 0.033 [0.030, 0.036] | 0.032 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 59/59/59 | 83/83/83 | 0.037 [0.034, 0.041] | 0.037 |
| grid | BV-10 | secret 111111111 | quspect O3 | 13/11/12 | 21/19/21 | 0.015 [0.013, 0.017] | 0.018 |
| grid | BV-10 | secret 111111111 | Qiskit O3 | 18/15/15 | 30/24/23 | 0.008 [0.006, 0.010] | 0.010 |
| grid | BV-10 | secret 111111111 | tket O2 | 24/24/24 | 31/31/31 | 0.002 [0.001, 0.003] | 0.002 |
| grid | BV-10 | secret 110101111 | quspect O3 | 10/8/9 | 14/13/17 | 0.191 [0.184, 0.198] | 0.139 |
| grid | BV-10 | secret 110101111 | Qiskit O3 | 10/10/10 | 16/15/16 | 0.127 [0.121, 0.133] | 0.126 |
| grid | BV-10 | secret 110101111 | tket O2 | 16/16/16 | 27/27/27 | 0.012 [0.010, 0.014] | 0.012 |
| grid | IQFT-6 | x = 101101 | quspect O3 | 35/35/35 | 49/49/49 | 0.208 [0.201, 0.216] | 0.189 |
| grid | IQFT-6 | x = 101101 | Qiskit O3 | 45/45/45 | 70/69/70 | 0.058 [0.054, 0.062] | 0.051 |
| grid | IQFT-6 | x = 101101 | tket O2 | 51/51/51 | 88/88/88 | 0.025 [0.023, 0.028] | 0.025 |
| grid | IQFT-6 | x = 110010 | quspect O3 | 35/35/35 | 49/49/49 | 0.208 [0.201, 0.215] | 0.206 |
| grid | IQFT-6 | x = 110010 | Qiskit O3 | 45/45/45 | 70/69/70 | 0.091 [0.086, 0.097] | 0.094 |
| grid | IQFT-6 | x = 110010 | tket O2 | 51/51/51 | 88/88/88 | 0.046 [0.042, 0.050] | 0.046 |
| grid | Adder-8 | inputs seed 1 | quspect O3 | 58/58/58 | 103/107/107 | 0.037 [0.034, 0.041] | 0.019 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.013 [0.011, 0.015] | 0.012 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 72/72/72 | 114/114/114 | 0.009 [0.008, 0.011] | 0.009 |
| grid | Adder-8 | inputs seed 3 | quspect O3 | 58/58/58 | 103/107/107 | 0.086 [0.082, 0.092] | 0.052 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.064 [0.060, 0.069] | 0.055 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 72/72/72 | 114/114/114 | 0.031 [0.028, 0.034] | 0.031 |
| grid | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 29/28/30 | 27/25/21 | 0.792 (Hellinger) | 0.801 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 34/31/33 | 36/34/45 | 0.738 (Hellinger) | 0.720 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 37/37/37 | 41/41/41 | 0.696 (Hellinger) | 0.696 |
| grid | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 29/27/29 | 29/20/28 | 0.830 (Hellinger) | 0.814 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 33/33/33 | 37/42/42 | 0.699 (Hellinger) | 0.684 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 37/37/37 | 36/36/36 | 0.721 (Hellinger) | 0.721 |
| grid | GHZ-10 (tree) | random tree seed 3 | quspect O3 | 9/9/9 | 11/11/11 | 0.265 [0.257, 0.273] | 0.265 |
| grid | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | 9/9/9 | 12/12/12 | 0.259 [0.251, 0.267] | 0.259 |
| grid | GHZ-10 (tree) | random tree seed 3 | tket O2 | 9/9/9 | 12/12/12 | 0.286 [0.278, 0.294] | 0.286 |
| grid | GHZ-10 (tree) | random tree seed 11 | quspect O3 | 10/10/10 | 14/13/13 | 0.394 [0.385, 0.403] | 0.279 |
| grid | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | 12/13/12 | 15/17/15 | 0.203 [0.196, 0.210] | 0.200 |
| grid | GHZ-10 (tree) | random tree seed 11 | tket O2 | 15/15/15 | 19/19/19 | 0.210 [0.203, 0.217] | 0.210 |
| grid | Grover-3 | marked 101 | quspect O3 | 29/29/29 | 58/58/58 | 0.445 [0.437, 0.454] | 0.462 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.291 [0.283, 0.299] | 0.299 |
| grid | Grover-3 | marked 101 | tket O2 | 35/35/35 | 65/65/65 | 0.396 [0.388, 0.405] | 0.396 |
| grid | Grover-3 | marked 110 | quspect O3 | 29/29/29 | 59/59/59 | 0.309 [0.301, 0.317] | 0.326 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.272 [0.264, 0.280] | 0.306 |
| grid | Grover-3 | marked 110 | tket O2 | 35/35/35 | 65/65/65 | 0.394 [0.386, 0.403] | 0.394 |
| grid | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 26/26/27 | 37/37/38 | 0.433 [0.424, 0.442] | 0.482 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.318 [0.310, 0.326] | 0.374 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 36/36/36 | 55/55/55 | 0.185 [0.179, 0.193] | 0.185 |
| grid | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 26/26/27 | 36/36/38 | 0.278 [0.270, 0.287] | 0.386 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.352 [0.344, 0.361] | 0.331 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 36/36/36 | 55/55/55 | 0.177 [0.171, 0.184] | 0.177 |
| grid | W-8 (tree) | n = 8 | quspect O3 | 14/14/14 | 13/13/13 | 0.539 [0.530, 0.548] | 0.539 |
| grid | W-8 (tree) | n = 8 | Qiskit O3 | 14/14/14 | 13/13/13 | 0.395 [0.386, 0.404] | 0.395 |
| grid | W-8 (tree) | n = 8 | tket O2 | 14/14/14 | 13/13/13 | 0.412 [0.403, 0.420] | 0.412 |
| grid | W-8 (tree) | n = 7 | quspect O3 | 12/12/12 | 12/12/12 | 0.617 [0.608, 0.626] | 0.617 |
| grid | W-8 (tree) | n = 7 | Qiskit O3 | 12/12/12 | 13/13/13 | 0.386 [0.377, 0.395] | 0.386 |
| grid | W-8 (tree) | n = 7 | tket O2 | 12/12/12 | 13/13/13 | 0.465 [0.456, 0.474] | 0.465 |
| grid | Hidden-shift-6 | shift 101101 | quspect O3 | 22/22/22 | 37/37/37 | 0.054 [0.050, 0.059] | 0.054 |
| grid | Hidden-shift-6 | shift 101101 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.053 [0.049, 0.057] | 0.052 |
| grid | Hidden-shift-6 | shift 101101 | tket O2 | 27/27/27 | 41/41/41 | 0.141 [0.134, 0.147] | 0.141 |
| grid | Hidden-shift-6 | shift 011010 | quspect O3 | 22/22/22 | 37/37/37 | 0.070 [0.065, 0.075] | 0.070 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.033 [0.030, 0.036] | 0.033 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 27/27/27 | 41/41/41 | 0.091 [0.086, 0.096] | 0.091 |

## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% interval, one-sided p, two-sided BH at q = 0.05)

| Graph | Circuit | Input | Baseline | seed-average delta | 95% CI | p | verdict | BH | seed-0 delta | 95% CI | p | verdict | BH |
|---|---|---|---|--:|---|--:|---|---|--:|---|--:|---|---|
| chain | BV-10 | secret 111111111 | Qiskit O3 | +0.149 | [+0.139, +0.157] | <5e-05 | **higher** | yes | +0.230 | [+0.191, +0.258] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 111111111 | tket O2 | +0.125 | [+0.110, +0.139] | <5e-05 | **higher** | yes | +0.206 | [+0.176, +0.230] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 110101111 | Qiskit O3 | +0.307 | [+0.271, +0.341] | <5e-05 | **higher** | yes | +0.316 | [+0.222, +0.371] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 110101111 | tket O2 | +0.213 | [+0.101, +0.297] | <5e-05 | **higher** | yes | +0.229 | [+0.057, +0.333] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 101101 | Qiskit O3 | +0.146 | [+0.117, +0.179] | <5e-05 | **higher** | yes | +0.159 | [+0.126, +0.197] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 101101 | tket O2 | +0.129 | [+0.107, +0.155] | <5e-05 | **higher** | yes | +0.129 | [+0.107, +0.155] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 110010 | Qiskit O3 | +0.050 | [+0.037, +0.062] | <5e-05 | **higher** | yes | +0.071 | [+0.059, +0.083] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 110010 | tket O2 | +0.093 | [+0.082, +0.104] | <5e-05 | **higher** | yes | +0.093 | [+0.082, +0.104] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | +0.007 | [-0.001, +0.014] | 0.044 | n.s. | no | +0.004 | [-0.004, +0.011] | 0.158 | n.s. | no |
| chain | Adder-8 | inputs seed 1 | tket O2 | +0.021 | [+0.014, +0.029] | <5e-05 | **higher** | yes | +0.018 | [+0.008, +0.026] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | +0.006 | [-0.006, +0.015] | 0.166 | n.s. | no | -0.000 | [-0.006, +0.006] | 0.556 | n.s. | no |
| chain | Adder-8 | inputs seed 3 | tket O2 | +0.020 | [+0.013, +0.028] | <5e-05 | **higher** | yes | +0.014 | [+0.010, +0.019] | <5e-05 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.157 | [-0.012, +0.283] | 0.035 | n.s. | no | +0.169 | [+0.052, +0.262] | <3e-04 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.074 | [-0.015, +0.151] | 0.038 | n.s. | no | +0.085 | [+0.037, +0.164] | <3e-04 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.052 | [-0.059, +0.118] | 0.155 | n.s. | no | +0.061 | [+0.026, +0.096] | <3e-04 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.044 | [-0.077, +0.091] | 0.244 | n.s. | no | +0.052 | [-0.002, +0.067] | 0.028 | n.s. | no |
| chain | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | -0.014 | [-0.067, +0.026] | 0.728 | n.s. | no | -0.132 | [-0.217, -0.069] | 1.000 | lower | yes |
| chain | GHZ-10 (tree) | random tree seed 3 | tket O2 | -0.014 | [-0.063, +0.068] | 0.743 | n.s. | no | -0.015 | [-0.072, +0.080] | 0.741 | n.s. | no |
| chain | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | +0.053 | [+0.022, +0.086] | <5e-05 | **higher** | yes | +0.053 | [+0.016, +0.083] | <5e-05 | **higher** | yes |
| chain | GHZ-10 (tree) | random tree seed 11 | tket O2 | +0.128 | [+0.026, +0.291] | <5e-05 | **higher** | yes | +0.121 | [+0.019, +0.259] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | Qiskit O3 | +0.178 | [+0.151, +0.209] | <5e-05 | **higher** | yes | +0.175 | [+0.147, +0.208] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | tket O2 | -0.026 | [-0.125, +0.042] | 0.712 | n.s. | no | -0.026 | [-0.125, +0.042] | 0.717 | n.s. | no |
| chain | Grover-3 | marked 110 | Qiskit O3 | +0.113 | [+0.085, +0.137] | <5e-05 | **higher** | yes | +0.096 | [+0.075, +0.115] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | tket O2 | +0.023 | [-0.121, +0.142] | 0.362 | n.s. | no | +0.023 | [-0.122, +0.141] | 0.361 | n.s. | no |
| chain | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.094 | [-0.120, +0.229] | 0.241 | n.s. | no | +0.104 | [-0.131, +0.249] | 0.235 | n.s. | no |
| chain | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.184 | [+0.072, +0.250] | <5e-05 | **higher** | yes | +0.184 | [+0.073, +0.249] | <5e-05 | **higher** | yes |
| chain | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.085 | [+0.008, +0.132] | 3.4e-03 | **higher** | yes | +0.085 | [-0.037, +0.157] | 0.038 | n.s. | no |
| chain | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.155 | [+0.127, +0.181] | <5e-05 | **higher** | yes | +0.155 | [+0.127, +0.181] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 8 | Qiskit O3 | +0.152 | [+0.096, +0.244] | <5e-05 | **higher** | yes | +0.144 | [+0.075, +0.239] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 8 | tket O2 | +0.059 | [+0.028, +0.083] | <5e-05 | **higher** | yes | +0.068 | [+0.041, +0.098] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 7 | Qiskit O3 | +0.063 | [-0.009, +0.195] | 0.235 | n.s. | no | +0.024 | [-0.038, +0.112] | 0.299 | n.s. | no |
| chain | W-8 (tree) | n = 7 | tket O2 | +0.046 | [-0.082, +0.236] | 0.294 | n.s. | no | +0.030 | [-0.128, +0.244] | 0.381 | n.s. | no |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | -0.037 | [-0.096, +0.000] | 0.973 | n.s. | no | -0.045 | [-0.114, -0.004] | 0.999 | lower | yes |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | -0.006 | [-0.017, +0.007] | 0.823 | n.s. | no | -0.006 | [-0.017, +0.007] | 0.815 | n.s. | no |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | -0.003 | [-0.010, +0.003] | 0.836 | n.s. | no | -0.004 | [-0.011, +0.002] | 0.921 | n.s. | no |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | -0.009 | [-0.019, +0.001] | 0.961 | n.s. | no | -0.009 | [-0.019, +0.001] | 0.960 | n.s. | no |
| grid | BV-10 | secret 111111111 | Qiskit O3 | +0.008 | [+0.005, +0.011] | <5e-05 | **higher** | yes | +0.007 | [+0.003, +0.012] | 2.5e-04 | **higher** | yes |
| grid | BV-10 | secret 111111111 | tket O2 | +0.016 | [+0.004, +0.026] | <5e-05 | **higher** | yes | +0.013 | [+0.005, +0.019] | <5e-05 | **higher** | yes |
| grid | BV-10 | secret 110101111 | Qiskit O3 | +0.013 | [-0.008, +0.030] | 0.109 | n.s. | no | +0.064 | [+0.025, +0.097] | <5e-05 | **higher** | yes |
| grid | BV-10 | secret 110101111 | tket O2 | +0.127 | [+0.118, +0.139] | <5e-05 | **higher** | yes | +0.179 | [+0.164, +0.195] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 101101 | Qiskit O3 | +0.138 | [+0.125, +0.154] | <5e-05 | **higher** | yes | +0.151 | [+0.133, +0.172] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 101101 | tket O2 | +0.164 | [+0.156, +0.172] | <5e-05 | **higher** | yes | +0.183 | [+0.164, +0.199] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 110010 | Qiskit O3 | +0.112 | [+0.052, +0.165] | <5e-05 | **higher** | yes | +0.117 | [+0.016, +0.180] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 110010 | tket O2 | +0.160 | [+0.076, +0.220] | <5e-05 | **higher** | yes | +0.162 | [+0.031, +0.238] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | +0.007 | [-0.002, +0.013] | 0.038 | n.s. | no | +0.024 | [+0.009, +0.035] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | tket O2 | +0.010 | [+0.002, +0.017] | 1.2e-03 | **higher** | yes | +0.028 | [+0.015, +0.041] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | -0.003 | [-0.040, +0.019] | 0.669 | n.s. | no | +0.022 | [-0.010, +0.045] | 0.064 | n.s. | no |
| grid | Adder-8 | inputs seed 3 | tket O2 | +0.021 | [+0.013, +0.032] | <5e-05 | **higher** | yes | +0.056 | [+0.039, +0.080] | <5e-05 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.081 | [+0.024, +0.140] | <3e-04 | **higher** | yes | +0.054 | [+0.013, +0.084] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.104 | [+0.046, +0.158] | <3e-04 | **higher** | yes | +0.096 | [+0.040, +0.139] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.130 | [+0.009, +0.227] | <3e-04 | **higher** | yes | +0.131 | [-0.033, +0.284] | 0.036 | n.s. | no |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.093 | [+0.036, +0.193] | <3e-04 | **higher** | yes | +0.109 | [+0.010, +0.217] | 2.0e-03 | **higher** | yes |
| grid | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | +0.006 | [-0.009, +0.022] | 0.218 | n.s. | no | +0.006 | [-0.009, +0.022] | 0.214 | n.s. | no |
| grid | GHZ-10 (tree) | random tree seed 3 | tket O2 | -0.021 | [-0.085, +0.075] | 0.736 | n.s. | no | -0.021 | [-0.085, +0.075] | 0.737 | n.s. | no |
| grid | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | +0.079 | [+0.027, +0.113] | <5e-05 | **higher** | yes | +0.191 | [+0.014, +0.306] | 1.2e-03 | **higher** | yes |
| grid | GHZ-10 (tree) | random tree seed 11 | tket O2 | +0.069 | [+0.034, +0.124] | <5e-05 | **higher** | yes | +0.184 | [+0.150, +0.219] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 101 | Qiskit O3 | +0.163 | [+0.068, +0.278] | <5e-05 | **higher** | yes | +0.155 | [-0.021, +0.297] | 0.038 | n.s. | no |
| grid | Grover-3 | marked 101 | tket O2 | +0.065 | [-0.203, +0.284] | 0.268 | n.s. | no | +0.049 | [-0.257, +0.293] | 0.368 | n.s. | no |
| grid | Grover-3 | marked 110 | Qiskit O3 | +0.020 | [-0.062, +0.077] | 0.263 | n.s. | no | +0.037 | [-0.031, +0.154] | 0.298 | n.s. | no |
| grid | Grover-3 | marked 110 | tket O2 | -0.068 | [-0.120, -0.009] | 0.995 | lower | yes | -0.085 | [-0.139, +0.004] | 0.968 | n.s. | no |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.108 | [+0.043, +0.225] | <5e-05 | **higher** | yes | +0.115 | [-0.001, +0.297] | 0.029 | n.s. | no |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.297 | [+0.281, +0.314] | <5e-05 | **higher** | yes | +0.247 | [+0.206, +0.313] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.055 | [-0.002, +0.135] | 0.033 | n.s. | no | -0.074 | [-0.160, +0.074] | 0.824 | n.s. | no |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.209 | [+0.047, +0.307] | <5e-05 | **higher** | yes | +0.101 | [-0.048, +0.224] | 0.037 | n.s. | no |
| grid | W-8 (tree) | n = 8 | Qiskit O3 | +0.145 | [+0.063, +0.283] | <5e-05 | **higher** | yes | +0.145 | [+0.062, +0.283] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 8 | tket O2 | +0.128 | [+0.099, +0.165] | <5e-05 | **higher** | yes | +0.128 | [+0.099, +0.165] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 7 | Qiskit O3 | +0.231 | [+0.112, +0.321] | <5e-05 | **higher** | yes | +0.231 | [+0.112, +0.321] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 7 | tket O2 | +0.152 | [+0.090, +0.246] | <5e-05 | **higher** | yes | +0.152 | [+0.089, +0.247] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 101101 | Qiskit O3 | +0.002 | [-0.033, +0.061] | 0.416 | n.s. | no | +0.001 | [-0.026, +0.046] | 0.461 | n.s. | no |
| grid | Hidden-shift-6 | shift 101101 | tket O2 | -0.086 | [-0.163, -0.029] | 1.000 | lower | yes | -0.086 | [-0.162, -0.029] | 1.000 | lower | yes |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.037 | [+0.007, +0.088] | <5e-05 | **higher** | yes | +0.037 | [+0.006, +0.085] | 1.1e-03 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | -0.021 | [-0.082, +0.021] | 0.736 | n.s. | no | -0.021 | [-0.081, +0.022] | 0.733 | n.s. | no |
