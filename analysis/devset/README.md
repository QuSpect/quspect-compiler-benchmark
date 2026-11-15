# Development-set analysis

The development set (`devset`) has 157 circuits with 3-16 qubits; on the five topologies under the CZ gate
set this gives 785 cases. Its circuits and manifest are in `compilation/qasm_devset/`. This directory holds
the three small analyses of development-set results that the paper quotes. The development set shares no
circuit with the arXiv evaluation set; that check is `compilation/qasm_devset/check_arxiv_overlap.py`.

All commands are run from the repository root and only read `compilation/results/*/results.csv`.

| file | paper item | command |
|---|---|---|
| `stacked_components.py` -> `stacked_components.json`, `stacked_components.md` | Two-qubit ratio to Qiskit O3 on `devset` for the previous version and the three cumulatively enabled groups of components of the final version (subsection "Development process" and the end of the ablation section) | `python -m analysis.devset.stacked_components` |
| `classify_guoq_savings.py` -> `classify_guoq_savings.json` | "65% of GUOQ's savings came from rewrites inside CNOT-phase regions of the routed circuit" (introduction and the section on post-routing resynthesis) | `python -m analysis.devset.classify_guoq_savings` |
| `bqskit_repeatability.py` -> `bqskit_repeatability.json` | BQSKit 1.2.1 is not reproducible under a fixed seed: number of repeated runs and number of those with a different two-qubit count (section on the competitors) | `python -m analysis.devset.bqskit_repeatability` |
| `_common.py` | shared helpers (result loading, per-case medians, geometric mean) | |

## Definitions

**Stacked components.** Per case, the median over the successful seeds (0-2) of the two-qubit count of
quspect O3 divided by the same median of Qiskit O3; the table gives the geometric mean over the 785 cases.
Qiskit O3 ran once, in the job of the previous version. The four rows are the previous version,
"+ region resynthesis", "+ larger regions with candidate ranking and second start" and
"+ instantiation with the plain-SABRE family and recompilation". Each row contains all components of the
rows above it, so the differences are increments on a moving baseline, not independent attributions.

**GUOQ's savings.** GUOQ ran after Qiskit O3 with the coupling preserved (seed 0). Over the cases in which
it uses fewer two-qubit gates than the previous version of quspect O3, the gap (previous version minus GUOQ)
is summed; the part inside CNOT-phase regions is the part of each gap that the compiler state
"+ region resynthesis" recovers (capped at the gap). Result: 180 cases, 2000 gates, of which 1302 gates in
142 cases are recovered (65%).

**BQSKit repeatability.** Runs of BQSKit O2 with the same version, adapter, circuit, topology and seed that
exist both in two development-set jobs and in the earlier extended runs of Standard-42 and of the synthetic
suite are joined, and the pairs with different two-qubit counts are counted. The JSON file lists every
differing pair.

## Result directories used

Under `compilation/results/`:

| directory | used by | content |
|---|---|---|
| `20261107-155259_devset-previous` | stacked components, GUOQ's savings | previous version of quspect O3 and Qiskit O3 |
| `20261107-175444_devset-stacked-a` | stacked components, GUOQ's savings | + region resynthesis |
| `20261107-213348_devset-stacked-b` | stacked components | + larger regions with candidate ranking and second start |
| `20261108-002246_devset-stacked-c` | stacked components | + instantiation with the plain-SABRE family and recompilation |
| `20261107-155257_devset-guoq` | GUOQ's savings | GUOQ after Qiskit O3, circuits with 8-16 qubits |
| `20261107-160914_devset-guoq-small` | GUOQ's savings | GUOQ after Qiskit O3, circuits with 5-7 qubits |
| `20261107-180435_devset-guoq-tiny` | GUOQ's savings | GUOQ after Qiskit O3, circuits with 3-4 qubits |
| `20261108-075553_devset-bqskit` | BQSKit repeatability | BQSKit O2 on the development set (stopped early) |
| `20261108-091321_devset-bqskit-small` | BQSKit repeatability | BQSKit O2 on small development-set circuits (stopped early) |
| `20261030-031712_previous-qasm-cz-ext` | BQSKit repeatability | earlier BQSKit O2 runs on Standard-42 |
| `20261030-024700_previous-full-ext` | BQSKit repeatability | earlier BQSKit O2 runs on the synthetic suite |
