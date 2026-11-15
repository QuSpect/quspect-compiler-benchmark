# Equivalence verification summary (final version, quspect be4ecda: all quspect_O3 outputs that use numerical instantiation)

| Suite | Cases | equivalent | equivalent_up_to_global_phase | probably_equivalent | not_equivalent | timeout |
|---|---|---|---|---|---|---|
| numeric-arxiv | 168 | 6 | 159 | 3 | 0 | 0 |
| numeric-devset | 167 | 4 | 131 | 32 | 0 | 0 |
| numeric-full | 85 | 1 | 56 | 27 | 0 | 1 |
| **Total** | 420 | 11 | 346 | 62 | 0 | 1 |

## Deciding method

| Verdict | Method | Cases |
|---|---|---|
| equivalent | QCEC alternating (DD) | 11 |
| equivalent_up_to_global_phase | QCEC ZX | 80 |
| equivalent_up_to_global_phase | QCEC alternating (DD) | 261 |
| equivalent_up_to_global_phase | stim (Clifford tableau) | 5 |
| probably_equivalent | dense statevector (3 random product inputs) | 62 |

## Inconclusive cases

| Set | Circuit | Topology | 2q gates | Active qubits | Note |
|---|---|---|---|---|---|
| numeric-full | qaoa_32 | grid_5x7 | 322 | 33 | timeout  |
