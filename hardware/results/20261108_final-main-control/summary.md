# Control run: final against v0.6.0 quspect circuits (one calibration, back to back, 3 rounds x 4000 shots)

55 jobs (including the bit-order probe); distinct calibration updates during the run: 1 (from derived_calibration.json; the calibration snapshots are not published).

| Graph | Circuit | quspect final: CZ / depth / p | quspect v0.6.0: CZ / depth / p | Qiskit O3: CZ / p | final - v0.6.0 [CI] | final - Qiskit [CI] | v0.6.0 - Qiskit [CI] |
|---|---|---|---|---|---|---|---|
| chain | BV-10 | 16 / 22 / **0.568** | 16 / 22 / 0.561 | 30 / 0.029 | +0.007 [-0.009, +0.022] 0 | +0.539 [+0.478, +0.579] + | +0.532 [+0.483, +0.566] + |
| chain | IQFT-6 | 39 / 48 / **0.428** | 40 / 48 / 0.480 | 57 / 0.192 | -0.053 [-0.100, +0.004] 0 | +0.236 [+0.210, +0.269] + | +0.288 [+0.264, +0.315] + |
| chain | Adder-8 | 45 / 72 / **0.232** | 65 / 115 / 0.141 | 82 / 0.080 | +0.091 [+0.056, +0.119] + | +0.152 [+0.119, +0.177] + | +0.061 [+0.048, +0.072] + |
| grid | BV-10 | 11 / 19 / **0.438** | 13 / 21 / 0.385 | 18 / 0.329 | +0.052 [+0.021, +0.081] + | +0.109 [+0.094, +0.124] + | +0.056 [+0.029, +0.082] + |
| grid | IQFT-6 | 32 / 52 / **0.265** | 35 / 49 / 0.324 | 45 / 0.258 | -0.060 [-0.082, -0.040] − | +0.007 [-0.039, +0.046] 0 | +0.067 [+0.040, +0.096] + |
| grid | Adder-8 | 43 / 79 / **0.109** | 58 / 103 / 0.094 | 73 / 0.146 | +0.015 [+0.004, +0.026] + | -0.037 [-0.057, -0.013] − | -0.052 [-0.070, -0.035] − |
