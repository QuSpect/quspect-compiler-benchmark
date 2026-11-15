# Benchmark data and code for the quspect circuit compiler

Repository: <https://github.com/QuSpect/quspect-compiler-benchmark>

This repository accompanies the paper

> *Circuit compilation in the quspect quantum SDK: selecting routings after coupling-constrained resynthesis*
> (X. Xu, R. Zhang, H. Xue, J. Han, J. Wen, R. Zhou, X. Hu, G. Long).

It contains the input circuits, the benchmark runner and compiler adapters, the raw results of every run that
the paper reports, the analysis scripts, the scripts that generate the paper's data tables and figures, and the
raw data of the hardware experiments. [`PAPER_MAP.md`](PAPER_MAP.md) maps every table, figure and group of
numbers of the paper to the data files and the command that regenerates it.
[`THIRD_PARTY.md`](THIRD_PARTY.md) lists third-party material and licences.

The compiler itself is the `quspect.transpiler` package of the quspect SDK,
<https://github.com/QuSpect/quspect> (Apache-2.0); it is not part of this repository.

## Compiler versions

The paper distinguishes two versions of the compiler, and so does this repository (`final` / `previous` in
directory names, file names, `--version` options and metadata).

| Name here | quspect commit | Public reference |
|---|---|---|
| **final** (the evaluated version) | `be4ecda` (2026-11-08) | in the history of the main branch; first released in quspect **v0.6.3** (2026-11-12, Zenodo DOI [10.5281/zenodo.24157320](https://doi.org/10.5281/zenodo.24157320)) |
| **previous** | `8ec73d8` | tag `paper-r20`, whose `quspect/`, `cpp/` and `tests/` directories are identical to those of `8ec73d8` |
| final + ablation switches | `c82472d`, `f2c5dca` | tag `paper-r21-ablation` |
| previous + ablation switches | `46b640a`, `16fbb94` | tag `paper-r20-ablation` |

All numbers for the final version were produced by commit `be4ecda`. **To reproduce them exactly, check out
`be4ecda`**: the releases contain later changes to the compiler, and the benchmark was not re-run with them. Of
the changes merged after `be4ecda` and before v0.6.3, one alters outputs on circuits such as ours: since pull
request #49, levels 2 and 3 also compile at level 1 and return that result when it has strictly fewer two-qubit
gates, which changes the output of level 2 ("quspect O1" in the tables) on some circuits (18 of the 360 records
of the compiler's golden test, all adders at level 2, according to its commit message). The other changes fix
inputs that the benchmark does not contain or are reported by their commit messages to leave the golden outputs
unchanged. v0.6.4 changes no compiler source relative to v0.6.3. The hardware experiments also used the earlier
release v0.6.0 (commit `3b849e1`), and the beam-router experiments commit `a7ba770` (contained in v0.6.2; the
router code is unchanged in `be4ecda`).

In tables, figures and result files "quspect O0", "quspect O1" and "quspect O3" denote `transpile` levels 0, 2
(the default pipeline) and 3, as in the paper.

## Layout

| Path | Content |
|---|---|
| `compilation/` | benchmark runner, compiler adapters (`compilers/`), input circuits (`qasm*/`), raw results (`results/<timestamp>_<tag>/`); see [`compilation/README.md`](compilation/README.md) |
| `data_package/` | `make_all.py` builds the per-suite and per-case tables (`data_final/`, `data_previous/`) from the raw results |
| `paper/tables/`, `paper/figures/` | generators of the paper's data tables and figures, with their outputs (`final/`) |
| `analysis/final_eval/` | final against previous version on all suites |
| `analysis/competitors/` | further opponents (BQSKit under CX / IBM, GUOQ, QUESO, Quartz, Qiskit AI passes, Benchpress); build notes and patches in `build/` |
| `analysis/scale/` | 127- / 156-qubit devices and the 12x12 grid |
| `analysis/ablation/` | leave-one-out and grouped ablations of both versions, contribution-ladder figures |
| `analysis/devset/` | development set: stacked components, classification of GUOQ's savings, BQSKit repeatability |
| `analysis/optimality/` | stage-level gaps: exact A* routing, QUEKO / QUBIKOS, layered routing, CX orientation, scheduling |
| `analysis/verification/` | equivalence checks of outputs with more than 20 qubits and of numerically instantiated outputs |
| `routing/` | routing-only comparison of the beam router with SimpleTES and LightSABRE, and its ablation |
| `hardware/` | hardware experiments on the 17-qubit chip QZ01: circuits, coupling graphs, raw counts, job identifiers, analysis (calibration snapshots are not published; values derived from them, such as ESP, are provided as results) |
| `common/` | run metadata helpers |

Result-directory tags: `final-*` are runs of the final version (quspect only); `previous-*` are the runs made
for the evaluation of the previous version, which also hold the results of the other compilers that the paper
reuses per case; `opponents-*` are the further opponents; `*-xl-*` the large devices; `*-ablation-*` the
ablations; `beam-*` the end-to-end effect of the beam router; `devset-*` the development set; `devcheck-*`
independent repeat runs of the final version used for consistency checks.

Suite names: `qasm` = Standard-42, `full` = synthetic suite, `large_std` = Large-20, `arxiv` = arXiv evaluation
set (published at <https://github.com/QuSpect/arxiv-circuits>, CC BY 4.0, and fetched from there, see below), `devset` = development set of the
final development phase (157 circuits).

## Installation

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt            # analysis, Qiskit, tket
.venv/bin/pip install -r requirements-opponents.txt  # BQSKit, QMAP, Cirq (see the comments in the file)
.venv/bin/pip install --no-deps cirq-core==1.7.0
```

Regenerating tables and figures from the stored results needs only `pandas`, `numpy`, `matplotlib` (and
`qiskit` for the dataset statistics). To re-run compilations with the exact compiler, put a source checkout of
quspect first on `PYTHONPATH` (the native module has to be built, see the quspect repository):

```bash
git clone https://github.com/QuSpect/quspect && git -C quspect checkout be4ecda
export PYTHONPATH=$PWD/quspect:$PWD
```

The run records the quspect commit it loaded in `meta.json`. GUOQ, QUESO, Quartz and the Qiskit AI transpiler
passes need separate environments (`analysis/competitors/build/`).

Some inputs are not copied into this repository. The arXiv evaluation set is fetched from its own repository
at a pinned commit and verified by checksum:

```bash
python -m compilation.qasm_arxiv.fetch
```

42 circuits of the development set, the QUBIKOS instances and the SimpleTES routing benchmark are not
redistributed because their licences are unclear or incompatible; `THIRD_PARTY.md` says how to obtain them.
All stored results, tables and figures can be rebuilt without these inputs; they are needed only to re-run
the corresponding compilations or verifications.

## Regenerating the tables and figures from the stored results

Run from the repository root.

```bash
python data_package/make_all.py --version final       # data_package/data_final/
python data_package/make_all.py --version previous    # data_package/data_previous/
python paper/tables/make_tables.py --version final    # paper/tables/final/*.tex
python paper/figures/make_figures.py --version final  # paper/figures/final/*.pdf, derived.json
python -m analysis.competitors.analyze --version final
python analysis/scale/analyze.py --version final
python -m analysis.final_eval.summarize
python -m analysis.ablation.final_summary && python -m analysis.ablation.final_summary --tables
python -m analysis.ablation.ladder_figure
python -m analysis.ablation.ladder_figure --final analysis/ablation/final_summary.json
python -m analysis.devset.stacked_components
```

The remaining commands (optimality, verification, routing, hardware) are listed in `PAPER_MAP.md` and in the
README of each directory.

## Re-running the benchmark

```bash
python -m compilation.run --suite smoke                          # a few seconds
python -m compilation.run --suite arxiv --basis cz --compilers quspect_O1,quspect_O3 --jobs 24 --tag my-arxiv
python -m compilation.run --suite qasm  --basis cz --jobs 24 --tag my-std-cz
python -m compilation.run_xl --help                              # 127 / 156-qubit devices
```

Each run writes `compilation/results/<timestamp>_<tag>/{meta.json,results.csv}`. The exact command line of
every stored run is in its `meta.json` (`argv`). Most stored runs were executed on one Apple M3 Ultra
workstation with 24 parallel jobs; some opponents ran on Linux nodes (see the `meta.json` files). BQSKit 1.2.1
and the Qiskit AI routing are not reproducible under a fixed seed, so their numbers reproduce only statistically.
The hardware experiments can be re-analysed offline; re-submitting them needs the user's own access to the
provider's cloud service (`hardware/README.md`).

## Notes on the data

- A *case* is a (circuit, topology instance) pair; per case and compiler the median over seeds of the successful
  runs is taken; suite numbers are geometric means of the ratio to Qiskit O3 (lower is better).
- Metadata were sanitized for publication (local paths, host names, service URLs and billing fields removed,
  labels translated); no measured value was changed. The provider's calibration snapshots of the hardware runs
  are not published: `hardware/` ships only the values derived from them that the paper reports (ESP,
  readout-corrected success probability, device averages), and everything else re-runs from the raw counts. Result-directory names and compiler labels were made
  uniform (`previous` / `final`).
- A few numbers quoted in the paper differ in the last digit from what the scripts print, or are worded
  differently from the data; they are listed at the end of `PAPER_MAP.md`.

## Licence and citation

- **Code** - every script and source file (`*.py`, `*.cpp`, `*.sh`, `*.patch`, the generators, `requirements*.txt`)
  in `common/`, `compilation/`, `data_package/`, `paper/`, `analysis/`, `routing/` and `hardware/`: Apache License 2.0,
  see [`LICENSE`](LICENSE).
- **Data and results** - `compilation/results/`, `data_package/data_*/`, `paper/tables/`, `paper/figures/`, the
  result, summary and output files under `analysis/`, `routing/results/`, `hardware/results/`, the circuits written
  by us (`compilation/qasm/custom_*`, generated instances) and the documentation: Creative Commons Attribution 4.0
  International, see [`LICENSE-DATA`](LICENSE-DATA).
- **Third-party material** - input circuits derived from other collections and files derived from third-party
  code keep their own licences; [`THIRD_PARTY.md`](THIRD_PARTY.md) and the `SOURCES.md` files take precedence over
  the two licences above.

Please cite the paper (`CITATION.cff`).

Contact: huxiaoxiao@quspect.com, gllong@tsinghua.edu.cn (corresponding authors of the paper).
