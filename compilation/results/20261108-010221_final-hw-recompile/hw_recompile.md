# Hardware circuits recompiled (quspect `be4ecda`, compile only)

## main_v0.6.0

| chip | scenario | seed | CZ old -> new | depth old -> new | CZ depth old -> new | identical circuit | Qiskit O3 CZ | tket O2 CZ |
|---|---|---|---|---|---|---|---|---|
| repetition_code | bv_ones_10 | 0 | 16 -> 16 | 22 -> 22 | 11 -> 11 | yes | 30 | 25 |
| repetition_code | iqft_6 | 0 | 40 -> 39 | 48 -> 48 | 25 -> 24 | no | 57 | 45 |
| repetition_code | adder_8 | 0 | 65 -> 45 | 115 -> 72 | 59 -> 37 | no | 82 | 71 |
| surface_code | bv_ones_10 | 0 | 13 -> 11 | 21 -> 19 | 13 -> 11 | no | 18 | 24 |
| surface_code | iqft_6 | 0 | 35 -> 32 | 49 -> 52 | 32 -> 28 | no | 45 | 51 |
| surface_code | adder_8 | 0 | 58 -> 43 | 103 -> 79 | 51 -> 39 | no | 73 | 72 |

6 entries; CZ fewer 5, same 1, more 0; median CZ change -2.5; byte-identical circuits 1

## extended

| chip | scenario | seed | CZ old -> new | depth old -> new | CZ depth old -> new | identical circuit | Qiskit O3 CZ | tket O2 CZ |
|---|---|---|---|---|---|---|---|---|
| repetition_code | bv10_a | 0 | 16 -> 16 | 22 -> 22 | 11 -> 11 | yes | 30 | 25 |
| repetition_code | bv10_a | 1 | 16 -> 16 | 22 -> 22 | 11 -> 11 | yes | 30 | 25 |
| repetition_code | bv10_a | 2 | 16 -> 16 | 22 -> 22 | 11 -> 11 | yes | 30 | 25 |
| repetition_code | bv10_b | 0 | 12 -> 12 | 18 -> 18 | 9 -> 9 | yes | 25 | 14 |
| repetition_code | bv10_b | 1 | 12 -> 12 | 18 -> 18 | 9 -> 9 | yes | 22 | 14 |
| repetition_code | bv10_b | 2 | 12 -> 12 | 18 -> 18 | 9 -> 9 | yes | 25 | 14 |
| repetition_code | iqft6_a | 0 | 40 -> 39 | 48 -> 48 | 25 -> 24 | no | 57 | 45 |
| repetition_code | iqft6_a | 1 | 40 -> 39 | 48 -> 48 | 25 -> 24 | no | 63 | 45 |
| repetition_code | iqft6_a | 2 | 40 -> 39 | 48 -> 48 | 25 -> 24 | no | 63 | 45 |
| repetition_code | iqft6_b | 0 | 40 -> 40 | 48 -> 49 | 25 -> 25 | no | 57 | 45 |
| repetition_code | iqft6_b | 1 | 40 -> 40 | 48 -> 49 | 25 -> 25 | no | 63 | 45 |
| repetition_code | iqft6_b | 2 | 40 -> 40 | 48 -> 49 | 25 -> 25 | no | 63 | 45 |
| repetition_code | adder8_a | 0 | 65 -> 45 | 115 -> 72 | 59 -> 37 | no | 82 | 71 |
| repetition_code | adder8_a | 1 | 65 -> 45 | 115 -> 72 | 59 -> 37 | no | 82 | 71 |
| repetition_code | adder8_a | 2 | 65 -> 45 | 115 -> 72 | 59 -> 37 | no | 82 | 71 |
| repetition_code | adder8_b | 0 | 65 -> 45 | 115 -> 72 | 59 -> 37 | no | 82 | 71 |
| repetition_code | adder8_b | 1 | 65 -> 45 | 115 -> 72 | 59 -> 37 | no | 82 | 71 |
| repetition_code | adder8_b | 2 | 65 -> 45 | 115 -> 72 | 59 -> 37 | no | 82 | 71 |
| repetition_code | qaoa8_a | 0 | 41 -> 31 | 31 -> 38 | 16 -> 19 | no | 51 | 59 |
| repetition_code | qaoa8_a | 1 | 41 -> 31 | 30 -> 37 | 16 -> 19 | no | 51 | 59 |
| repetition_code | qaoa8_a | 2 | 41 -> 37 | 31 -> 27 | 16 -> 16 | no | 51 | 59 |
| repetition_code | qaoa8_b | 0 | 41 -> 39 | 42 -> 37 | 22 -> 20 | no | 57 | 63 |
| repetition_code | qaoa8_b | 1 | 41 -> 38 | 42 -> 31 | 24 -> 18 | no | 58 | 63 |
| repetition_code | qaoa8_b | 2 | 41 -> 39 | 42 -> 37 | 22 -> 20 | no | 57 | 63 |
| repetition_code | ghz10_a | 0 | 12 -> 12 | 13 -> 13 | 6 -> 6 | yes | 19 | 16 |
| repetition_code | ghz10_a | 1 | 12 -> 12 | 13 -> 13 | 6 -> 6 | yes | 22 | 16 |
| repetition_code | ghz10_a | 2 | 12 -> 12 | 13 -> 13 | 6 -> 6 | yes | 18 | 16 |
| repetition_code | ghz10_b | 0 | 18 -> 16 | 28 -> 20 | 15 -> 11 | no | 22 | 42 |
| repetition_code | ghz10_b | 1 | 18 -> 16 | 28 -> 20 | 15 -> 11 | no | 22 | 42 |
| repetition_code | ghz10_b | 2 | 18 -> 16 | 30 -> 20 | 15 -> 11 | no | 22 | 42 |
| repetition_code | grover3_a | 0 | 29 -> 9 | 58 -> 19 | 29 -> 9 | no | 45 | 31 |
| repetition_code | grover3_a | 1 | 29 -> 9 | 58 -> 19 | 29 -> 9 | no | 45 | 31 |
| repetition_code | grover3_a | 2 | 29 -> 9 | 58 -> 19 | 29 -> 9 | no | 45 | 31 |
| repetition_code | grover3_b | 0 | 29 -> 9 | 59 -> 19 | 29 -> 9 | no | 45 | 31 |
| repetition_code | grover3_b | 1 | 29 -> 9 | 59 -> 19 | 29 -> 9 | no | 45 | 31 |
| repetition_code | grover3_b | 2 | 29 -> 9 | 59 -> 19 | 29 -> 9 | no | 45 | 31 |
| repetition_code | draper6_a | 0 | 31 -> 29 | 40 -> 40 | 21 -> 20 | no | 45 | 48 |
| repetition_code | draper6_a | 1 | 31 -> 29 | 40 -> 40 | 21 -> 20 | no | 45 | 48 |
| repetition_code | draper6_a | 2 | 31 -> 29 | 40 -> 40 | 21 -> 20 | no | 45 | 48 |
| repetition_code | draper6_b | 0 | 31 -> 29 | 40 -> 40 | 21 -> 20 | no | 45 | 48 |
| repetition_code | draper6_b | 1 | 31 -> 29 | 40 -> 40 | 21 -> 20 | no | 45 | 48 |
| repetition_code | draper6_b | 2 | 31 -> 29 | 40 -> 40 | 21 -> 20 | no | 45 | 48 |
| repetition_code | w8_a | 0 | 20 -> 20 | 19 -> 19 | 9 -> 9 | yes | 20 | 20 |
| repetition_code | w8_a | 1 | 20 -> 20 | 19 -> 19 | 9 -> 9 | yes | 20 | 20 |
| repetition_code | w8_a | 2 | 20 -> 20 | 19 -> 18 | 9 -> 9 | no | 23 | 20 |
| repetition_code | w8_b | 0 | 15 -> 15 | 19 -> 18 | 9 -> 9 | no | 15 | 15 |
| repetition_code | w8_b | 1 | 15 -> 15 | 19 -> 18 | 9 -> 9 | no | 15 | 15 |
| repetition_code | w8_b | 2 | 15 -> 15 | 18 -> 18 | 9 -> 9 | yes | 15 | 15 |
| repetition_code | hshift6_a | 0 | 33 -> 28 | 48 -> 42 | 24 -> 21 | no | 42 | 59 |
| repetition_code | hshift6_a | 1 | 33 -> 28 | 48 -> 42 | 24 -> 21 | no | 42 | 59 |
| repetition_code | hshift6_a | 2 | 33 -> 28 | 48 -> 42 | 24 -> 21 | no | 42 | 59 |
| repetition_code | hshift6_b | 0 | 33 -> 26 | 49 -> 39 | 24 -> 19 | no | 42 | 59 |
| repetition_code | hshift6_b | 1 | 33 -> 26 | 49 -> 39 | 24 -> 19 | no | 42 | 59 |
| repetition_code | hshift6_b | 2 | 33 -> 26 | 49 -> 39 | 24 -> 19 | no | 42 | 59 |
| surface_code | bv10_a | 0 | 13 -> 11 | 21 -> 19 | 13 -> 11 | no | 18 | 24 |
| surface_code | bv10_a | 1 | 11 -> 11 | 19 -> 19 | 11 -> 11 | yes | 15 | 24 |
| surface_code | bv10_a | 2 | 12 -> 11 | 21 -> 19 | 12 -> 11 | no | 15 | 24 |
| surface_code | bv10_b | 0 | 10 -> 9 | 14 -> 15 | 10 -> 9 | no | 10 | 16 |
| surface_code | bv10_b | 1 | 8 -> 8 | 13 -> 13 | 8 -> 8 | yes | 10 | 16 |
| surface_code | bv10_b | 2 | 9 -> 9 | 17 -> 17 | 9 -> 9 | yes | 10 | 16 |
| surface_code | iqft6_a | 0 | 35 -> 32 | 49 -> 52 | 32 -> 28 | no | 45 | 51 |
| surface_code | iqft6_a | 1 | 35 -> 33 | 49 -> 51 | 32 -> 29 | no | 45 | 51 |
| surface_code | iqft6_a | 2 | 35 -> 32 | 49 -> 48 | 32 -> 27 | no | 45 | 51 |
| surface_code | iqft6_b | 0 | 35 -> 32 | 49 -> 52 | 32 -> 28 | no | 45 | 51 |
| surface_code | iqft6_b | 1 | 35 -> 33 | 49 -> 51 | 32 -> 29 | no | 45 | 51 |
| surface_code | iqft6_b | 2 | 35 -> 32 | 49 -> 48 | 32 -> 27 | no | 45 | 51 |
| surface_code | adder8_a | 0 | 58 -> 43 | 103 -> 79 | 51 -> 39 | no | 73 | 72 |
| surface_code | adder8_a | 1 | 58 -> 39 | 107 -> 73 | 53 -> 36 | no | 73 | 72 |
| surface_code | adder8_a | 2 | 58 -> 39 | 107 -> 67 | 53 -> 34 | no | 76 | 72 |
| surface_code | adder8_b | 0 | 58 -> 43 | 103 -> 77 | 51 -> 39 | no | 73 | 72 |
| surface_code | adder8_b | 1 | 58 -> 40 | 107 -> 73 | 53 -> 36 | no | 73 | 72 |
| surface_code | adder8_b | 2 | 58 -> 38 | 107 -> 66 | 53 -> 33 | no | 76 | 72 |
| surface_code | qaoa8_a | 0 | 29 -> 25 | 27 -> 27 | 14 -> 13 | no | 34 | 37 |
| surface_code | qaoa8_a | 1 | 28 -> 24 | 25 -> 31 | 14 -> 15 | no | 31 | 37 |
| surface_code | qaoa8_a | 2 | 30 -> 25 | 21 -> 21 | 13 -> 10 | no | 33 | 37 |
| surface_code | qaoa8_b | 0 | 29 -> 25 | 29 -> 30 | 15 -> 16 | no | 33 | 37 |
| surface_code | qaoa8_b | 1 | 27 -> 23 | 20 -> 17 | 11 -> 11 | no | 33 | 37 |
| surface_code | qaoa8_b | 2 | 29 -> 25 | 28 -> 27 | 18 -> 14 | no | 33 | 37 |
| surface_code | ghz10_a | 0 | 9 -> 9 | 11 -> 11 | 5 -> 5 | yes | 9 | 9 |
| surface_code | ghz10_a | 1 | 9 -> 9 | 11 -> 11 | 5 -> 5 | yes | 9 | 9 |
| surface_code | ghz10_a | 2 | 9 -> 9 | 11 -> 11 | 5 -> 5 | yes | 9 | 9 |
| surface_code | ghz10_b | 0 | 10 -> 10 | 14 -> 14 | 7 -> 7 | yes | 12 | 15 |
| surface_code | ghz10_b | 1 | 10 -> 10 | 13 -> 13 | 7 -> 7 | yes | 13 | 15 |
| surface_code | ghz10_b | 2 | 10 -> 10 | 13 -> 13 | 7 -> 7 | yes | 12 | 15 |
| surface_code | grover3_a | 0 | 29 -> 10 | 58 -> 20 | 29 -> 10 | no | 45 | 35 |
| surface_code | grover3_a | 1 | 29 -> 10 | 58 -> 20 | 29 -> 10 | no | 45 | 35 |
| surface_code | grover3_a | 2 | 29 -> 10 | 58 -> 20 | 29 -> 10 | no | 45 | 35 |
| surface_code | grover3_b | 0 | 29 -> 9 | 59 -> 19 | 29 -> 9 | no | 45 | 35 |
| surface_code | grover3_b | 1 | 29 -> 9 | 59 -> 19 | 29 -> 9 | no | 45 | 35 |
| surface_code | grover3_b | 2 | 29 -> 9 | 59 -> 19 | 29 -> 9 | no | 45 | 35 |
| surface_code | draper6_a | 0 | 26 -> 22 | 37 -> 31 | 19 -> 17 | no | 33 | 36 |
| surface_code | draper6_a | 1 | 26 -> 22 | 37 -> 31 | 19 -> 17 | no | 33 | 36 |
| surface_code | draper6_a | 2 | 27 -> 22 | 38 -> 31 | 20 -> 17 | no | 33 | 36 |
| surface_code | draper6_b | 0 | 26 -> 22 | 36 -> 31 | 19 -> 17 | no | 33 | 36 |
| surface_code | draper6_b | 1 | 26 -> 20 | 36 -> 30 | 19 -> 16 | no | 33 | 36 |
| surface_code | draper6_b | 2 | 27 -> 22 | 38 -> 31 | 20 -> 17 | no | 33 | 36 |
| surface_code | w8_a | 0 | 14 -> 14 | 13 -> 13 | 6 -> 6 | yes | 14 | 14 |
| surface_code | w8_a | 1 | 14 -> 14 | 13 -> 13 | 6 -> 6 | yes | 14 | 14 |
| surface_code | w8_a | 2 | 14 -> 14 | 13 -> 13 | 6 -> 6 | yes | 14 | 14 |
| surface_code | w8_b | 0 | 12 -> 12 | 12 -> 12 | 6 -> 6 | yes | 12 | 12 |
| surface_code | w8_b | 1 | 12 -> 12 | 12 -> 12 | 6 -> 6 | yes | 12 | 12 |
| surface_code | w8_b | 2 | 12 -> 12 | 12 -> 12 | 6 -> 6 | yes | 12 | 12 |
| surface_code | hshift6_a | 0 | 22 -> 22 | 37 -> 37 | 18 -> 18 | yes | 27 | 27 |
| surface_code | hshift6_a | 1 | 22 -> 20 | 37 -> 29 | 18 -> 15 | no | 27 | 27 |
| surface_code | hshift6_a | 2 | 22 -> 20 | 37 -> 29 | 18 -> 15 | no | 30 | 27 |
| surface_code | hshift6_b | 0 | 22 -> 22 | 37 -> 37 | 18 -> 18 | yes | 27 | 27 |
| surface_code | hshift6_b | 1 | 22 -> 17 | 37 -> 30 | 18 -> 15 | no | 27 | 27 |
| surface_code | hshift6_b | 2 | 22 -> 17 | 37 -> 30 | 18 -> 15 | no | 30 | 27 |

108 entries; CZ fewer 73, same 35, more 0; median CZ change -2.0; byte-identical circuits 29

