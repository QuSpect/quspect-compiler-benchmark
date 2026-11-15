# Equivalence verification summary (previous version, quspect 8ec73d8: all quspect_O3 outputs with more than 20 physical qubits)

| Suite | Cases | equivalent | equivalent_up_to_global_phase | probably_equivalent | not_equivalent | timeout |
|---|---|---|---|---|---|---|
| Large-20 (CZ) | 80 | 0 | 14 | 0 | 0 | 66 |
| Synthetic 20q heavy-hex + 32/50q (CZ) | 77 | 0 | 42 | 8 | 0 | 27 |
| Standard-42 >20 phys. qubits (CZ) | 21 | 0 | 18 | 3 | 0 | 0 |
| Standard-42 >20 phys. qubits (CX) | 21 | 3 | 11 | 7 | 0 | 0 |
| Standard-42 >20 phys. qubits (IBM) | 21 | 1 | 13 | 7 | 0 | 0 |
| **Total** | 220 | 4 | 98 | 25 | 0 | 93 |

## Deciding method

| Verdict | Method | Cases |
|---|---|---|
| equivalent | QCEC alternating (DD) | 4 |
| equivalent_up_to_global_phase | QCEC ZX | 38 |
| equivalent_up_to_global_phase | QCEC alternating (DD) | 30 |
| equivalent_up_to_global_phase | stim (Clifford tableau) | 30 |
| probably_equivalent | dense statevector (3 random product inputs) | 25 |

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
| cz-full | qaoa_32 | heavy_hex_d5 | 557 |  | timeout killed after >3900s |
| cz-full | qaoa_32 | line_32 | 1022 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qaoa_50 | line_50 | 2031 |  | timeout killed after >900s |
| cz-full | qft_32 | full_32 | 836 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_32 | grid_5x7 | 1445 | 33 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_32 | heavy_hex_d5 | 1612 | 32 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_32 | line_32 | 1435 | 32 | timeout  |
| cz-full | qft_50 | full_50 | 1520 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_50 | grid_7x8 | 2777 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_50 | heavy_hex_d5 | 3384 | 51 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | qft_50 | line_50 | 3673 | 50 | timeout out of memory (2.7 GB per process on the node) |
| cz-full | random_32 | full_32 | 342 |  | timeout killed after >900s |
| cz-full | random_32 | grid_5x7 | 1614 |  | timeout killed after >900s |
| cz-full | random_32 | heavy_hex_d5 | 2531 |  | timeout killed after >900s |
| cz-full | random_32 | line_32 | 5623 |  | timeout killed after >900s |
| cz-full | random_50 | full_50 | 850 |  | timeout killed after >900s |
| cz-full | random_50 | grid_7x8 | 5649 |  | timeout killed after >900s |
| cz-full | random_50 | heavy_hex_d5 | 9086 |  | timeout killed after >900s |
| cz-full | random_50 | line_50 | 25300 |  | timeout worker process exited unexpectedly |
| cz-large_std | custom_clifford_t_60 | full_60 | 1779 | 60 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | custom_clifford_t_60 | grid_7x9 | 14265 | 63 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | custom_clifford_t_60 | heavy_hex_d7 | 21781 |  | timeout worker process exited unexpectedly |
| cz-large_std | custom_clifford_t_60 | line_60 | 67875 |  | timeout worker process exited unexpectedly |
| cz-large_std | mqt_qpeinexact_60 | full_60 | 1980 | 60 | timeout  |
| cz-large_std | mqt_qpeinexact_60 | grid_7x9 | 3777 |  | timeout killed after >900s |
| cz-large_std | mqt_qpeinexact_60 | heavy_hex_d7 | 4753 |  | timeout killed after >900s |
| cz-large_std | mqt_qpeinexact_60 | line_60 | 5156 | 60 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | mqt_vqe_two_local_60 | full_60 | 5310 |  | timeout killed after >900s |
| cz-large_std | mqt_vqe_two_local_60 | grid_7x9 | 13117 |  | timeout killed after >900s |
| cz-large_std | mqt_vqe_two_local_60 | heavy_hex_d7 | 14065 |  | timeout killed after >900s |
| cz-large_std | mqt_vqe_two_local_60 | line_60 | 10618 | 60 | timeout  |
| cz-large_std | qasmbench_multiplier_75 | full_75 | 5666 | 75 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qasmbench_multiplier_75 | grid_8x10 | 13459 |  | timeout killed after >900s |
| cz-large_std | qasmbench_multiplier_75 | heavy_hex_d7 | 17681 |  | timeout killed after >900s |
| cz-large_std | qasmbench_multiplier_75 | line_75 | 24055 |  | timeout worker process exited unexpectedly |
| cz-large_std | qasmbench_qugan_71 | full_71 | 381 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qugan_71 | grid_8x9 | 579 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qugan_71 | heavy_hex_d7 | 872 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qugan_71 | line_71 | 856 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qv_100 | full_100 | 14831 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qv_100 | grid_10x10 | 60364 |  | timeout killed after >900s |
| cz-large_std | qasmbench_qv_100 | heavy_hex_d7 | 89787 |  | timeout worker process exited unexpectedly |
| cz-large_std | qasmbench_qv_100 | line_100 | 249641 |  | timeout killed after >900s |
| cz-large_std | qiskit_aqft_80 | grid_8x10 | 4197 |  | timeout killed after >900s |
| cz-large_std | qiskit_aqft_80 | heavy_hex_d7 | 5329 |  | timeout killed after >900s |
| cz-large_std | qiskit_aqft_80 | line_80 | 7514 |  | timeout killed after >900s |
| cz-large_std | qiskit_draper_adder_64 | full_64 | 2540 |  | timeout killed after >900s |
| cz-large_std | qiskit_draper_adder_64 | grid_8x8 | 4880 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_draper_adder_64 | heavy_hex_d7 | 6235 | 70 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_draper_adder_64 | line_64 | 6465 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | full_64 | 1008 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | grid_8x8 | 1008 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | heavy_hex_d7 | 2325 |  | timeout killed after >900s |
| cz-large_std | qiskit_heisenberg_2d_trotter_64 | line_64 | 4086 |  | timeout killed after >900s |
| cz-large_std | qiskit_hrs_multiplier_41 | full_41 | 9240 |  | timeout worker process exited unexpectedly |
| cz-large_std | qiskit_hrs_multiplier_41 | grid_6x7 | 14712 |  | timeout worker process exited unexpectedly |
| cz-large_std | qiskit_hrs_multiplier_41 | heavy_hex_d5 | 16869 | 45 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_hrs_multiplier_41 | line_41 | 18867 | 41 | timeout  |
| cz-large_std | qiskit_qaoa_3reg_64 | full_64 | 576 | 64 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_3reg_64 | heavy_hex_d7 | 2213 | 72 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_3reg_64 | line_64 | 5624 |  | timeout killed after >900s |
| cz-large_std | qiskit_qaoa_sk_40 | full_40 | 3120 | 40 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_sk_40 | grid_6x7 | 5328 | 42 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_qaoa_sk_40 | heavy_hex_d5 | 4944 | 40 | timeout  |
| cz-large_std | qiskit_qaoa_sk_40 | line_40 | 4640 |  | timeout killed after >900s |
| cz-large_std | qiskit_qpe_random_u_42 | full_42 | 1359 |  | timeout killed after >900s |
| cz-large_std | qiskit_qpe_random_u_42 | grid_6x7 | 2496 |  | timeout killed after >900s |
| cz-large_std | qiskit_qpe_random_u_42 | heavy_hex_d5 | 2942 |  | timeout killed after >900s |
| cz-large_std | qiskit_qpe_random_u_42 | line_42 | 2579 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | full_48 | 1134 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | grid_6x8 | 2898 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | heavy_hex_d5 | 4203 |  | timeout killed after >900s |
| cz-large_std | qiskit_quantum_volume_48 | line_48 | 8523 |  | timeout killed after >900s |
| cz-large_std | qiskit_rgqft_multiplier_40 | full_40 | 4014 | 40 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_rgqft_multiplier_40 | grid_6x7 | 9402 |  | timeout worker process exited unexpectedly |
| cz-large_std | qiskit_rgqft_multiplier_40 | heavy_hex_d5 | 12951 |  | timeout killed after >900s |
| cz-large_std | qiskit_rgqft_multiplier_40 | line_40 | 18245 |  | timeout worker process exited unexpectedly |
| cz-large_std | qiskit_tfim_2d_trotter_49 | full_49 | 838 | 49 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_tfim_2d_trotter_49 | grid_7x7 | 838 |  | timeout killed after >900s |
| cz-large_std | qiskit_tfim_2d_trotter_49 | heavy_hex_d5 | 2343 | 52 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_tfim_2d_trotter_49 | line_49 | 4365 |  | timeout killed after >900s |
| cz-large_std | qiskit_vbe_adder_73 | full_73 | 470 | 73 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_vbe_adder_73 | grid_8x10 | 875 | 73 | timeout out of memory (2.7 GB per process on the node) |
| cz-large_std | qiskit_vbe_adder_73 | heavy_hex_d7 | 886 |  | timeout killed after >900s |
| cz-large_std | qiskit_vbe_adder_73 | line_73 | 986 |  | timeout killed after >900s |
