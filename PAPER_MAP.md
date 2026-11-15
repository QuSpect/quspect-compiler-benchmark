# Paper item -> data -> command

Repository: <https://github.com/QuSpect/quspect-compiler-benchmark>.

All commands run from the repository root. `R/` abbreviates `compilation/results/`. Commands A-F:

- **A** `python data_package/make_all.py --version final` (and `--version previous`)
- **B** `python paper/tables/make_tables.py --version final`
- **C** `python paper/figures/make_figures.py --version final`
- **D** `python -m analysis.competitors.analyze --version final` (and `--version previous`)
- **E** `python analysis/scale/analyze.py --version final` (and `--version previous`)
- **F** `python -m analysis.final_eval.summarize` (after A, D, E for both versions)

## Evaluation methodology

| Paper item | Data | Command |
|---|---|---|
| Development process: stacked ratios 0.783 -> 0.721 -> 0.666 -> 0.621 on the development set | `R/*_devset-previous` (quspect O3 and Qiskit O3), `R/*_devset-stacked-{a,b,c}` -> `analysis/devset/stacked_components.{json,md}` | `python -m analysis.devset.stacked_components` |
| Development set contains no arXiv circuit | `compilation/qasm_devset/manifest.json`, `check_arxiv_overlap.py` | `python -m compilation.qasm_devset.check_arxiv_overlap` |
| 65% of GUOQ's savings inside CNOT-phase regions (Introduction, post-routing resynthesis) | `R/*_devset-previous`, `*_devset-stacked-a`, `*_devset-guoq{,-small,-tiny}` -> `analysis/devset/classify_guoq_savings.json` | `python -m analysis.devset.classify_guoq_savings` |
| Level-2 changes between the two versions (at most 0.3% / 2.2%) | `data_package/data_{final,previous}/comparison.csv` (quspect_O1 rows), `analysis/final_eval/summary.json` | A, F |
| arXiv evaluation set: screening funnel, statistics, Fig. "arXiv evaluation set", appendix list of the 55 circuits | `data_package/data_final/arxiv_dataset_stats.json` (stored; rebuilt from the manifest and circuits after `python -m compilation.qasm_arxiv.fetch`) -> `paper/figures/final/arxiv_dataset.pdf`, `paper/tables/final/arxiv_list.tex` | A, B, C |
| Correctness: 420 outputs with numerical instantiation (QCEC 357 / 90 relaxed / 1 inconclusive / 62 dense; 417 state vectors; 324 full unitaries) | `analysis/verification/final/numeric/` | `python analysis/verification/paper_numbers.py`; `python analysis/verification/summarize.py final/numeric` |

## Results

| Paper item | Data | Command |
|---|---|---|
| Table "Final comparison" (main table) | `R/*_final-{arxiv-cz,std-cz,std-cx,std-ibm,full,large}`, `R/*_previous-*` -> `data_package/data_final/comparison.csv` -> `paper/tables/final/main_comparison.tex` | A, B |
| Fig. arXiv forest plot; 0.616 [0.555, 0.679] etc. | `data_final/per_case.csv` -> `paper/figures/final/arxiv_forest.pdf`, `derived.json` (`arxiv_bootstrap_ci`, `arxiv_bootstrap_ci_variants_quspect_O3_2q`) | A, C |
| Fig. heatmap | `data_final/comparison.csv` -> `heatmap.pdf` | A, C |
| Table win/tie/loss | `data_final/comparison.csv` -> `paper/tables/final/wtl.tex` | A, B |
| Fig. scatter against the best tested opponent | `data_final/per_case.csv` -> `scatter_best_opponent.pdf`, `derived.json` | A, C |
| Fig. per-case distribution on the arXiv set (83% / 0.4% ...) | `data_final/per_case.csv` -> `arxiv_distribution.pdf`, `derived.json` | A, C |
| Table of non-successful compilations | `data_final/comparison.csv` -> `paper/tables/final/failures.tex` | A, B |
| "Main results" / "Failure analysis" prose: previous-version ratios and records, per-topology ratios, losses to BQSKit, final against previous per case (187 of 275 ...) | `data_previous/comparison.csv`, `derived.json`, `analysis/final_eval/summary.json`, `data_final/per_case.csv` | A, C, F |
| Table "Further opponents" | `R/*_opponents-*`, main runs -> `analysis/competitors/summary_final.json`; "best tested" row: `analysis/final_eval/summary.json` (`further_opponents`) | D, F |
| Superoptimizer convergence at 60 s / 300 s | `analysis/competitors/traces/arxiv_cz/*.jsonl` | D |
| Benchpress paragraph | `R/*_opponents-benchpress-cz`, `R/*_final-benchpress-cz` -> `summary_{final,previous}.json` (`benchpress_cz`) | D |
| BQSKit not reproducible under a fixed seed | `R/*_devset-bqskit{,-small}`, `R/*_previous-{qasm-cz,full}-ext` -> `analysis/devset/bqskit_repeatability.json` | `python -m analysis.devset.bqskit_repeatability` |
| Table "Large devices" and its prose; Clifford verification | `R/*_previous-xl-*`, `R/*_final-xl-{cz,ibm}` (with `clifford_check_*.csv`), `R/*_final-large` -> `analysis/scale/summary_{final,previous}.{json,md}` | E; `python -m compilation.xl_clifford_check --help` |

## Where the advantage comes from (ablation)

| Paper item | Data | Command |
|---|---|---|
| Table leave-one-out ablation (previous version, CZ) | `R/*_previous-ablation-{qasm-cz,full,large,arxiv}/{results.csv,ablation_summary.json}` | `python -m analysis.ablation.summarize <dir> --qiskit <R/*_previous-... dir>` |
| Table single-qubit components (IBM / CX) | `R/*_previous-ablation-{qasm-ibm,arxiv-ibm,qasm-cx}` | same |
| Grouped ablation and Fig. contribution ladder (previous version) | `R/*_previous-ablation-grp-{qasm-cz,full,large,arxiv}/{results.csv,ladder_summary.json}` -> `paper/figures/previous/ablation_ladder.pdf` | `python -m analysis.ablation.ladder <dir> --qiskit <dir>`; `python -m analysis.ablation.ladder_figure` |
| Table "Ablation of the final compiler" and prose | `R/*_final-ablation-{qasm-cz,full,large,arxiv,devset}`, `R/*_final-ablation-old-*` -> `analysis/ablation/final_summary.{json,md}`, `final_tables.md` | `python -m analysis.ablation.final_summary [--tables]` |
| Fig. contribution ladder of the final compiler | `analysis/ablation/final_summary.json` -> `paper/figures/final/ablation_ladder.pdf` | `python -m analysis.ablation.ladder_figure --final analysis/ablation/final_summary.json` |
| "With all switches off the output is bit-identical" | `R/*_previous-ablation-bitident`, `*_previous-ablation-grp-bitident`, `*_final-ablation-bitident` | `python -m analysis.ablation.digest --compare <ref.json> <abl.json>` |

## Stage-level gaps and routing-cost diagnostic

| Paper item | Data (under `analysis/optimality/`) | Command |
|---|---|---|
| Table rows "Routing" (same-layout A*), QUEKO, QUBIKOS; routing prose | `routing/results/{small_exact,known_optimal*,olsq}.jsonl` -> `routing/summary_tables.md` | `python analysis/optimality/routing/summarize.py` |
| Routing-cost diagnostic for the final compiler | `routing/results/small_exact_final.jsonl` -> `routing/summary_tables_final.md` | `python analysis/optimality/routing/summarize.py --version final` |
| Layered routing (Kendall-tau) | `kendall/results/*.jsonl` -> `kendall/results/summary_tables.txt` | `python analysis/optimality/kendall/summarize.py` |
| CX orientation | `orientation/{results,variants}.jsonl` -> `orientation/summary_tables.md` | `python analysis/optimality/orientation/summarize.py` |
| Depth scheduling (bound and MILP) | `schedule/{rows.jsonl,qasm/,bounds.csv,exact_opt.csv}` -> `schedule/summary_tables.md` | `python analysis/optimality/schedule/analyze.py`; `.../schedule/summarize.py` |

## Global beam-search routing

| Paper item | Data (under `routing/`) | Command (from `routing/`) |
|---|---|---|
| Table routing-only comparison | `results/20261105_beam-vs-simpletes/{quspect_native,simpletes}_{72,117}.json` | `python summarize.py --beam <quspect_native_N.json> --stes <simpletes_N.json>` (LightSABRE column of the 72 instances: add `--light 72` with `SIMPLETES_ROOT` set) |
| Tables ablation and stress set; comparison with the scheme of Qiu et al. | `results/20261106_beam-ablation/` | `python ablation/summarize_ablation.py results/20261106_beam-ablation {72,117,line,stress}` |
| Table end-to-end effect | `R/*_beam-{qasm,full,large_std}-{on,off}` | `python routing/e2e_compare.py <on dir> <off dir>` (from the root) |

## Hardware experiments

| Paper item | Data (under `hardware/results/`) | Command |
|---|---|---|
| Table main run, Figs. success probability and depth | `20261108_final-main/` -> `data_package/data_final/hardware.json` -> `paper/tables/final/hw_cells.tex`, `paper/figures/final/hw_{success,depth}.pdf` | `python -m hardware.analyze hardware/results/20261108_final-main`; A, B, C |
| Table pairwise comparisons | same -> `paper/tables/final/hw_pairs.tex` | same |
| Main-run prose (CZ reductions, Spearman, p / ESP) | `20261108_final-main/compare.json` | `python hardware/results/20261108_final-main/compare_main.py` |
| Control run | `20261108_final-main-control/` | `python hardware/results/20261108_final-main-control/analyze_control.py` |
| Earlier runs (2026-11-02 with v0.6.0; 2026-10-30 with the previous version; candidate scan) | `v0.6.0/`, `20261030_previous-main/` | `python -m hardware.analyze <dir>`; `python -m hardware.compare_runs hardware/results/20261030_previous-main hardware/results/v0.6.0` |
| Extended study: summary table, prose, appendix table | `20261107_extended-qz01/` -> `summary_{A,B,all}.json`, `paper/tables/final/hw_extended.tex` | `python hardware/results/20261107_extended-qz01/analyze_ext.py hardware/results/20261107_extended-qz01 [--rounds 1,2,3 --suffix _A]`; B |
| Re-run with the final circuits: summary table, appendix table | `20261108_final-extended-subset/` -> `compare_{A,B,all}.json`, `paper/tables/final/hw_extended_final.tex` | `analyze_ext.py hardware/results/20261108_final-extended-subset ...`; `python hardware/results/20261108_final-extended-subset/compare_ext.py _all`; B |
| Recompilation of the hardware circuits with the final compiler (5 of 6, 73 of 108, 16 scenarios) | `R/20261108-010221_final-hw-recompile/hw_recompile.json` | `python analysis/final_eval/hw_recompile.py <out>` (needs quspect `be4ecda`) |

## Limitations: outputs with more than 20 qubits

| Paper item | Data | Command |
|---|---|---|
| QCEC / dense / stabilizer checks of both versions, fault injection | `analysis/verification/{previous,final}/` | `python analysis/verification/paper_numbers.py`; `python analysis/verification/summarize.py {previous,final}` |

## Differences between the paper text and the regenerated numbers

These were found while checking the package against the paper; the data are unchanged.

| Paper | Data in this package |
|---|---|
| first stacked ratio on the development set 0.783 | 0.7825 (prints as 0.782) |
| BQSKit: 43 of 216 repeated runs differ | 44 of 217 |
| caption of the IBM / CX ablation table: two-qubit ratios 1.000-1.014 | 1.000-1.010 |
| final ladder, Large-20 "0.954 after selection" | 0.953 |
| Benchpress, previous version "0.821 and 0.678 with 188/139/1" | pairwise 328-case values; on the 327 common cases 0.821 / 0.679 and 187/139/1 |
| routing gap: second exception "reciprocal circuit on heavy-hex (37 against 32)" | that gap is 5 CZ (within 6); the second instance above 6 CZ is the Givens transform on a 6-qubit ring (50 against 37) |
| layered routing: per-layer exact needs "29-37% more" paid SWAPs | the aligned optimum needs 29-37% fewer (per-layer exact: +40 / +43 / +58%) |
| QCEC "30 of these 62 non-equivalent even at 1e-10 (26 by its simulation checker)" | 30 (26) at the strict thresholds; at 1e-10: 13 non-equivalent (6), 11 timeouts, 5 errors, 1 probably equivalent |
| v0.6.0 "produces the same CZ gates" as the previous version on the six main-run scenarios | same multiset of CZ gates and same layouts in 6 of 6; gate order differs in 3 |
| main hardware tables | 5 entries differ by 1 in the third decimal when computed directly from the raw summary instead of the 4-decimal data package (the generated tables are byte-identical to the paper's) |
| LightSABRE totals of the 72 routing instances | per-instance data are in the SimpleTES repository, not in this package |
