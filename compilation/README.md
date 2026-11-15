# Compilation benchmark

Runner, compiler adapters, input circuits and raw results of the compilation-quality comparison in the
paper. Every compiler reads the same OpenQASM 2.0 text, compiles it to the same gate set and coupling
graph, and its output is measured by the same code.

## Layout

| path | content |
|---|---|
| `run.py` | entry point (`python -m compilation.run`); suites, parallel execution, hard timeout |
| `run_xl.py` | the same runner on fixed 127 / 144 / 156-qubit devices (`python -m compilation.run_xl`) |
| `xl_clifford_check.py` | exact stabiliser-based equivalence check of compiled Clifford circuits on more than 20 qubits |
| `report.py` | Markdown report and plots for one result directory |
| `circuits.py`, `topologies.py`, `metrics.py`, `config.py` | circuit generators and loaders, coupling graphs, metrics and checks, gate sets |
| `compilers/` | adapters: quspect (`quspect_compiler.py`, ablation configurations in `quspect_ablation.py`), Qiskit, tket, BQSKit, Cirq, MQT QMAP, GUOQ / QUESO / Quartz (`superopt_compiler.py`), Qiskit AI transpiler passes (`aitp_compiler.py`) |
| `qasm*/` | input circuits, each with a `SOURCES.md` / `README.md` on provenance and licences |
| `results/` | raw results, one directory per run |

## Suites

| suite (`--suite`) | paper name | circuits | topologies | seeds | equivalence check |
|---|---|---|---|---|---|
| `qasm` | Standard-42 | 42 files in `qasm/` (5-25 qubits) | line, ring, grid, heavy-hex, full | 0-2 | physical qubits <= 20 |
| `full` | synthetic suite | 7 generated families (GHZ, BV, QFT, QAOA, Heisenberg, random, adder) at 6-50 qubits | five (four at 32 / 50 qubits) | 0-2 (0 at 32 / 50 qubits) | physical qubits <= 20 |
| `large_std` | Large-20 | 20 files in `qasm_large/` (40-100 qubits) | line, grid, heavy-hex, full | 0 | none (`ok_unverified`) |
| `arxiv` | arXiv evaluation set | 55 files fetched into `qasm_arxiv/` by `python -m compilation.qasm_arxiv.fetch` (3-16 qubits) | five | 0-2 | yes |
| `devset` | development set | 21 generated circuits + 136 files in `qasm_devset/` (3-16 qubits) | five | 0-2 | yes |
| `--qasm-dir compilation/qasm_benchpress` | Benchpress selection | 84 files (2-100 qubits) | line, grid, heavy-hex, full | 0 | physical qubits <= 20 |
| `xl`, `xl_wide`, `xl_large` (`run_xl`) | device scale | 28 files in `qasm_xl/` (120-156 qubits) and Large-20 | IBM Eagle 127, IBM Heron 156, 12x12 grid | 0 | Clifford circuits by `xl_clifford_check.py` |
| `smoke`, `small`, `medium`, `large` | - | subsets of the synthetic families for quick tests | | | |

42 files of the development set (`nam_*`, `revlib_*`) are not redistributed because their licence is not
stated upstream; `python -m compilation.qasm_devset.fetch_external <GUOQ checkout>` recreates them and checks
their SHA-256 (see `qasm_devset/SOURCES.md`). Without them `--suite devset` stops with an error message.

Topologies are the smallest instance of each family that holds the circuit (`topologies.py`), except in
`run_xl`, where the device is fixed.

## Target gate sets

Selected with `--basis` (or the environment variable `QBENCH_BASIS`; `run_xl` accepts only the variable):

| name | gates |
|---|---|
| `cz` (default) | `cz, h, rz, s, sdg, t, tdg, x, y, z` |
| `cx` | `cx, h, rz, s, sdg, t, tdg, x, y, z` |
| `ibm` | `cx, rz, sx, x` |

## Validity checks and metrics

Every output is converted to a qiskit circuit on physical qubits and checked (`metrics.py`):

1. all gates are in the target gate set (otherwise status `invalid_basis`);
2. every two-qubit gate lies on a coupling edge (`invalid_coupling`);
3. if the device has at most 20 qubits (`--equiv-max-qubits`): state-vector equivalence with the input for
   random product input states, taking the initial and final layouts into account; fidelity below
   1 - 1e-6 gives `wrong_result`. Larger outputs are recorded as `ok_unverified`.

Other statuses: `timeout` (soft limit `--timeout`, default 600 s, plus a hard limit enforced by the parent
process) and `error`.

Columns of `results.csv`: `circuit`, `family`, `n_logical`, `topology`, `topology_kind`, `n_physical`,
`compiler`, `seed`, `compile_seconds`, `n_2q` (two-qubit gates), `n_1q`, `n_1q_runs` (non-trivial
single-qubit runs, independent of the gate set), `n_total`, `depth`, `depth_2q`, `swaps`, `fidelity`,
`status`, `error`, and `input_*` (the input translated to the gate set by qiskit O0, without routing).
The paper's summaries take the median over seeds per (circuit, topology) and geometric means of ratios.

## Running

From the repository root, with the packages of `requirements.txt` (and `requirements-opponents.txt` for
BQSKit, QMAP and Cirq):

```bash
python -m compilation.run --suite smoke                      # a few seconds
python -m compilation.run --suite qasm --basis cz --jobs 8 --compilers quspect_O3,qiskit_O3,tket_O2 \
    --no-report --tag my-std-cz
QBENCH_BASIS=cz python -m compilation.run_xl --suite xl --compilers quspect_O3 --jobs 5 --tag my-xl-cz
python -m compilation.report compilation/results/<directory> --reference qiskit_O3
```

The quspect under test is the one that Python imports: the installed release, or a source checkout put
first on `PYTHONPATH` (commit `8ec73d8` for the previous version, `be4ecda` for the final version; the
`quspect_O3_no_*` / `quspect_O3_grp_*` labels need the ablation builds, see `analysis/ablation/README.md`).
GUOQ, QUESO and Quartz need the builds described in `analysis/competitors/build/` and the environment
variable `SUPEROPT_HOME`; the Qiskit AI transpiler passes need `AITP_PYTHON` or `SUPEROPT_HOME`.

## Result directories

`results/<timestamp>_<tag>/` contains

- `results.csv`: one row per (circuit, topology, compiler, seed), sorted;
- `results.partial.jsonl`: the same rows in completion order, written while the run progresses (a few
  directories of runs that were stopped or merged contain only one of the two, as noted in their `meta.json`);
- `meta.json`: time, Python and package versions, machine, command-line arguments (`argv`), gate set, and
  the quspect commit under test (`quspect_source`). Where a run used a subset directory outside the
  repository, the `argv` entry describes the subset; the circuits are those listed in `results.csv`;
- in some directories: `ablation_summary.json` / `ladder_summary.json` (output of `analysis.ablation`),
  `clifford_check_*.csv` (output of `xl_clifford_check.py`), digest files and a `README.md`.

Error texts in the `error` column were translated to English; no other cell differs from the original runs.
Runs are on an Apple M3 Ultra workstation (32 cores) unless `meta.json` says otherwise.

Previous version = quspect commit `8ec73d8`; final version = commit `be4ecda` (released in quspect v0.6.3).
The other compilers were run once, next to the previous version; the paper reuses these rows for the final
comparison, since they do not depend on the quspect version.

### Final version (`*_final-*`)

| directory | suite, gate set | compilers | paper |
|---|---|---|---|
| `20261108-010033_final-std-cz`, `20261108-010958_final-std-cx`, `20261108-011850_final-std-ibm` | Standard-42; CZ, CX, IBM | quspect O0 / O1 / O3 | main comparison table, win/tie/loss table and figures of "Main results"; failure analysis |
| `20261108-012755_final-full` | synthetic suite, CZ | quspect O0 / O1 / O3 | same |
| `20261108-013547_final-large` | Large-20, CZ | quspect O0 / O1 / O3 | same |
| `20261108-014003_final-arxiv-cz` | arXiv evaluation set, CZ | quspect O1 / O3 | same; comparison with superoptimizers |
| `20261108-014209_final-benchpress-cz` | Benchpress selection, CZ | quspect O3 | "Superoptimizers and further compilers" |
| `20261108-014553_final-xl-cz`, `20261108-014948_final-xl-ibm` | device scale; CZ, IBM | quspect O3 | "Scaling to 127- and 156-qubit devices" (with `clifford_check_*.csv`) |
| `20261108-010221_final-hw-recompile` | circuits of the hardware experiments, recompiled (`analysis/final_eval/hw_recompile.py`) | quspect O3 | "Hardware experiments": circuits of the runs with the final version |

### Previous version and the other compilers (`*_previous-*`)

| directory | suite, gate set | compilers | paper |
|---|---|---|---|
| `20261029-231157_previous-std-cz`, `20261029-224823_previous-std-cx`, `20261029-230009_previous-std-ibm` | Standard-42; CZ, CX, IBM | quspect O0 / O1 / O3 (previous), Qiskit O1 / O3, tket O2 | Qiskit / tket rows of the main comparison; previous-version numbers |
| `20261029-232736_previous-full` | synthetic suite, CZ | same | same |
| `20261029-234009_previous-large` | Large-20, CZ | same | same |
| `20261030-013909_previous-arxiv-cz` | arXiv evaluation set, CZ | same + BQSKit O2, Cirq, QMAP | same |
| `20261030-015147_previous-arxiv-qmapexact` | arXiv evaluation set, CZ, seed 0 | QMAP exact mapper (120 s limit) | further compilers |
| `20261030-031712_previous-qasm-cz-ext`, `20261030-024700_previous-full-ext`, `20261030-015806_previous-large-ext` | Standard-42, synthetic suite, Large-20; CZ | BQSKit O2, Cirq, QMAP | further compilers; failure analysis |
| `20261030-174739_previous-qasm-ibm-ext` | Standard-42, IBM | Cirq, QMAP | further compilers |
| `20261107-005209_previous-xl-cz-quspect`, `20261107-010416_previous-xl-ibm-quspect` | device scale; CZ, IBM | quspect O3 (previous) | "Scaling to 127- and 156-qubit devices" |
| `20261107-012945_previous-xl-cz-ext`, `20261107-012017_previous-xl-ibm-ext` | device scale; CZ, IBM | Qiskit O3, tket O2 | same |
| `20261107-165420_previous-xl-cz-bqskit` | device scale, 11 selected circuits, CZ | BQSKit O2 | same ("Other compilers and verification") |

### Further opponents (`*_opponents-*`)

| directory | suite, gate set | compilers | paper |
|---|---|---|---|
| `20261107-001642_opponents-guoq-arxiv-cz`, `20261107-203747_opponents-queso-arxiv-cz`, `20261107-001655_opponents-quartz-arxiv-cz` | arXiv evaluation set, CZ, seed 0 | GUOQ, QUESO, Quartz after Qiskit O3 | "Superoptimizers and further compilers" |
| `20261107-055354_opponents-aitp-arxiv-cz`, `20261107-060915_opponents-aitp-qasm-cz`, `20261107-064110_opponents-aitp-qasm-ibm` | arXiv evaluation set and Standard-42; CZ, IBM | Qiskit O3 with AI transpiler passes | same |
| `20261106-235117_opponents-bqskit-qasm-cx` | Standard-42, CX | BQSKit O2 | same |
| `20261107-155231_opponents-bqskit-qasm-ibm` (`results.partial.jsonl` only, no `meta.json`), `20261107-071546_opponents-bqskit-qasm-ibm-le12`, `20261107-082308_opponents-bqskit-qasm-ibm-le12s12`, `20261107-103922_opponents-bqskit-qasm-ibm-local3` | Standard-42, IBM, in shards | BQSKit O2 | same |
| `20261107-165740_opponents-benchpress-cz` | Benchpress selection, CZ | quspect O3 (an installed release; version not recorded), Qiskit O3, tket O2 | same (Qiskit / tket rows) |

### Ablations (`*-ablation-*`)

| directory | content | quspect build | paper |
|---|---|---|---|
| `20261106-222254_previous-ablation-qasm-cz`, `20261106-233910_previous-ablation-full`, `20261106-222300_previous-ablation-large`, `20261106-233829_previous-ablation-arxiv` | leave-one-out, CZ, four suites | ablation build of the previous version (`46b640a`) | leave-one-out table of "Where the advantage comes from" |
| `20261106-234548_previous-ablation-qasm-ibm`, `20261107-001128_previous-ablation-arxiv-ibm`, `20261107-001405_previous-ablation-qasm-cx` | orientation / stabiliser selection under the IBM and CX gate sets | same | table of single-qubit components under the IBM and CX bases |
| `20261107-030642_previous-ablation-grp-qasm-cz`, `20261107-035944_previous-ablation-grp-full` (merged with `20261107-053130_*-part2`, `20261107-054411_*-part3`), `20261107-024431_previous-ablation-grp-large`, `20261107-035944_previous-ablation-grp-arxiv` | component groups and contribution ladders | ablation build of the previous version (`16fbb94`) | contribution-ladder figure of the previous version |
| `20261108-021228_final-ablation-qasm-cz`, `20261108-030100_final-ablation-arxiv`, `20261108-031915_final-ablation-full`, `20261108-040547_final-ablation-large`, `20261108-054846_final-ablation-devset` | leave-one-out, groups and ladders of the final version | ablation build of the final version (`c82472d`) | table "Ablation of the final compiler" and its ladder figure |
| `20261108-043625_final-ablation-old-qasm-cz`, `20261108-050724_final-ablation-old-arxiv`, `20261108-051958_final-ablation-old-full` | leave-one-out of the components that already existed in the previous version, in the final version | same | same table |
| `20261106-212259_previous-ablation-bitident`, `20261107-024000_previous-ablation-grp-bitident`, `20261108-010401_final-ablation-bitident` | SHA-256 digests showing that the ablation builds with all switches off are bit-identical to the unmodified compiler; the last one also holds the numerically resynthesised cases used by `analysis/verification` | - | ablation methodology; verification of numeric blocks |

### Beam routing end to end (`*_beam-*`)

| directory | suite | compilers | paper |
|---|---|---|---|
| `20261105-072947_beam-qasm-off`, `20261105-082507_beam-qasm-on` | Standard-42, CZ | quspect O3 without / with the beam candidate (commit `24d7d37` with uncommitted changes, `dirty` in `meta.json`) | "End-to-end effect in the quspect compiler" (`routing/README.md`) |
| `20261105-074734_beam-full-off`, `20261105-082720_beam-full-on` | synthetic suite | same | same |
| `20261105-080718_beam-large_std-off`, `20261105-082924_beam-large_std-on` | Large-20 | same | same |

### Development set (`*_devset-*`, `*_devcheck-*`)

| directory | content | quspect commit | paper |
|---|---|---|---|
| `20261107-155259_devset-previous` | development set: quspect O3 before the final development (the "previous version" entry of the stacked components; run with release v0.6.2) and Qiskit O3 | `9d58984` (v0.6.2) | stacked components 0.783 -> 0.721 -> 0.666 -> 0.621 in "Development process" (`analysis/devset`) |
| `20261107-175444_devset-stacked-a` | + region resynthesis | `7b3224c` | same |
| `20261107-213348_devset-stacked-b` | + larger regions with candidate ranking and second start | `5dde602` | same |
| `20261108-002246_devset-stacked-c` | + instantiation with the plain-SABRE family and recompilation (= final version) | `be4ecda` | same |
| `20261107-155257_devset-guoq`, `20261107-160914_devset-guoq-small`, `20261107-180435_devset-guoq-tiny` | GUOQ after Qiskit O3, seed 0, in three shards by circuit size | - | classification of GUOQ's savings (65 % inside CNOT-phase regions) |
| `20261108-075553_devset-bqskit`, `20261108-091321_devset-bqskit-small` | BQSKit O2, two runs stopped early (Linux node) | - | BQSKit repeatability check |
| `20261108-002244_devcheck-std-cz`, `20261108-003536_devcheck-full`, `20261108-004755_devcheck-large` | the final version on Standard-42, synthetic suite and Large-20 during development; independent runs that the `final-*` runs and ablation baselines are checked against row by row | `be4ecda` | consistency checks in `analysis/final_eval` and `analysis/ablation` |

Compiler labels in the result files: `quspect_O0/O1/O3`, `qiskit_O1/O3`, `tket_O2`, `bqskit_O2`, `cirq`,
`qmap`, `qmap_exact`, `qiskit_O3_guoq` / `_queso` / `_quartz` (superoptimizer applied to the Qiskit O3
output), `qiskit_ai_O3`, `quspect_O3_no_<component>` (one component removed), `quspect_O3_grp_<group>`
(a group of components removed, previous version) and `quspect_O3_grp_final_<group>` (final version; the
group of all components added in the final version is itself called `final`, hence
`quspect_O3_grp_final_final`).
