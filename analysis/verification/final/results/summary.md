# Equivalence verification summary (final version, quspect be4ecda: all quspect_O3 outputs with more than 20 physical qubits)

| Suite | Cases | equivalent | equivalent_up_to_global_phase | probably_equivalent | not_equivalent | timeout |
|---|---|---|---|---|---|---|
| Large-20 (CZ) | 80 | 0 | 15 | 0 | 0 | 65 |
| Synthetic 20q heavy-hex + 32/50q (CZ) | 77 | 1 | 35 | 7 | 0 | 34 |
| Standard-42 >20 phys. qubits (CZ) | 21 | 0 | 15 | 5 | 0 | 1 |
| Standard-42 >20 phys. qubits (CX) | 21 | 2 | 12 | 7 | 0 | 0 |
| Standard-42 >20 phys. qubits (IBM) | 21 | 0 | 12 | 9 | 0 | 0 |
| **Total** | 220 | 3 | 89 | 28 | 0 | 100 |

## Deciding method

| Verdict | Method | Cases |
|---|---|---|
| equivalent | QCEC alternating (DD) | 3 |
| equivalent_up_to_global_phase | QCEC ZX | 17 |
| equivalent_up_to_global_phase | QCEC alternating (DD) | 42 |
| equivalent_up_to_global_phase | stim (Clifford tableau) | 30 |
| probably_equivalent | dense statevector (3 random product inputs) | 28 |

## Inconclusive cases

| Set | Circuit | Topology | 2q gates | Active qubits | Note |
|---|---|---|---|---|---|
| cz-full | heisenberg_32 | full_32 | 279 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | heisenberg_32 | grid_5x7 | 279 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | heisenberg_32 | heavy_hex_d5 | 279 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | heisenberg_32 | line_32 | 279 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | heisenberg_50 | full_50 | 441 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | heisenberg_50 | grid_7x8 | 441 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | heisenberg_50 | heavy_hex_d5 | 447 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | heisenberg_50 | line_50 | 441 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qaoa_32 | full_32 | 189 |  | timeout killed after >900s |
| cz-full | qaoa_32 | grid_5x7 | 322 | 33 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qaoa_32 | heavy_hex_d5 | 497 | 35 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qaoa_32 | line_32 | 929 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qaoa_50 | full_50 | 295 |  | timeout killed after >900s |
| cz-full | qaoa_50 | grid_7x8 | 575 |  | timeout killed after >900s |
| cz-full | qaoa_50 | heavy_hex_d5 | 909 |  | timeout killed after >900s |
| cz-full | qft_32 | full_32 | 684 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_32 | grid_5x7 | 1323 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_32 | heavy_hex_d5 | 1397 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_32 | line_32 | 1434 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_50 | full_50 | 1198 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_50 | grid_7x8 | 2702 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_50 | heavy_hex_d5 | 3384 | 51 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_50 | line_50 | 3673 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | random_20 | heavy_hex_d5 | 702 |  | timeout killed after >900s |
| cz-full | random_20 | heavy_hex_d5 | 707 |  | timeout killed after >900s |
| cz-full | random_20 | heavy_hex_d5 | 703 |  | timeout killed after >900s |
| cz-full | random_32 | full_32 | 342 |  | timeout killed after >900s |
| cz-full | random_32 | grid_5x7 | 1484 |  | timeout killed after >900s |
| cz-full | random_32 | heavy_hex_d5 | 2423 |  | timeout killed after >900s |
| cz-full | random_32 | line_32 | 5463 |  | timeout killed after >900s |
| cz-full | random_50 | full_50 | 850 |  | timeout killed after >900s |
| cz-full | random_50 | grid_7x8 | 5320 |  | timeout killed after >900s |
| cz-full | random_50 | heavy_hex_d5 | 9084 |  | timeout killed after >900s |
| cz-full | random_50 | line_50 | 25300 |  | timeout worker process exited unexpectedly |
| cz-large_std | custom_clifford_t_60 | full_60 | 1776 |  | timeout killed after >900s |
| cz-large_std | custom_clifford_t_60 | grid_7x9 | 14247 | 63 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | custom_clifford_t_60 | heavy_hex_d7 | 21781 |  | timeout worker process exited unexpectedly |
| cz-large_std | custom_clifford_t_60 | line_60 | 67875 |  | timeout worker process exited unexpectedly |
| cz-large_std | mqt_qpeinexact_60 | full_60 | 1712 | 60 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | mqt_qpeinexact_60 | grid_7x9 | 3779 |  | timeout killed after >900s |
| cz-large_std | mqt_qpeinexact_60 | heavy_hex_d7 | 4753 |  | timeout killed after >900s |
| cz-large_std | mqt_qpeinexact_60 | line_60 | 5156 | 60 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | mqt_vqe_two_local_60 | full_60 | 5310 |  | timeout killed after >900s |
| cz-large_std | mqt_vqe_two_local_60 | grid_7x9 | 12887 |  | timeout killed after >900s |
| cz-large_std | mqt_vqe_two_local_60 | heavy_hex_d7 | 14065 |  | timeout killed after >900s |
| cz-large_std | mqt_vqe_two_local_60 | line_60 | 10618 | 60 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qasmbench_multiplier_75 | full_75 | 5666 | 75 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qasmbench_multiplier_75 | grid_8x10 | 12900 | 78 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qasmbench_multiplier_75 | heavy_hex_d7 | 17009 |  | timeout killed after >900s |
| cz-large_std | qasmbench_multiplier_75 | line_75 | 21901 |  | timeout worker process exited unexpectedly |
| cz-large_std | qasmbench_qugan_71 | full_71 | 381 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qugan_71 | grid_8x9 | 559 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qugan_71 | heavy_hex_d7 | 793 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qugan_71 | line_71 | 655 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qv_100 | full_100 | 14831 |  | timeout worker process exited unexpectedly |
| cz-large_std | qasmbench_qv_100 | grid_10x10 | 60364 |  | timeout worker process exited unexpectedly |
| cz-large_std | qasmbench_qv_100 | heavy_hex_d7 | 89787 |  | timeout worker process exited unexpectedly |
| cz-large_std | qasmbench_qv_100 | line_100 | 249641 |  | timeout killed after >900s |
| cz-large_std | qiskit_aqft_80 | grid_8x10 | 4010 |  | timeout killed after >900s |
| cz-large_std | qiskit_aqft_80 | heavy_hex_d7 | 5327 |  | timeout killed after >900s |
| cz-large_std | qiskit_aqft_80 | line_80 | 7514 | 80 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_draper_adder_64 | full_64 | 2289 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_draper_adder_64 | grid_8x8 | 4878 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_draper_adder_64 | heavy_hex_d7 | 6235 | 70 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_draper_adder_64 | line_64 | 6465 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | full_64 | 1008 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | grid_8x8 | 1008 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | heavy_hex_d7 | 2222 | 69 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | line_64 | 4086 |  | timeout killed after >900s |
| cz-large_std | qiskit_hrs_multiplier_41 | full_41 | 8590 | 41 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_hrs_multiplier_41 | grid_6x7 | 14166 | 42 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_hrs_multiplier_41 | heavy_hex_d5 | 16902 |  | timeout worker process exited unexpectedly |
| cz-large_std | qiskit_hrs_multiplier_41 | line_41 | 17079 |  | timeout worker process exited unexpectedly |
| cz-large_std | qiskit_qaoa_3reg_64 | full_64 | 572 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_3reg_64 | grid_8x8 | 1327 |  | timeout killed after >900s |
| cz-large_std | qiskit_qaoa_3reg_64 | heavy_hex_d7 | 2157 |  | timeout killed after >900s |
| cz-large_std | qiskit_qaoa_3reg_64 | line_64 | 5624 |  | timeout killed after >900s |
| cz-large_std | qiskit_qaoa_sk_40 | full_40 | 3120 | 40 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_sk_40 | grid_6x7 | 5328 | 42 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_sk_40 | heavy_hex_d5 | 4944 | 40 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_sk_40 | line_40 | 4640 | 40 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qpe_random_u_42 | full_42 | 1128 |  | timeout killed after >900s |
| cz-large_std | qiskit_qpe_random_u_42 | grid_6x7 | 2306 |  | timeout killed after >900s |
| cz-large_std | qiskit_qpe_random_u_42 | heavy_hex_d5 | 2450 |  | timeout killed after >900s |
| cz-large_std | qiskit_qpe_random_u_42 | line_42 | 2542 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | full_48 | 1134 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | grid_6x8 | 2881 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | heavy_hex_d5 | 4203 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | line_48 | 8523 |  | timeout killed after >900s |
| cz-large_std | qiskit_rgqft_multiplier_40 | full_40 | 4014 | 40 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_rgqft_multiplier_40 | grid_6x7 | 9104 | 40 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_rgqft_multiplier_40 | heavy_hex_d5 | 12949 |  | timeout killed after >900s |
| cz-large_std | qiskit_rgqft_multiplier_40 | line_40 | 18243 |  | timeout worker process exited unexpectedly |
| cz-large_std | qiskit_tfim_2d_trotter_49 | full_49 | 838 | 49 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_tfim_2d_trotter_49 | grid_7x7 | 838 | 49 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_tfim_2d_trotter_49 | heavy_hex_d5 | 2100 | 49 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_tfim_2d_trotter_49 | line_49 | 4235 | 49 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_vbe_adder_73 | grid_8x10 | 510 |  | timeout killed after >900s |
| cz-large_std | qiskit_vbe_adder_73 | heavy_hex_d7 | 509 |  | timeout killed after >900s |
| cz-qasm | qasmbench_swap_test_25 | heavy_hex_d5 | 129 | 26 | timeout out of memory (2.7 GB per process on the node) |
