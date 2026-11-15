# Main run with the final circuits (2026-11-08) against the v0.6.0 main run (2026-11-02)

55 jobs (including one bit-order probe), UTC 10:11:10-10:13:12 (2026-11-08); distinct calibration updates / distinct sets of calibration metrics over the 6 submissions: 1 / {'QZ01-repetition_code': 1, 'QZ01-surface_code': 1} (from derived_calibration.json; the calibration snapshots are not published). ESP and p / ESP below are derived from the same unpublished calibration data.

## Cells (3 rounds x 4000 shots, 95% Wilson)

| Graph | Circuit | Compiler | CZ v0.6.0 -> final | depth v0.6.0 -> final | p (11-02) | p (11-08) [95% Wilson] | per round | ESP (11-08) |
|---|---|---|---|---|--:|---|---|--:|
| chain | BV-10 | quspect O3 | 16 -> 16 | 22 -> 22 | 0.543 | **0.579** [0.570, 0.588] | 0.584 / 0.571 / 0.583 | 0.703 |
| chain | BV-10 | Qiskit O3 | 30 -> 30 | 60 -> 60 | 0.061 | **0.039** [0.036, 0.043] | 0.053 / 0.033 / 0.032 | 0.626 |
| chain | BV-10 | tket O2 | 25 -> 25 | 48 -> 48 | 0.249 | **0.266** [0.258, 0.274] | 0.280 / 0.259 / 0.259 | 0.660 |
| chain | IQFT-6 | quspect O3 | 40 -> 39 | 48 -> 48 | 0.459 | **0.451** [0.443, 0.460] | 0.458 / 0.441 / 0.455 | 0.686 |
| chain | IQFT-6 | Qiskit O3 | 57 -> 57 | 69 -> 69 | 0.211 | **0.192** [0.185, 0.199] | 0.217 / 0.176 / 0.183 | 0.603 |
| chain | IQFT-6 | tket O2 | 45 -> 45 | 53 -> 53 | 0.394 | **0.378** [0.369, 0.386] | 0.401 / 0.388 / 0.344 | 0.640 |
| chain | Adder-8 | quspect O3 | 65 -> 45 | 115 -> 72 | 0.127 | **0.247** [0.240, 0.255] | 0.255 / 0.250 / 0.238 | 0.639 |
| chain | Adder-8 | Qiskit O3 | 82 -> 82 | 139 -> 139 | 0.095 | **0.090** [0.085, 0.096] | 0.092 / 0.094 / 0.085 | 0.475 |
| chain | Adder-8 | tket O2 | 71 -> 71 | 125 -> 125 | 0.087 | **0.047** [0.043, 0.051] | 0.059 / 0.051 / 0.030 | 0.528 |
| grid | BV-10 | quspect O3 | 13 -> 11 | 21 -> 19 | 0.417 | **0.438** [0.429, 0.446] | 0.439 / 0.470 / 0.404 | 0.756 |
| grid | BV-10 | Qiskit O3 | 18 -> 18 | 30 -> 30 | 0.262 | **0.304** [0.296, 0.313] | 0.359 / 0.240 / 0.313 | 0.703 |
| grid | BV-10 | tket O2 | 24 -> 24 | 31 -> 31 | 0.286 | **0.316** [0.307, 0.324] | 0.321 / 0.323 / 0.303 | 0.681 |
| grid | IQFT-6 | quspect O3 | 35 -> 32 | 49 -> 52 | 0.360 | **0.382** [0.373, 0.391] | 0.401 / 0.381 / 0.363 | 0.741 |
| grid | IQFT-6 | Qiskit O3 | 45 -> 45 | 70 -> 70 | 0.244 | **0.265** [0.257, 0.273] | 0.295 / 0.237 / 0.263 | 0.671 |
| grid | IQFT-6 | tket O2 | 51 -> 51 | 88 -> 88 | 0.221 | **0.157** [0.150, 0.163] | 0.154 / 0.157 / 0.159 | 0.653 |
| grid | Adder-8 | quspect O3 | 58 -> 43 | 103 -> 79 | 0.119 | **0.089** [0.084, 0.094] | 0.102 / 0.094 / 0.069 | 0.683 |
| grid | Adder-8 | Qiskit O3 | 73 -> 73 | 121 -> 121 | 0.131 | **0.166** [0.159, 0.172] | 0.162 / 0.167 / 0.168 | 0.575 |
| grid | Adder-8 | tket O2 | 72 -> 72 | 114 -> 114 | 0.048 | **0.045** [0.041, 0.049] | 0.046 / 0.047 / 0.042 | 0.562 |

## Pairwise comparisons (quspect - baseline; hierarchical bootstrap 95% CI, B = 20000; BH: two-sided Benjamini-Hochberg over the 12 comparisons, q = 0.05)

| Graph | Circuit | Baseline | 11-02 delta [CI] | 11-02 | 11-08 delta [CI] | 11-08 p_boot | 11-08 | 11-08 BH | rounds won |
|---|---|---|---|:-:|---|--:|:-:|:-:|--:|
| chain | BV-10 | Qiskit O3 | +0.481 [+0.458, +0.502] | + | +0.540 [+0.527, +0.553] | <5e-05 | + | + | 3/3 |
| chain | BV-10 | tket O2 | +0.294 [+0.252, +0.333] | + | +0.314 [+0.299, +0.328] | <5e-05 | + | + | 3/3 |
| chain | IQFT-6 | Qiskit O3 | +0.248 [+0.218, +0.271] | + | +0.259 [+0.240, +0.277] | <5e-05 | + | + | 3/3 |
| chain | IQFT-6 | tket O2 | +0.065 [+0.039, +0.087] | + | +0.074 [+0.046, +0.110] | <5e-05 | + | + | 3/3 |
| chain | Adder-8 | Qiskit O3 | +0.032 [+0.004, +0.055] | + | +0.157 [+0.147, +0.167] | <5e-05 | + | + | 3/3 |
| chain | Adder-8 | tket O2 | +0.041 [+0.016, +0.060] | + | +0.200 [+0.190, +0.211] | <5e-05 | + | + | 3/3 |
| grid | BV-10 | Qiskit O3 | +0.155 [+0.134, +0.180] | + | +0.133 [+0.075, +0.226] | <5e-05 | + | + | 3/3 |
| grid | BV-10 | tket O2 | +0.131 [+0.111, +0.152] | + | +0.122 [+0.098, +0.148] | <5e-05 | + | + | 3/3 |
| grid | IQFT-6 | Qiskit O3 | +0.116 [+0.099, +0.132] | + | +0.117 [+0.095, +0.143] | <5e-05 | + | + | 3/3 |
| grid | IQFT-6 | tket O2 | +0.139 [+0.127, +0.152] | + | +0.225 [+0.203, +0.247] | <5e-05 | + | + | 3/3 |
| grid | Adder-8 | Qiskit O3 | -0.013 [-0.029, +0.007] | 0 | -0.077 [-0.098, -0.058] | 1.000 | − | − | 0/3 |
| grid | Adder-8 | tket O2 | +0.071 [+0.058, +0.082] | + | +0.044 [+0.029, +0.057] | <5e-05 | + | + | 3/3 |

Tally: 11-02 11/12 higher, 11 significantly higher, 0 significantly lower (BH 11/0); 11-08 11/12 higher, 11 significantly higher, 1 significantly lower (BH 11/1).

CZ count: 29%-47% fewer than Qiskit O3 (mean 39%), 13%-54% fewer than tket O2 (mean 36%); lowest (<=) in every scenario: {'n_cz': True, 'depth_cz': True, 'n_su2': True, 'depth': True}.
The baseline circuits are byte-identical in both runs; their success probability changed by at most 0.064 from 11-02 to 11-08 (device drift). Mean standard deviation of one circuit between rounds: 0.017 (11-02: 0.018).
log p against total depth: Spearman -0.80 (Pearson -0.73); against CZ count: Spearman -0.64 (Pearson -0.62); 11-02: Spearman -0.81 and -0.72; p / ESP = 0.06-0.82.

## Baseline drift (identical baseline circuits)

| Graph | Circuit | Compiler | p 11-02 | p 11-08 | change |
|---|---|---|--:|--:|--:|
| chain | BV-10 | Qiskit O3 | 0.061 | 0.039 | -0.022 |
| chain | BV-10 | tket O2 | 0.249 | 0.266 | +0.017 |
| chain | IQFT-6 | Qiskit O3 | 0.211 | 0.192 | -0.019 |
| chain | IQFT-6 | tket O2 | 0.394 | 0.378 | -0.016 |
| chain | Adder-8 | Qiskit O3 | 0.095 | 0.090 | -0.005 |
| chain | Adder-8 | tket O2 | 0.087 | 0.047 | -0.040 |
| grid | BV-10 | Qiskit O3 | 0.262 | 0.304 | +0.042 |
| grid | BV-10 | tket O2 | 0.286 | 0.316 | +0.030 |
| grid | IQFT-6 | Qiskit O3 | 0.244 | 0.265 | +0.021 |
| grid | IQFT-6 | tket O2 | 0.221 | 0.157 | -0.064 |
| grid | Adder-8 | Qiskit O3 | 0.131 | 0.166 | +0.034 |
| grid | Adder-8 | tket O2 | 0.048 | 0.045 | -0.003 |
