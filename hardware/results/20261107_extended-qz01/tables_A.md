## Compiled circuits and success metric of each scenario (seed 0 / seed average)

| Graph | Circuit | Input | Compiler | CZ (s0/s1/s2) | depth (s0/s1/s2) | metric seed 0 [95% Wilson] | metric seed average |
|---|---|---|---|---|---|---|---|
| chain | BV-10 | secret 111111111 | quspect O3 | 16/16/16 | 22/22/22 | 0.354 [0.345, 0.362] | 0.222 |
| chain | BV-10 | secret 111111111 | Qiskit O3 | 30/30/30 | 60/60/60 | 0.001 [0.000, 0.001] | 0.001 |
| chain | BV-10 | secret 111111111 | tket O2 | 25/25/25 | 48/48/48 | 0.056 [0.052, 0.060] | 0.056 |
| chain | BV-10 | secret 110101111 | quspect O3 | 12/12/12 | 18/18/18 | 0.237 [0.230, 0.245] | 0.296 |
| chain | BV-10 | secret 110101111 | Qiskit O3 | 25/22/25 | 44/38/39 | 0.029 [0.026, 0.032] | 0.023 |
| chain | BV-10 | secret 110101111 | tket O2 | 14/14/14 | 28/28/28 | 0.152 [0.146, 0.159] | 0.152 |
| chain | IQFT-6 | x = 101101 | quspect O3 | 40/40/40 | 48/48/48 | 0.300 [0.291, 0.308] | 0.300 |
| chain | IQFT-6 | x = 101101 | Qiskit O3 | 57/63/63 | 69/84/77 | 0.127 [0.121, 0.133] | 0.115 |
| chain | IQFT-6 | x = 101101 | tket O2 | 45/45/45 | 53/53/53 | 0.160 [0.153, 0.166] | 0.160 |
| chain | IQFT-6 | x = 110010 | quspect O3 | 40/40/40 | 48/48/48 | 0.254 [0.246, 0.262] | 0.254 |
| chain | IQFT-6 | x = 110010 | Qiskit O3 | 57/63/63 | 69/84/77 | 0.109 [0.103, 0.114] | 0.133 |
| chain | IQFT-6 | x = 110010 | tket O2 | 45/45/45 | 53/53/53 | 0.186 [0.179, 0.193] | 0.186 |
| chain | Adder-8 | inputs seed 1 | quspect O3 | 65/65/65 | 115/115/115 | 0.040 [0.037, 0.044] | 0.055 |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.051 [0.047, 0.055] | 0.051 |
| chain | Adder-8 | inputs seed 1 | tket O2 | 71/71/71 | 125/125/125 | 0.034 [0.030, 0.037] | 0.034 |
| chain | Adder-8 | inputs seed 3 | quspect O3 | 65/65/65 | 115/115/115 | 0.040 [0.037, 0.044] | 0.038 |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | 82/82/82 | 139/139/139 | 0.056 [0.052, 0.060] | 0.056 |
| chain | Adder-8 | inputs seed 3 | tket O2 | 71/71/71 | 125/125/125 | 0.018 [0.016, 0.020] | 0.018 |
| chain | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 41/41/41 | 31/30/31 | 0.717 (Hellinger) | 0.746 |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 51/51/51 | 44/42/42 | 0.703 (Hellinger) | 0.703 |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | 59/59/59 | 67/67/67 | 0.648 (Hellinger) | 0.648 |
| chain | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 41/41/41 | 42/42/42 | 0.693 (Hellinger) | 0.687 |
| chain | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 57/58/57 | 58/65/60 | 0.639 (Hellinger) | 0.626 |
| chain | QAOA-8 | 3-regular graph seed 1 | tket O2 | 63/63/63 | 82/82/82 | 0.634 (Hellinger) | 0.634 |
| chain | GHZ-10 (tree) | random tree seed 3 | quspect O3 | 12/12/12 | 13/13/13 | 0.248 [0.241, 0.256] | 0.263 |
| chain | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | 19/22/18 | 19/23/22 | 0.369 [0.361, 0.378] | 0.247 |
| chain | GHZ-10 (tree) | random tree seed 3 | tket O2 | 16/16/16 | 21/21/21 | 0.197 [0.190, 0.204] | 0.197 |
| chain | GHZ-10 (tree) | random tree seed 11 | quspect O3 | 18/18/18 | 28/28/30 | 0.185 [0.179, 0.193] | 0.172 |
| chain | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | 22/22/22 | 31/31/31 | 0.127 [0.121, 0.133] | 0.139 |
| chain | GHZ-10 (tree) | random tree seed 11 | tket O2 | 42/42/42 | 51/51/51 | 0.026 [0.024, 0.029] | 0.026 |
| chain | Grover-3 | marked 101 | quspect O3 | 29/29/29 | 58/58/58 | 0.434 [0.425, 0.443] | 0.434 |
| chain | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.232 [0.224, 0.239] | 0.235 |
| chain | Grover-3 | marked 101 | tket O2 | 31/31/31 | 62/62/62 | 0.439 [0.430, 0.448] | 0.439 |
| chain | Grover-3 | marked 110 | quspect O3 | 29/29/29 | 59/59/59 | 0.319 [0.311, 0.328] | 0.319 |
| chain | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 84/84/84 | 0.249 [0.241, 0.256] | 0.251 |
| chain | Grover-3 | marked 110 | tket O2 | 31/31/31 | 62/62/62 | 0.318 [0.310, 0.326] | 0.318 |
| chain | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 31/31/31 | 40/40/40 | 0.390 [0.382, 0.399] | 0.390 |
| chain | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 45/45/45 | 63/65/61 | 0.373 [0.365, 0.382] | 0.376 |
| chain | QFT-adder-6 | a = 3, b = 6 | tket O2 | 48/48/48 | 73/73/73 | 0.257 [0.249, 0.265] | 0.257 |
| chain | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 31/31/31 | 40/40/40 | 0.385 [0.377, 0.394] | 0.385 |
| chain | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 45/45/45 | 63/65/61 | 0.331 [0.322, 0.339] | 0.312 |
| chain | QFT-adder-6 | a = 5, b = 7 | tket O2 | 48/48/48 | 73/73/73 | 0.220 [0.212, 0.227] | 0.220 |
| chain | W-8 (tree) | n = 8 | quspect O3 | 20/20/20 | 19/19/19 | 0.547 [0.538, 0.556] | 0.541 |
| chain | W-8 (tree) | n = 8 | Qiskit O3 | 20/20/23 | 19/19/25 | 0.344 [0.335, 0.352] | 0.356 |
| chain | W-8 (tree) | n = 8 | tket O2 | 20/20/20 | 19/19/19 | 0.472 [0.463, 0.481] | 0.472 |
| chain | W-8 (tree) | n = 7 | quspect O3 | 15/15/15 | 19/19/18 | 0.629 [0.620, 0.638] | 0.636 |
| chain | W-8 (tree) | n = 7 | Qiskit O3 | 15/15/15 | 19/19/19 | 0.561 [0.552, 0.570] | 0.545 |
| chain | W-8 (tree) | n = 7 | tket O2 | 15/15/15 | 19/19/19 | 0.661 [0.652, 0.669] | 0.661 |
| chain | Hidden-shift-6 | shift 101101 | quspect O3 | 33/33/33 | 48/48/48 | 0.018 [0.016, 0.020] | 0.018 |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | 42/42/42 | 51/51/54 | 0.042 [0.038, 0.045] | 0.048 |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | 59/59/59 | 83/83/83 | 0.030 [0.027, 0.033] | 0.030 |
| chain | Hidden-shift-6 | shift 011010 | quspect O3 | 33/33/33 | 49/49/49 | 0.017 [0.015, 0.020] | 0.017 |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | 42/42/42 | 52/52/55 | 0.089 [0.084, 0.095] | 0.094 |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | 59/59/59 | 83/83/83 | 0.031 [0.028, 0.034] | 0.031 |
| grid | BV-10 | secret 111111111 | quspect O3 | 13/11/12 | 21/19/21 | 0.011 [0.009, 0.013] | 0.045 |
| grid | BV-10 | secret 111111111 | Qiskit O3 | 18/15/15 | 30/24/23 | 0.002 [0.001, 0.003] | 0.016 |
| grid | BV-10 | secret 111111111 | tket O2 | 24/24/24 | 31/31/31 | 0.006 [0.004, 0.007] | 0.006 |
| grid | BV-10 | secret 110101111 | quspect O3 | 10/8/9 | 14/13/17 | 0.386 [0.377, 0.395] | 0.309 |
| grid | BV-10 | secret 110101111 | Qiskit O3 | 10/10/10 | 16/15/16 | 0.215 [0.207, 0.222] | 0.224 |
| grid | BV-10 | secret 110101111 | tket O2 | 16/16/16 | 27/27/27 | 0.131 [0.125, 0.138] | 0.131 |
| grid | IQFT-6 | x = 101101 | quspect O3 | 35/35/35 | 49/49/49 | 0.286 [0.278, 0.295] | 0.288 |
| grid | IQFT-6 | x = 101101 | Qiskit O3 | 45/45/45 | 70/69/70 | 0.159 [0.152, 0.165] | 0.140 |
| grid | IQFT-6 | x = 101101 | tket O2 | 51/51/51 | 88/88/88 | 0.117 [0.111, 0.122] | 0.117 |
| grid | IQFT-6 | x = 110010 | quspect O3 | 35/35/35 | 49/49/49 | 0.229 [0.222, 0.237] | 0.274 |
| grid | IQFT-6 | x = 110010 | Qiskit O3 | 45/45/45 | 70/69/70 | 0.168 [0.162, 0.175] | 0.168 |
| grid | IQFT-6 | x = 110010 | tket O2 | 51/51/51 | 88/88/88 | 0.132 [0.126, 0.138] | 0.132 |
| grid | Adder-8 | inputs seed 1 | quspect O3 | 58/58/58 | 103/107/107 | 0.065 [0.060, 0.069] | 0.038 |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.048 [0.044, 0.052] | 0.046 |
| grid | Adder-8 | inputs seed 1 | tket O2 | 72/72/72 | 114/114/114 | 0.021 [0.019, 0.024] | 0.021 |
| grid | Adder-8 | inputs seed 3 | quspect O3 | 58/58/58 | 103/107/107 | 0.072 [0.067, 0.077] | 0.039 |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | 73/73/76 | 121/110/122 | 0.048 [0.044, 0.052] | 0.045 |
| grid | Adder-8 | inputs seed 3 | tket O2 | 72/72/72 | 114/114/114 | 0.014 [0.012, 0.016] | 0.014 |
| grid | QAOA-8 | 3-regular graph seed 0 | quspect O3 | 29/28/30 | 27/25/21 | 0.868 (Hellinger) | 0.832 |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | 34/31/33 | 36/34/45 | 0.695 (Hellinger) | 0.686 |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | 37/37/37 | 41/41/41 | 0.650 (Hellinger) | 0.650 |
| grid | QAOA-8 | 3-regular graph seed 1 | quspect O3 | 29/27/29 | 29/20/28 | 0.865 (Hellinger) | 0.840 |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | 33/33/33 | 37/42/42 | 0.642 (Hellinger) | 0.658 |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | 37/37/37 | 36/36/36 | 0.774 (Hellinger) | 0.774 |
| grid | GHZ-10 (tree) | random tree seed 3 | quspect O3 | 9/9/9 | 11/11/11 | 0.323 [0.315, 0.332] | 0.323 |
| grid | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | 9/9/9 | 12/12/12 | 0.313 [0.305, 0.322] | 0.313 |
| grid | GHZ-10 (tree) | random tree seed 3 | tket O2 | 9/9/9 | 12/12/12 | 0.251 [0.243, 0.259] | 0.251 |
| grid | GHZ-10 (tree) | random tree seed 11 | quspect O3 | 10/10/10 | 14/13/13 | 0.449 [0.441, 0.458] | 0.307 |
| grid | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | 12/13/12 | 15/17/15 | 0.180 [0.173, 0.187] | 0.179 |
| grid | GHZ-10 (tree) | random tree seed 11 | tket O2 | 15/15/15 | 19/19/19 | 0.278 [0.270, 0.287] | 0.278 |
| grid | Grover-3 | marked 101 | quspect O3 | 29/29/29 | 58/58/58 | 0.324 [0.315, 0.332] | 0.327 |
| grid | Grover-3 | marked 101 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.201 [0.194, 0.209] | 0.189 |
| grid | Grover-3 | marked 101 | tket O2 | 35/35/35 | 65/65/65 | 0.448 [0.439, 0.456] | 0.448 |
| grid | Grover-3 | marked 110 | quspect O3 | 29/29/29 | 59/59/59 | 0.229 [0.221, 0.236] | 0.235 |
| grid | Grover-3 | marked 110 | Qiskit O3 | 45/45/45 | 78/84/84 | 0.141 [0.135, 0.147] | 0.144 |
| grid | Grover-3 | marked 110 | tket O2 | 35/35/35 | 65/65/65 | 0.438 [0.429, 0.447] | 0.438 |
| grid | QFT-adder-6 | a = 3, b = 6 | quspect O3 | 26/26/27 | 37/37/38 | 0.358 [0.350, 0.367] | 0.440 |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.309 [0.301, 0.317] | 0.334 |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | 36/36/36 | 55/55/55 | 0.221 [0.213, 0.228] | 0.221 |
| grid | QFT-adder-6 | a = 5, b = 7 | quspect O3 | 26/26/27 | 36/36/38 | 0.314 [0.306, 0.322] | 0.392 |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | 33/33/33 | 62/60/54 | 0.270 [0.262, 0.278] | 0.272 |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | 36/36/36 | 55/55/55 | 0.282 [0.274, 0.290] | 0.282 |
| grid | W-8 (tree) | n = 8 | quspect O3 | 14/14/14 | 13/13/13 | 0.519 [0.511, 0.528] | 0.519 |
| grid | W-8 (tree) | n = 8 | Qiskit O3 | 14/14/14 | 13/13/13 | 0.380 [0.371, 0.389] | 0.380 |
| grid | W-8 (tree) | n = 8 | tket O2 | 14/14/14 | 13/13/13 | 0.410 [0.401, 0.419] | 0.410 |
| grid | W-8 (tree) | n = 7 | quspect O3 | 12/12/12 | 12/12/12 | 0.604 [0.595, 0.612] | 0.604 |
| grid | W-8 (tree) | n = 7 | Qiskit O3 | 12/12/12 | 13/13/13 | 0.375 [0.367, 0.384] | 0.375 |
| grid | W-8 (tree) | n = 7 | tket O2 | 12/12/12 | 13/13/13 | 0.457 [0.448, 0.466] | 0.457 |
| grid | Hidden-shift-6 | shift 101101 | quspect O3 | 22/22/22 | 37/37/37 | 0.066 [0.062, 0.071] | 0.066 |
| grid | Hidden-shift-6 | shift 101101 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.024 [0.021, 0.026] | 0.036 |
| grid | Hidden-shift-6 | shift 101101 | tket O2 | 27/27/27 | 41/41/41 | 0.238 [0.231, 0.246] | 0.238 |
| grid | Hidden-shift-6 | shift 011010 | quspect O3 | 22/22/22 | 37/37/37 | 0.063 [0.058, 0.067] | 0.063 |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | 27/27/30 | 44/41/44 | 0.021 [0.019, 0.024] | 0.032 |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | 27/27/27 | 41/41/41 | 0.253 [0.245, 0.260] | 0.253 |

## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% interval, one-sided p, two-sided BH at q = 0.05)

| Graph | Circuit | Input | Baseline | seed-average delta | 95% CI | p | verdict | BH | seed-0 delta | 95% CI | p | verdict | BH |
|---|---|---|---|--:|---|--:|---|---|--:|---|--:|---|---|
| chain | BV-10 | secret 111111111 | Qiskit O3 | +0.222 | [+0.194, +0.239] | <5e-05 | **higher** | yes | +0.353 | [+0.239, +0.421] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 111111111 | tket O2 | +0.167 | [+0.146, +0.184] | <5e-05 | **higher** | yes | +0.298 | [+0.192, +0.367] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 110101111 | Qiskit O3 | +0.273 | [+0.226, +0.354] | <5e-05 | **higher** | yes | +0.209 | [+0.123, +0.308] | <5e-05 | **higher** | yes |
| chain | BV-10 | secret 110101111 | tket O2 | +0.144 | [-0.042, +0.311] | 0.036 | n.s. | no | +0.085 | [-0.067, +0.264] | 0.147 | n.s. | no |
| chain | IQFT-6 | x = 101101 | Qiskit O3 | +0.185 | [+0.124, +0.277] | <5e-05 | **higher** | yes | +0.173 | [+0.130, +0.238] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 101101 | tket O2 | +0.140 | [+0.097, +0.184] | <5e-05 | **higher** | yes | +0.140 | [+0.097, +0.185] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 110010 | Qiskit O3 | +0.122 | [+0.050, +0.178] | <5e-05 | **higher** | yes | +0.145 | [+0.073, +0.191] | <5e-05 | **higher** | yes |
| chain | IQFT-6 | x = 110010 | tket O2 | +0.068 | [+0.014, +0.102] | 1.3e-03 | **higher** | yes | +0.068 | [+0.015, +0.102] | 1.1e-03 | **higher** | yes |
| chain | Adder-8 | inputs seed 1 | Qiskit O3 | +0.004 | [-0.022, +0.025] | 0.356 | n.s. | no | -0.011 | [-0.030, +0.004] | 0.879 | n.s. | no |
| chain | Adder-8 | inputs seed 1 | tket O2 | +0.021 | [+0.010, +0.038] | <5e-05 | **higher** | yes | +0.006 | [+0.000, +0.016] | 0.020 | **higher** | no |
| chain | Adder-8 | inputs seed 3 | Qiskit O3 | -0.017 | [-0.041, +0.021] | 0.785 | n.s. | no | -0.016 | [-0.045, +0.005] | 0.855 | n.s. | no |
| chain | Adder-8 | inputs seed 3 | tket O2 | +0.021 | [+0.013, +0.029] | <5e-05 | **higher** | yes | +0.022 | [+0.002, +0.056] | 3.0e-03 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.043 | [+0.008, +0.115] | <3e-04 | **higher** | yes | +0.014 | [-0.043, +0.131] | 0.292 | n.s. | no |
| chain | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.098 | [+0.058, +0.125] | <3e-04 | **higher** | yes | +0.069 | [+0.044, +0.090] | <3e-04 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.061 | [+0.010, +0.090] | 1.5e-03 | **higher** | yes | +0.053 | [+0.015, +0.083] | 1.0e-03 | **higher** | yes |
| chain | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.053 | [-0.024, +0.143] | 0.130 | n.s. | no | +0.058 | [-0.017, +0.162] | 0.197 | n.s. | no |
| chain | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | +0.016 | [-0.006, +0.032] | 0.045 | n.s. | no | -0.121 | [-0.152, -0.090] | 1.000 | lower | yes |
| chain | GHZ-10 (tree) | random tree seed 3 | tket O2 | +0.066 | [+0.009, +0.104] | <5e-05 | **higher** | yes | +0.052 | [+0.008, +0.086] | 2.0e-04 | **higher** | yes |
| chain | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | +0.033 | [+0.015, +0.051] | <5e-05 | **higher** | yes | +0.059 | [+0.027, +0.101] | <5e-05 | **higher** | yes |
| chain | GHZ-10 (tree) | random tree seed 11 | tket O2 | +0.146 | [+0.017, +0.315] | <5e-05 | **higher** | yes | +0.159 | [+0.025, +0.342] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | Qiskit O3 | +0.199 | [+0.175, +0.220] | <5e-05 | **higher** | yes | +0.202 | [+0.173, +0.227] | <5e-05 | **higher** | yes |
| chain | Grover-3 | marked 101 | tket O2 | -0.005 | [-0.222, +0.211] | 0.573 | n.s. | no | -0.005 | [-0.222, +0.211] | 0.568 | n.s. | no |
| chain | Grover-3 | marked 110 | Qiskit O3 | +0.068 | [+0.010, +0.142] | 3.0e-04 | **higher** | yes | +0.071 | [+0.006, +0.156] | 6.9e-03 | **higher** | yes |
| chain | Grover-3 | marked 110 | tket O2 | +0.001 | [-0.167, +0.188] | 0.498 | n.s. | no | +0.001 | [-0.166, +0.188] | 0.498 | n.s. | no |
| chain | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.014 | [-0.140, +0.169] | 0.369 | n.s. | no | +0.017 | [-0.169, +0.228] | 0.396 | n.s. | no |
| chain | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.134 | [+0.040, +0.193] | <5e-05 | **higher** | yes | +0.134 | [+0.040, +0.192] | <5e-05 | **higher** | yes |
| chain | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.073 | [+0.043, +0.099] | <5e-05 | **higher** | yes | +0.055 | [+0.026, +0.086] | <5e-05 | **higher** | yes |
| chain | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.166 | [+0.056, +0.303] | <5e-05 | **higher** | yes | +0.166 | [+0.056, +0.303] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 8 | Qiskit O3 | +0.185 | [+0.175, +0.197] | <5e-05 | **higher** | yes | +0.204 | [+0.183, +0.225] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 8 | tket O2 | +0.069 | [+0.001, +0.116] | 0.023 | **higher** | no | +0.075 | [+0.015, +0.118] | 2.5e-04 | **higher** | yes |
| chain | W-8 (tree) | n = 7 | Qiskit O3 | +0.090 | [+0.042, +0.129] | <5e-05 | **higher** | yes | +0.068 | [+0.034, +0.095] | <5e-05 | **higher** | yes |
| chain | W-8 (tree) | n = 7 | tket O2 | -0.025 | [-0.039, -0.010] | 0.999 | lower | yes | -0.032 | [-0.066, -0.002] | 0.986 | lower | yes |
| chain | Hidden-shift-6 | shift 101101 | Qiskit O3 | -0.030 | [-0.047, -0.002] | 0.998 | lower | yes | -0.024 | [-0.038, -0.002] | 0.995 | lower | yes |
| chain | Hidden-shift-6 | shift 101101 | tket O2 | -0.012 | [-0.018, -0.006] | 1.000 | lower | yes | -0.012 | [-0.018, -0.006] | 1.000 | lower | yes |
| chain | Hidden-shift-6 | shift 011010 | Qiskit O3 | -0.077 | [-0.129, -0.003] | 1.000 | lower | yes | -0.072 | [-0.127, -0.002] | 0.999 | lower | yes |
| chain | Hidden-shift-6 | shift 011010 | tket O2 | -0.013 | [-0.019, -0.008] | 1.000 | lower | yes | -0.013 | [-0.019, -0.008] | 1.000 | lower | yes |
| grid | BV-10 | secret 111111111 | Qiskit O3 | +0.029 | [+0.017, +0.040] | <5e-05 | **higher** | yes | +0.009 | [+0.002, +0.021] | <5e-05 | **higher** | yes |
| grid | BV-10 | secret 111111111 | tket O2 | +0.039 | [+0.034, +0.046] | <5e-05 | **higher** | yes | +0.005 | [-0.002, +0.017] | 0.287 | n.s. | no |
| grid | BV-10 | secret 110101111 | Qiskit O3 | +0.085 | [+0.028, +0.119] | <5e-05 | **higher** | yes | +0.171 | [+0.052, +0.246] | <5e-05 | **higher** | yes |
| grid | BV-10 | secret 110101111 | tket O2 | +0.178 | [+0.129, +0.211] | <5e-05 | **higher** | yes | +0.255 | [+0.213, +0.317] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 101101 | Qiskit O3 | +0.148 | [+0.072, +0.191] | <5e-05 | **higher** | yes | +0.128 | [+0.064, +0.183] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 101101 | tket O2 | +0.172 | [+0.146, +0.202] | <5e-05 | **higher** | yes | +0.170 | [+0.152, +0.191] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 110010 | Qiskit O3 | +0.106 | [+0.021, +0.154] | <5e-05 | **higher** | yes | +0.061 | [+0.014, +0.138] | <5e-05 | **higher** | yes |
| grid | IQFT-6 | x = 110010 | tket O2 | +0.142 | [+0.015, +0.215] | <5e-05 | **higher** | yes | +0.097 | [+0.003, +0.161] | 0.012 | **higher** | yes |
| grid | Adder-8 | inputs seed 1 | Qiskit O3 | -0.008 | [-0.050, +0.015] | 0.704 | n.s. | no | +0.017 | [-0.010, +0.037] | 0.103 | n.s. | no |
| grid | Adder-8 | inputs seed 1 | tket O2 | +0.017 | [+0.006, +0.032] | <5e-05 | **higher** | yes | +0.043 | [+0.023, +0.077] | <5e-05 | **higher** | yes |
| grid | Adder-8 | inputs seed 3 | Qiskit O3 | -0.006 | [-0.051, +0.021] | 0.706 | n.s. | no | +0.024 | [-0.006, +0.051] | 0.052 | n.s. | no |
| grid | Adder-8 | inputs seed 3 | tket O2 | +0.025 | [+0.011, +0.044] | <5e-05 | **higher** | yes | +0.058 | [+0.024, +0.096] | <5e-05 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | Qiskit O3 | +0.146 | [+0.066, +0.225] | <3e-04 | **higher** | yes | +0.173 | [+0.075, +0.333] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 0 | tket O2 | +0.183 | [+0.064, +0.292] | <3e-04 | **higher** | yes | +0.218 | [+0.060, +0.346] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | Qiskit O3 | +0.182 | [+0.124, +0.260] | <3e-04 | **higher** | yes | +0.223 | [+0.101, +0.363] | <3e-04 | **higher** | yes |
| grid | QAOA-8 | 3-regular graph seed 1 | tket O2 | +0.066 | [+0.034, +0.105] | <3e-04 | **higher** | yes | +0.091 | [+0.064, +0.148] | <3e-04 | **higher** | yes |
| grid | GHZ-10 (tree) | random tree seed 3 | Qiskit O3 | +0.010 | [-0.002, +0.020] | 0.045 | n.s. | no | +0.010 | [-0.002, +0.021] | 0.044 | n.s. | no |
| grid | GHZ-10 (tree) | random tree seed 3 | tket O2 | +0.072 | [-0.007, +0.167] | 0.034 | n.s. | no | +0.072 | [-0.008, +0.165] | 0.038 | n.s. | no |
| grid | GHZ-10 (tree) | random tree seed 11 | Qiskit O3 | +0.127 | [+0.057, +0.204] | <5e-05 | **higher** | yes | +0.270 | [+0.181, +0.392] | <5e-05 | **higher** | yes |
| grid | GHZ-10 (tree) | random tree seed 11 | tket O2 | +0.028 | [+0.004, +0.048] | 0.011 | **higher** | yes | +0.171 | [+0.122, +0.226] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 101 | Qiskit O3 | +0.138 | [+0.119, +0.155] | <5e-05 | **higher** | yes | +0.122 | [+0.077, +0.163] | <5e-05 | **higher** | yes |
| grid | Grover-3 | marked 101 | tket O2 | -0.120 | [-0.236, -0.030] | 1.000 | lower | yes | -0.124 | [-0.276, +0.005] | 0.966 | n.s. | no |
| grid | Grover-3 | marked 110 | Qiskit O3 | +0.091 | [+0.007, +0.143] | 3.5e-04 | **higher** | yes | +0.088 | [+0.015, +0.141] | 5.0e-05 | **higher** | yes |
| grid | Grover-3 | marked 110 | tket O2 | -0.204 | [-0.277, -0.124] | 1.000 | lower | yes | -0.210 | [-0.268, -0.129] | 1.000 | lower | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | Qiskit O3 | +0.107 | [+0.077, +0.152] | <5e-05 | **higher** | yes | +0.049 | [+0.008, +0.108] | 3.7e-03 | **higher** | yes |
| grid | QFT-adder-6 | a = 3, b = 6 | tket O2 | +0.220 | [+0.143, +0.268] | <5e-05 | **higher** | yes | +0.138 | [+0.008, +0.213] | 1.9e-03 | **higher** | yes |
| grid | QFT-adder-6 | a = 5, b = 7 | Qiskit O3 | +0.120 | [+0.065, +0.173] | <5e-05 | **higher** | yes | +0.044 | [-0.071, +0.195] | 0.264 | n.s. | no |
| grid | QFT-adder-6 | a = 5, b = 7 | tket O2 | +0.110 | [+0.093, +0.129] | <5e-05 | **higher** | yes | +0.032 | [-0.040, +0.095] | 0.171 | n.s. | no |
| grid | W-8 (tree) | n = 8 | Qiskit O3 | +0.140 | [+0.071, +0.216] | <5e-05 | **higher** | yes | +0.140 | [+0.071, +0.216] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 8 | tket O2 | +0.110 | [+0.019, +0.166] | <5e-05 | **higher** | yes | +0.110 | [+0.019, +0.166] | 1.0e-04 | **higher** | yes |
| grid | W-8 (tree) | n = 7 | Qiskit O3 | +0.228 | [+0.175, +0.274] | <5e-05 | **higher** | yes | +0.228 | [+0.175, +0.274] | <5e-05 | **higher** | yes |
| grid | W-8 (tree) | n = 7 | tket O2 | +0.147 | [+0.059, +0.206] | <5e-05 | **higher** | yes | +0.147 | [+0.057, +0.206] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 101101 | Qiskit O3 | +0.030 | [+0.000, +0.083] | 0.022 | **higher** | no | +0.042 | [+0.014, +0.092] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 101101 | tket O2 | -0.172 | [-0.304, +0.066] | 0.963 | n.s. | no | -0.172 | [-0.304, +0.067] | 0.963 | n.s. | no |
| grid | Hidden-shift-6 | shift 011010 | Qiskit O3 | +0.031 | [+0.004, +0.071] | 1.0e-03 | **higher** | yes | +0.041 | [+0.021, +0.069] | <5e-05 | **higher** | yes |
| grid | Hidden-shift-6 | shift 011010 | tket O2 | -0.190 | [-0.316, +0.037] | 0.963 | n.s. | no | -0.190 | [-0.316, +0.036] | 0.966 | n.s. | no |
