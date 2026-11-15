## Compiled circuits and success metric of each scenario (seed 0 / seed average)

| Graph | Circuit | Input | Compiler | CZ (s0/s1/s2) | depth (s0/s1/s2) | metric seed 0 [95% Wilson] | metric seed average |
|---|---|---|---|---|---|---|---|
| chain | BV-10 | secret 111111111 | quspect O3 | 16/16/16 | 22/22/22 | 0.292 [0.286, 0.297] | 0.186 |
| chain | BV-10 | secret 111111111 | Qiskit O3 | 30/30/30 | 60/60/60 | 0.000 [0.000, 0.001] | 0.000 |
| chain | BV-10 | secret 111111111 | tket O2 | 25/25/25 | 48/48/48 | 0.040 [0.037, 0.042] | 0.040 |
| chain | BV-10 | secret 110101111 | quspect O3 | 12/12/12 | 18/18/18 | 0.291 [0.285, 0.297] | 0.312 |
| chain | BV-10 | secret 110101111 | Qiskit O3 | 25/22/25 | 44/38/39 | 0.029 [0.027, 0.031] | 0.023 |
| chain | BV-10 | secret 110101111 | tket O2 | 14/14/14 | 28/28/28 | 0.134 [0.130, 0.138] | 0.134 |
| chain | IQFT-6 | x = 101101 | quspect O3 | 40/40/40 | 48/48/48 | 0.243 [0.238, 0.249] | 0.243 |
| chain | IQFT-6 | x = 101101 | Qiskit O3 | 57/63/63 | 69/84/77 | 0.077 [0.074, 0.081] | 0.078 |
| chain | IQFT-6 | x = 101101 | tket O2 | 45/45/45 | 53/53/53 | 0.109 [0.105, 0.113] | 0.109 |
| chain | IQFT-6 | x = 110010 | quspect O3 | 40/40/40 | 48/48/48 | 0.196 [0.191, 0.201] | 0.196 |
| chain | IQFT-6 | x = 110010 | Qiskit O3 | 57/63/63 | 69/84/77 | 0.088 [0.084, 0.091] | 0.110 |
| chain | IQFT-6 | x = 110010 | tket O2 | 45/45/45 | 53/53/53 | 0.115 [0.111, 0.119] | 0.115 |
| chain | Adder-8 | inputs seed 1 | quspect O3 | 65/65/65 | 115/115/115 | 0.033 [0.031, 0.036] | 0.042 |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.037 [0.035, 0.039] | 0.037 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 71/71/71 | 125/125/125 | 0.021 [0.019, 0.023] | 0.021 |
| chain | Adder-8 | inputs seed 3 | quspect O3 | 65/65/65 | 115/115/115 | 0.031 [0.029, 0.033] | 0.033 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.039 [0.037, 0.041] | 0.039 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 71/71/71 | 125/125/125 | 0.013 [0.011, 0.014] | 0.013 |
| chain | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 41/41/41 | 31/30/31 | 0.736 (Hellinger) | 0.746 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 51/51/51 | 44/42/42 | 0.651 (Hellinger) | 0.650 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 59/59/59 | 67/67/67 | 0.660 (Hellinger) | 0.660 |
| chain | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 41/41/41 | 42/42/42 | 0.693 (Hellinger) | 0.687 |
| chain | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 57/58/57 | 58/65/60 | 0.639 (Hellinger) | 0.632 |
| chain | QAOA-8 | 3-regular graph seed 1 | tket O2 | 63/63/63 | 82/82/82 | 0.641 (Hellinger) | 0.641 |
| chain | GHZ-10 (tree) | random tree seed 3 | quspect O3 | 12/12/12 | 13/13/13 | 0.240 [0.235, 0.245] | 0.248 |
| chain | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | 19/22/18 | 19/23/22 | 0.366 [0.360, 0.373] | 0.247 |
| chain | GHZ-10 (tree) | random tree seed 3 | tket O2 | 16/16/16 | 21/21/21 | 0.222 [0.216, 0.227] | 0.222 |
| chain | GHZ-10 (tree) | random tree seed 11 | quspect O3 | 18/18/18 | 28/28/30 | 0.187 [0.182, 0.192] | 0.184 |
| chain | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | 22/22/22 | 31/31/31 | 0.131 [0.127, 0.135] | 0.141 |
| chain | GHZ-10 (tree) | random tree seed 11 | tket O2 | 42/42/42 | 51/51/51 | 0.047 [0.044, 0.050] | 0.047 |
| chain | Grover-3 | marked 101 | quspect O3 | 29/29/29 | 58/58/58 | 0.424 [0.418, 0.430] | 0.424 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.235 [0.230, 0.241] | 0.236 |
| chain | Grover-3 | marked 101 | tket O2 | 31/31/31 | 62/62/62 | 0.440 [0.433, 0.446] | 0.440 |
| chain | Grover-3 | marked 110 | quspect O3 | 29/29/29 | 59/59/59 | 0.326 [0.321, 0.332] | 0.326 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.243 [0.238, 0.248] | 0.236 |
| chain | Grover-3 | marked 110 | tket O2 | 31/31/31 | 62/62/62 | 0.314 [0.308, 0.320] | 0.314 |
| chain | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 31/31/31 | 40/40/40 | 0.425 [0.419, 0.431] | 0.425 |
| chain | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 45/45/45 | 63/65/61 | 0.364 [0.358, 0.371] | 0.371 |
| chain | QFT-adder-6 | a = 3, b = 6 | tket O2 | 48/48/48 | 73/73/73 | 0.266 [0.261, 0.272] | 0.266 |
| chain | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 31/31/31 | 40/40/40 | 0.384 [0.378, 0.390] | 0.384 |
| chain | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 45/45/45 | 63/65/61 | 0.314 [0.308, 0.320] | 0.305 |
| chain | QFT-adder-6 | a = 5, b = 7 | tket O2 | 48/48/48 | 73/73/73 | 0.224 [0.218, 0.229] | 0.224 |
| chain | W-8 (tree) | n = 8 | quspect O3 | 20/20/20 | 19/19/19 | 0.547 [0.541, 0.553] | 0.540 |
| chain | W-8 (tree) | n = 8 | Qiskit O3 | 20/20/23 | 19/19/25 | 0.373 [0.367, 0.379] | 0.371 |
| chain | W-8 (tree) | n = 8 | tket O2 | 20/20/20 | 19/19/19 | 0.476 [0.469, 0.482] | 0.476 |
| chain | W-8 (tree) | n = 7 | quspect O3 | 15/15/15 | 19/19/18 | 0.638 [0.632, 0.644] | 0.650 |
| chain | W-8 (tree) | n = 7 | Qiskit O3 | 15/15/15 | 19/19/19 | 0.592 [0.586, 0.598] | 0.573 |
| chain | W-8 (tree) | n = 7 | tket O2 | 15/15/15 | 19/19/19 | 0.639 [0.633, 0.645] | 0.639 |
| chain | Hidden-shift-6 | shift 101101 | quspect O3 | 33/33/33 | 48/48/48 | 0.024 [0.022, 0.026] | 0.024 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 42/42/42 | 51/51/54 | 0.059 [0.056, 0.062] | 0.057 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 59/59/59 | 83/83/83 | 0.033 [0.031, 0.035] | 0.033 |
| chain | Hidden-shift-6 | shift 011010 | quspect O3 | 33/33/33 | 49/49/49 | 0.023 [0.021, 0.025] | 0.023 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 42/42/42 | 52/52/55 | 0.061 [0.058, 0.064] | 0.063 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 59/59/59 | 83/83/83 | 0.034 [0.032, 0.036] | 0.034 |
| grid | BV-10 | secret 111111111 | quspect O3 | 13/11/12 | 21/19/21 | 0.013 [0.012, 0.014] | 0.032 |
| grid | BV-10 | secret 111111111 | Qiskit O3 | 18/15/15 | 30/24/23 | 0.005 [0.004, 0.006] | 0.013 |
| grid | BV-10 | secret 111111111 | tket O2 | 24/24/24 | 31/31/31 | 0.004 [0.003, 0.005] | 0.004 |
| grid | BV-10 | secret 110101111 | quspect O3 | 10/8/9 | 14/13/17 | 0.289 [0.283, 0.294] | 0.224 |
| grid | BV-10 | secret 110101111 | Qiskit O3 | 10/10/10 | 16/15/16 | 0.171 [0.166, 0.176] | 0.175 |
| grid | BV-10 | secret 110101111 | tket O2 | 16/16/16 | 27/27/27 | 0.072 [0.068, 0.075] | 0.072 |
| grid | IQFT-6 | x = 101101 | quspect O3 | 35/35/35 | 49/49/49 | 0.247 [0.242, 0.253] | 0.239 |
| grid | IQFT-6 | x = 101101 | Qiskit O3 | 45/45/45 | 70/69/70 | 0.108 [0.104, 0.112] | 0.096 |
| grid | IQFT-6 | x = 101101 | tket O2 | 51/51/51 | 88/88/88 | 0.071 [0.068, 0.074] | 0.071 |
| grid | IQFT-6 | x = 110010 | quspect O3 | 35/35/35 | 49/49/49 | 0.219 [0.213, 0.224] | 0.240 |
| grid | IQFT-6 | x = 110010 | Qiskit O3 | 45/45/45 | 70/69/70 | 0.130 [0.126, 0.134] | 0.131 |
| grid | IQFT-6 | x = 110010 | tket O2 | 51/51/51 | 88/88/88 | 0.089 [0.085, 0.093] | 0.089 |
| grid | Adder-8 | inputs seed 1 | quspect O3 | 58/58/58 | 103/107/107 | 0.051 [0.048, 0.054] | 0.028 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.030 [0.028, 0.033] | 0.029 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 72/72/72 | 114/114/114 | 0.015 [0.014, 0.017] | 0.015 |
| grid | Adder-8 | inputs seed 3 | quspect O3 | 58/58/58 | 103/107/107 | 0.079 [0.076, 0.083] | 0.046 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.056 [0.053, 0.059] | 0.050 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 72/72/72 | 114/114/114 | 0.022 [0.021, 0.024] | 0.022 |
| grid | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 29/28/30 | 27/25/21 | 0.838 (Hellinger) | 0.821 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 34/31/33 | 36/34/45 | 0.729 (Hellinger) | 0.712 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 37/37/37 | 41/41/41 | 0.682 (Hellinger) | 0.682 |
| grid | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 29/27/29 | 29/20/28 | 0.853 (Hellinger) | 0.832 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 33/33/33 | 37/42/42 | 0.682 (Hellinger) | 0.683 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 37/37/37 | 36/36/36 | 0.760 (Hellinger) | 0.760 |
| grid | GHZ-10 (tree) | random tree seed 3 | quspect O3 | 9/9/9 | 11/11/11 | 0.294 [0.288, 0.300] | 0.294 |
| grid | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | 9/9/9 | 12/12/12 | 0.286 [0.280, 0.292] | 0.286 |
| grid | GHZ-10 (tree) | random tree seed 3 | tket O2 | 9/9/9 | 12/12/12 | 0.268 [0.263, 0.274] | 0.268 |
| grid | GHZ-10 (tree) | random tree seed 11 | quspect O3 | 10/10/10 | 14/13/13 | 0.422 [0.416, 0.428] | 0.293 |
| grid | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | 12/13/12 | 15/17/15 | 0.191 [0.186, 0.196] | 0.190 |
| grid | GHZ-10 (tree) | random tree seed 11 | tket O2 | 15/15/15 | 19/19/19 | 0.244 [0.239, 0.250] | 0.244 |
| grid | Grover-3 | marked 101 | quspect O3 | 29/29/29 | 58/58/58 | 0.384 [0.378, 0.391] | 0.394 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.246 [0.241, 0.252] | 0.244 |
| grid | Grover-3 | marked 101 | tket O2 | 35/35/35 | 65/65/65 | 0.422 [0.416, 0.428] | 0.422 |
| grid | Grover-3 | marked 110 | quspect O3 | 29/29/29 | 59/59/59 | 0.269 [0.263, 0.274] | 0.280 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.206 [0.201, 0.212] | 0.225 |
| grid | Grover-3 | marked 110 | tket O2 | 35/35/35 | 65/65/65 | 0.416 [0.410, 0.423] | 0.416 |
| grid | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 26/26/27 | 37/37/38 | 0.396 [0.390, 0.402] | 0.461 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.313 [0.308, 0.319] | 0.354 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 36/36/36 | 55/55/55 | 0.203 [0.198, 0.208] | 0.203 |
| grid | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 26/26/27 | 36/36/38 | 0.296 [0.291, 0.302] | 0.389 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.311 [0.305, 0.317] | 0.301 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 36/36/36 | 55/55/55 | 0.230 [0.224, 0.235] | 0.230 |
| grid | W-8 (tree) | n = 8 | quspect O3 | 14/14/14 | 13/13/13 | 0.529 [0.523, 0.536] | 0.529 |
| grid | W-8 (tree) | n = 8 | Qiskit O3 | 14/14/14 | 13/13/13 | 0.387 [0.381, 0.394] | 0.387 |
| grid | W-8 (tree) | n = 8 | tket O2 | 14/14/14 | 13/13/13 | 0.411 [0.404, 0.417] | 0.411 |
| grid | W-8 (tree) | n = 7 | quspect O3 | 12/12/12 | 12/12/12 | 0.610 [0.604, 0.617] | 0.610 |
| grid | W-8 (tree) | n = 7 | Qiskit O3 | 12/12/12 | 13/13/13 | 0.381 [0.375, 0.387] | 0.381 |
| grid | W-8 (tree) | n = 7 | tket O2 | 12/12/12 | 13/13/13 | 0.461 [0.455, 0.467] | 0.461 |
| grid | Hidden-shift-6 | shift 101101 | quspect O3 | 22/22/22 | 37/37/37 | 0.060 [0.057, 0.063] | 0.060 |
| grid | Hidden-shift-6 | shift 101101 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.038 [0.036, 0.041] | 0.044 |
| grid | Hidden-shift-6 | shift 101101 | tket O2 | 27/27/27 | 41/41/41 | 0.189 [0.184, 0.194] | 0.189 |
| grid | Hidden-shift-6 | shift 011010 | quspect O3 | 22/22/22 | 37/37/37 | 0.066 [0.063, 0.069] | 0.066 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.027 [0.025, 0.029] | 0.033 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 27/27/27 | 41/41/41 | 0.172 [0.167, 0.177] | 0.172 |

## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% interval, one-sided p, two-sided BH at q = 0.05)

| Graph | Circuit | Input | Baseline | seed-average delta | 95% CI | p | verdict | BH | seed-0 delta | 95% CI | p | verdict | BH |
|---|---|---|---|--:|---|--:|---|---|--:|---|--:|---|---|
| chain | BV-10 | secret 111111111 | Qiskit O3 | +0.185 | [+0.155, +0.217] | <5e-05 | **higher** | yes | +0.291 | [+0.226, +0.361] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 111111111 | tket O2 | +0.146 | [+0.126, +0.167] | <5e-05 | **higher** | yes | +0.252 | [+0.197, +0.313] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 110101111 | Qiskit O3 | +0.290 | [+0.251, +0.329] | <5e-05 | **higher** | yes | +0.262 | [+0.188, +0.332] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 110101111 | tket O2 | +0.178 | [+0.073, +0.269] | 1.5e-04 | **higher** | yes | +0.157 | [+0.035, +0.270] | 5.6e-03 | **higher** | yes |
| chain | IQFT-6 | x = 101101 | Qiskit O3 | +0.165 | [+0.128, +0.215] | <5e-05 | **higher** | yes | +0.166 | [+0.136, +0.202] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 101101 | tket O2 | +0.134 | [+0.110, +0.160] | <5e-05 | **higher** | yes | +0.134 | [+0.110, +0.160] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 110010 | Qiskit O3 | +0.086 | [+0.047, +0.131] | <5e-05 | **higher** | yes | +0.108 | [+0.069, +0.151] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 110010 | tket O2 | +0.081 | [+0.051, +0.100] | <5e-05 | **higher** | yes | +0.081 | [+0.051, +0.100] | <5e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | +0.005 | [-0.008, +0.017] | 0.197 | n.s. | no | -0.004 | [-0.016, +0.006] | 0.699 | n.s. | no |
| chain | Adder-8 | inputs seed 1 | tket O2 | +0.021 | [+0.014, +0.030] | <5e-05 | **higher** | yes | +0.012 | [+0.004, +0.020] | 5.0e-05 | **higher** | yes |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | -0.006 | [-0.025, +0.012] | 0.714 | n.s. | no | -0.008 | [-0.024, +0.003] | 0.844 | n.s. | no |
| chain | Adder-8 | inputs seed 3 | tket O2 | +0.020 | [+0.015, +0.026] | <5e-05 | **higher** | yes | +0.018 | [+0.007, +0.035] | <5e-05 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.095 | [+0.019, +0.188] | 4.3e-03 | **higher** | yes | +0.085 | [+0.000, +0.177] | 0.025 | **higher** | no |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.086 | [+0.047, +0.122] | <3e-04 | **higher** | yes | +0.076 | [+0.048, +0.113] | <3e-04 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.055 | [+0.001, +0.095] | 0.023 | **higher** | no | +0.053 | [+0.024, +0.083] | <3e-04 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.046 | [-0.015, +0.102] | 0.075 | n.s. | no | +0.052 | [+0.002, +0.104] | 0.019 | **higher** | no |
| chain | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | +0.001 | [-0.030, +0.024] | 0.452 | n.s. | no | -0.127 | [-0.169, -0.090] | 1.000 | lower | yes |
| chain | GHZ-10 (tree) | random tree seed 3 | tket O2 | +0.026 | [-0.027, +0.078] | 0.166 | n.s. | no | +0.018 | [-0.034, +0.067] | 0.248 | n.s. | no |
| chain | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | +0.043 | [+0.025, +0.065] | <5e-05 | **higher** | yes | +0.056 | [+0.032, +0.082] | <5e-05 | **higher** | yes |
| chain | GHZ-10 (tree) | random tree seed 11 | tket O2 | +0.137 | [+0.044, +0.234] | <5e-05 | **higher** | yes | +0.140 | [+0.048, +0.241] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | Qiskit O3 | +0.188 | [+0.168, +0.209] | <5e-05 | **higher** | yes | +0.189 | [+0.165, +0.212] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | tket O2 | -0.016 | [-0.124, +0.092] | 0.610 | n.s. | no | -0.016 | [-0.123, +0.094] | 0.610 | n.s. | no |
| chain | Grover-3 | marked 110 | Qiskit O3 | +0.090 | [+0.049, +0.128] | <5e-05 | **higher** | yes | +0.084 | [+0.043, +0.123] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 110 | tket O2 | +0.012 | [-0.093, +0.115] | 0.413 | n.s. | no | +0.012 | [-0.092, +0.116] | 0.409 | n.s. | no |
| chain | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.054 | [-0.064, +0.167] | 0.195 | n.s. | no | +0.060 | [-0.080, +0.193] | 0.208 | n.s. | no |
| chain | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.159 | [+0.093, +0.219] | <5e-05 | **higher** | yes | +0.159 | [+0.093, +0.219] | <5e-05 | **higher** | yes |
| chain | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.079 | [+0.043, +0.112] | <5e-05 | **higher** | yes | +0.070 | [+0.015, +0.122] | 5.7e-03 | **higher** | yes |
| chain | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.160 | [+0.104, +0.226] | <5e-05 | **higher** | yes | +0.160 | [+0.103, +0.225] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 8 | Qiskit O3 | +0.168 | [+0.128, +0.208] | <5e-05 | **higher** | yes | +0.174 | [+0.123, +0.219] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 8 | tket O2 | +0.064 | [+0.030, +0.095] | 5.0e-05 | **higher** | yes | +0.071 | [+0.041, +0.100] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 7 | Qiskit O3 | +0.077 | [+0.021, +0.137] | 1.4e-03 | **higher** | yes | +0.046 | [+0.000, +0.089] | 0.025 | **higher** | no |
| chain | W-8 (tree) | n = 7 | tket O2 | +0.011 | [-0.052, +0.107] | 0.403 | n.s. | no | -0.001 | [-0.080, +0.106] | 0.532 | n.s. | no |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | -0.033 | [-0.062, -0.009] | 0.999 | lower | yes | -0.035 | [-0.069, -0.009] | 1.000 | lower | yes |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | -0.009 | [-0.015, -0.001] | 0.986 | lower | yes | -0.009 | [-0.015, -0.001] | 0.984 | lower | yes |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | -0.040 | [-0.084, -0.002] | 0.995 | lower | yes | -0.038 | [-0.082, -0.003] | 0.998 | lower | yes |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | -0.011 | [-0.017, -0.005] | 1.000 | lower | yes | -0.011 | [-0.017, -0.005] | 1.000 | lower | yes |
| grid | BV-10 | secret 111111111 | Qiskit O3 | +0.019 | [+0.009, +0.030] | <5e-05 | **higher** | yes | +0.008 | [+0.003, +0.014] | <5e-05 | **higher** | yes |
| grid | BV-10 | secret 111111111 | tket O2 | +0.028 | [+0.016, +0.038] | <5e-05 | **higher** | yes | +0.009 | [+0.002, +0.016] | 5.2e-03 | **higher** | yes |
| grid | BV-10 | secret 110101111 | Qiskit O3 | +0.049 | [+0.012, +0.087] | 6.0e-04 | **higher** | yes | +0.118 | [+0.053, +0.186] | <5e-05 | **higher** | yes |
| grid | BV-10 | secret 110101111 | tket O2 | +0.153 | [+0.125, +0.183] | <5e-05 | **higher** | yes | +0.217 | [+0.182, +0.262] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 101101 | Qiskit O3 | +0.143 | [+0.110, +0.173] | <5e-05 | **higher** | yes | +0.139 | [+0.104, +0.168] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 101101 | tket O2 | +0.168 | [+0.155, +0.184] | <5e-05 | **higher** | yes | +0.176 | [+0.162, +0.191] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 110010 | Qiskit O3 | +0.109 | [+0.063, +0.150] | <5e-05 | **higher** | yes | +0.089 | [+0.037, +0.144] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 110010 | tket O2 | +0.151 | [+0.085, +0.208] | <5e-05 | **higher** | yes | +0.130 | [+0.058, +0.199] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | -0.000 | [-0.022, +0.013] | 0.485 | n.s. | no | +0.021 | [+0.005, +0.033] | 5.4e-03 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | tket O2 | +0.013 | [+0.006, +0.022] | <5e-05 | **higher** | yes | +0.036 | [+0.022, +0.055] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | -0.004 | [-0.029, +0.018] | 0.642 | n.s. | no | +0.023 | [+0.002, +0.042] | 0.014 | **higher** | yes |
| grid | Adder-8 | inputs seed 3 | tket O2 | +0.023 | [+0.014, +0.034] | <5e-05 | **higher** | yes | +0.057 | [+0.037, +0.078] | <5e-05 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.110 | [+0.059, +0.181] | <3e-04 | **higher** | yes | +0.109 | [+0.048, +0.208] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.139 | [+0.071, +0.225] | <3e-04 | **higher** | yes | +0.156 | [+0.069, +0.266] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.150 | [+0.073, +0.236] | <3e-04 | **higher** | yes | +0.170 | [+0.061, +0.297] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.072 | [+0.047, +0.119] | <3e-04 | **higher** | yes | +0.092 | [+0.042, +0.165] | <3e-04 | **higher** | yes |
| grid | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | +0.008 | [-0.001, +0.018] | 0.048 | n.s. | no | +0.008 | [-0.002, +0.018] | 0.049 | n.s. | no |
| grid | GHZ-10 (tree) | random tree seed 3 | tket O2 | +0.026 | [-0.040, +0.097] | 0.242 | n.s. | no | +0.026 | [-0.041, +0.097] | 0.243 | n.s. | no |
| grid | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | +0.103 | [+0.060, +0.150] | <5e-05 | **higher** | yes | +0.231 | [+0.130, +0.318] | <5e-05 | **higher** | yes |
| grid | GHZ-10 (tree) | random tree seed 11 | tket O2 | +0.049 | [+0.022, +0.083] | <5e-05 | **higher** | yes | +0.178 | [+0.146, +0.209] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 101 | Qiskit O3 | +0.150 | [+0.105, +0.208] | <5e-05 | **higher** | yes | +0.138 | [+0.058, +0.218] | 1.0e-04 | **higher** | yes |
| grid | Grover-3 | marked 101 | tket O2 | -0.028 | [-0.165, +0.126] | 0.648 | n.s. | no | -0.038 | [-0.193, +0.128] | 0.676 | n.s. | no |
| grid | Grover-3 | marked 110 | Qiskit O3 | +0.055 | [-0.003, +0.108] | 0.032 | n.s. | no | +0.062 | [+0.003, +0.122] | 0.020 | **higher** | no |
| grid | Grover-3 | marked 110 | tket O2 | -0.136 | [-0.209, -0.067] | 1.000 | lower | yes | -0.148 | [-0.217, -0.077] | 1.000 | lower | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.107 | [+0.062, +0.163] | <5e-05 | **higher** | yes | +0.082 | [+0.015, +0.176] | 1.1e-03 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.258 | [+0.207, +0.295] | <5e-05 | **higher** | yes | +0.193 | [+0.109, +0.260] | <5e-05 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.088 | [+0.038, +0.137] | 5.0e-05 | **higher** | yes | -0.015 | [-0.110, +0.088] | 0.624 | n.s. | no |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.159 | [+0.086, +0.237] | <5e-05 | **higher** | yes | +0.067 | [-0.009, +0.146] | 0.048 | n.s. | no |
| grid | W-8 (tree) | n = 8 | Qiskit O3 | +0.142 | [+0.079, +0.214] | <5e-05 | **higher** | yes | +0.142 | [+0.080, +0.212] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 8 | tket O2 | +0.119 | [+0.073, +0.156] | <5e-05 | **higher** | yes | +0.119 | [+0.073, +0.156] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 7 | Qiskit O3 | +0.230 | [+0.171, +0.283] | <5e-05 | **higher** | yes | +0.230 | [+0.170, +0.283] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 7 | tket O2 | +0.149 | [+0.095, +0.205] | <5e-05 | **higher** | yes | +0.149 | [+0.095, +0.204] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 101101 | Qiskit O3 | +0.016 | [-0.016, +0.052] | 0.187 | n.s. | no | +0.022 | [-0.008, +0.056] | 0.085 | n.s. | no |
| grid | Hidden-shift-6 | shift 101101 | tket O2 | -0.129 | [-0.235, -0.023] | 0.991 | lower | yes | -0.129 | [-0.235, -0.024] | 0.992 | lower | yes |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.034 | [+0.009, +0.062] | <5e-05 | **higher** | yes | +0.039 | [+0.017, +0.064] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | -0.105 | [-0.222, +0.007] | 0.963 | n.s. | no | -0.105 | [-0.222, +0.006] | 0.964 | n.s. | no |
