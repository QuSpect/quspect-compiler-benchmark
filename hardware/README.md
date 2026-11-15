# Hardware experiments

Data and scripts of the section "Hardware experiments" of the paper: compiled circuits, raw
counts, job identifiers, payload checks and the analysis that produces the hardware tables and
numbers.

Calibration data of the device are **not published**. The few quantities of the paper that depend
on them (ESP, readout-corrected success probability, device averages, whether the calibration
changed during a run) are shipped as results only, in `derived_calibration.json` files; see
"Calibration-derived values". Everything else is recomputed from the raw counts.

All analysis scripts run offline on the archived data. Submitting new jobs needs your own
account and API key for the provider's cloud service (see "Re-submission").

## Device and access

- 17-qubit superconducting processor, designated QZ01 by its cloud provider. The service exposes
  two coupling subgraphs of the same chip as two backends: `QZ01-repetition_code` (the *chain*:
  16 couplers forming a Hamiltonian path) and `QZ01-surface_code` (the *grid*: 24 couplers,
  degree at most 4). The chain's edges are a subset of the grid's.
- Native gates: CZ, arbitrary single-qubit SU(2) pulses (`su2`) and virtual `rz`.
- Circuits were submitted with the provider's compiler disabled (`transpile=False`): circuit
  qubits are physical qubits, no layout, routing or optimisation happens after our compilation.
  Readout correction and dynamical decoupling were off; all counts are raw.
- Before submission the serialized payload was decoded, simulated and compared with the logical
  circuit (`wire_gate_counts[].wire_ideal_tvd` in the run files of the main-type runs,
  `wire_check.json` in the extended runs, `wire_check_dryrun.log`).
- The scripts reach the service through the public quspect backend module
  `quspect.backends.logicalqubit` (`hardware/lqenv.py`).
- Dates are UTC dates of the provider's job records.

## Runs

| Date (UTC) | quspect circuits | Directory | Jobs |
|---|---|---|---|
| 2026-10-30 | previous version (`8ec73d8`) | `results/20261030_previous-main/` | 55 |
| 2026-11-02 | v0.6.0 (`3b849e1`), main run | `results/v0.6.0/` | 55 |
| 2026-11-07 | v0.6.0, extended study (9 families, 36 scenarios, seeds 0-2, 6 rounds) | `results/20261107_extended-qz01/` | 1225 analysed |
| 2026-11-08 | final version (`be4ecda`), main run | `results/20261108_final-main/` | 55 |
| 2026-11-08 | final and v0.6.0 circuits back to back, Qiskit O3 as anchor (control run) | `results/20261108_final-main-control/` | 55 |
| 2026-11-08 | final version, re-run of 16 scenarios of the extended study | `results/20261108_final-extended-subset/` | 535 |

The job counts of the main-type runs include one bit-order probe (54 circuit jobs + 1 probe).
The Qiskit O3 (2.6.1) and tket O2 (pytket 2.18.5) circuits are byte-identical in all runs that
share a scenario. `results/20261030_previous-main/candidate_scan.json` is the scan of 18
candidate circuits on both graphs from which the three main-run circuits were chosen.

In the extended study the results of the first two planned rounds (405 executed jobs,
`lost_r1_http404.json`, `lost_r2_http404.json`: job identifiers and the error returned, no
counts) could no longer be retrieved from the service and the rounds were run again
(`run_r1.json`, `run_r2.json`); 8 jobs of round 3 were lost in the same way and their scenarios
were retaken with all versions (`run_r3_retake.json`, used instead of the corresponding jobs of
`run_r3.json`).

## Files

Top level:

| File | Purpose |
|---|---|
| `lqenv.py` | paths, device data, provider access (API key from `HW_API_KEY`) |
| `devices.json` | the two QZ01 backends: number of qubits, coupling graph, native gates (no calibration data) |
| `derived_calibration.json` | device averages derived from unpublished calibration data (results only) |
| `derive_calibration.py` | how the `derived_calibration.json` files were computed; usable for your own runs only |
| `list_devices.py` | queries the backends and writes `devices.json` (needs credentials) |
| `workloads.py` | logical circuits of the main run and of the candidate scan |
| `compile_lib.py` | compiles with quspect O3, Qiskit O3 and tket O2 through `compilation/` |
| `lq_convert.py` | fuses single-qubit gates into `u3`, adds measurements, native gate counts, ideal distribution |
| `scan_candidates.py` | candidate scan (`candidate_scan.json`) |
| `prepare.py` | compiles and checks the main-run circuits, writes `compiled.json` |
| `verify_compiled.py` | independent check of `compiled.json` with Qiskit only |
| `run_hw.py` | submission and collection of one round of a main-type run |
| `analyze.py` | analysis of a main-type run (`summary.json`) |
| `compare_runs.py` | compares two main-type runs (`compare_vs_prev.json`) |

In the run directories:

| File | Content |
|---|---|
| `compiled.json` | submitted circuits: OpenQASM 2.0 text on 17 physical qubits with measurements (`qasm_hw`), compile metrics, native gate counts (`native`), initial and final layout, equivalence fidelity, ideal distribution and target string; `versions` (quspect commit, Qiskit / pytket / SDK versions) |
| `run_*.json` | raw results of one round, see below |
| `devices*.json` | coupling graphs used for compiling / returned at the run (no calibration data) |
| `derived_calibration.json` | results derived from unpublished calibration data: ESP and readout-corrected p per job (main-type runs), ESP per circuit with a single ideal string (extended runs), and whether the calibration changed during the run |
| `summary*.json` | output of the analysis script (cells, pairwise comparisons, tallies, job log) |
| `tables_*.md`, `compare*.md`, `summary.md` | the same results as Markdown tables |
| `compare*.json` | comparison with the earlier run |
| `verify.json`, `verify.log` | offline equivalence check of every submitted circuit |
| `wire_check.json`, `wire_check_dryrun.log` | payload check before submission |
| `prepare_*.py`, `workloads_ext.py`, `submit_ext.py` | scripts that built and submitted the run |

### Run records

Main-type runs (`run_<backend>_rep<k>.json`, one file per backend and round):

- `device`, `rep`, `shots`, `labels` (submission order; `<circuit>|<compiler>`);
- `wire_gate_counts`: per job the gate counts of the payload actually sent and its total
  variation distance to the logical circuit's ideal distribution;
- `versions`: quspect commit and versions of Qiskit, pytket and the provider SDK;
- `jobs`: per job `label`, `job_id`, `submitted_at`, `completed_at`, `status`, `num_shots`,
  `counts` (bit string -> count, as returned by the service; the probe job `probe_bitorder`
  fixes the bit order), `reference` and `metadata` (job record of the service: time stamps,
  execution time, status).

Extended runs (`run_r<round>.json`, both backends interleaved): `round`, `shots`, `jobs` (as
above, with `circuit_id` instead of `label`).

The submission scripts also store calibration snapshots of the backends in the run files
(`calibration_at_submit`; `calibration_start`, `calibration_end_of_submission`,
`calibration_after_collect`). These blocks were removed from the archived run files.

Sanitisation of the archived records: the service URL and the worker identifier are replaced by
`"redacted"`, cost fields and local paths are removed, and the device files are restricted to
the two QZ01 backends and to their coupling graphs. Counts, time stamps and job identifiers are
unchanged.

## Re-running the analysis

Run from the package root with `PYTHONPATH=.` (Python with numpy, scipy and qiskit). The
bootstrap seeds are fixed in the scripts, so the outputs are reproduced exactly.

```
# main-type runs: summary.json (cells, pairwise comparisons, two-sided BH)
python -m hardware.analyze hardware/results/20261108_final-main
python -m hardware.analyze hardware/results/v0.6.0
python -m hardware.analyze hardware/results/20261030_previous-main

# 2026-10-30 against 2026-11-02 (compare_vs_prev.json), 2026-11-02 against 2026-11-08 (compare.json/.md)
python -m hardware.compare_runs hardware/results/20261030_previous-main hardware/results/v0.6.0
python hardware/results/20261108_final-main/compare_main.py

# control run (summary.json/.md)
python hardware/results/20261108_final-main-control/analyze_control.py

# extended study and its re-run: rounds 1-3 (A), 4-6 (B), all six
for d in 20261107_extended-qz01 20261108_final-extended-subset; do
  python hardware/results/20261107_extended-qz01/analyze_ext.py hardware/results/$d --rounds 1,2,3 --suffix _A
  python hardware/results/20261107_extended-qz01/analyze_ext.py hardware/results/$d --rounds 4,5,6 --suffix _B
  python hardware/results/20261107_extended-qz01/analyze_ext.py hardware/results/$d --suffix _all
done
for s in _A _B _all; do python hardware/results/20261108_final-extended-subset/compare_ext.py $s; done

# offline checks of the submitted circuits
python -m hardware.verify_compiled hardware/results/20261108_final-main/compiled.json
python hardware/results/20261107_extended-qz01/verify_ext.py hardware/results/20261107_extended-qz01
```

Each extended analysis takes about one to three minutes.

### Statistics

Success probability: frequency of the ideal string with a 95% Wilson interval (Hellinger
fidelity for QAOA). Significance: hierarchical bootstrap with 20,000 resamples (4000 for QAOA)
that resamples rounds first and shots second; a difference is significant if its two-sided 95%
interval excludes zero. Multiple comparisons: Benjamini-Hochberg at q = 0.05 on the two-sided
bootstrap tail probabilities `2 * min(p, 1 - p)` of all seed-averaged comparisons of a study as
one family (12 in a main run, 72 in the extended study, 32 in its re-run); fields
`p_two_sided`, `bh_two_sided`, `bh_two_sided_higher` / `bh_two_sided_lower` (in the comparison
files `bh`, `bh_plus`, `bh_minus`).

### Calibration-derived values

The following quantities were computed from calibration data of the device that are not
published. Only the results are provided; they are read by the analysis scripts, are marked as
such in their output, and cannot be recomputed from this package:

- `esp` (estimated success probability: product of the CZ fidelities of the couplers used, the
  single-qubit XEB fidelity to the power of the number of SU(2) pulses, and the readout
  fidelities of the measured qubits) and `p_rc` (success probability after tensor-product readout
  correction) per job of the main-type runs: `results/<run>/derived_calibration.json` -> `jobs`;
  the analysis averages them over the rounds (columns "readout-corrected" and "ESP", `p / ESP`);
- `esp` per circuit of the extended runs whose success set is a single bit string:
  `derived_calibration.json` -> `circuits`;
- `calibration_summary` per run: number of snapshots and the number of distinct calibration
  updates / distinct sets of calibration metrics among them (1 = unchanged during the run);
- device averages (CZ fidelity, T1, T2, T2*) and the fact that the three runs of 2026-11-08
  shared one calibration: `hardware/derived_calibration.json`.

`hardware/derive_calibration.py` is the code that produced these files from the snapshots; it
works on run files that still contain them, i.e. on your own runs.

### Paper items

| Paper item | File and fields |
|---|---|
| Table "Main hardware run" (CZ, depths, p with Wilson interval; readout-corrected p and ESP: derived, read from `derived_calibration.json`), Fig. success probability, Fig. success against depth / CZ count | `results/20261108_final-main/summary.json`: `cells` (the paper's table and figures are drawn from `data_package/data_final/hardware.json`, which is derived from this file and rounds to four decimals) |
| Table "Main run: pairwise comparisons"; 11 of 12 higher, one lower; all 12 significant under BH | same file: `comparisons`, `tally` |
| Device averages (CZ fidelity about 0.994, T1, T2, T2*) | `derived_calibration.json` (derived, not recomputable) |
| CZ reduction 29-47% / 13-54%; lowest CZ depth, SU(2) count and depth; baseline change at most 0.064; Spearman -0.80 / -0.64 (-0.81 / -0.72 with v0.6.0); p / ESP 0.06-0.82 (derived); 54 jobs within two minutes under one calibration (derived) | `results/20261108_final-main/compare.json`: `cz_reduction`, `quspect_lowest_everywhere`, `baseline_drift_abs_max`, `correlation`, `correlation_old`, `p_over_esp`, `time_window_utc`, `calibration` |
| Control run: -0.052, +0.015, +0.091, -0.060, +0.007 [-0.039, +0.046]; grid IQFT-6 0.382 against 0.265 | `results/20261108_final-main-control/summary.json`: `pairs`, `cells` |
| Earlier runs: v0.6.0 21-47% / 8-46% fewer CZ, 11 of 12 significant, grid Adder-8 tie; 2026-10-30: 11 of 12 higher, 10 significant | `results/v0.6.0/summary.json`, `results/20261030_previous-main/summary.json`: `comparisons`, `tally`; `results/20261108_final-main/compare.json`: `cz_reduction_old` |
| v0.6.0 and the previous version give the same CZ gates, initial layout and final mapping on the six main-run scenarios; Qiskit and tket circuits identical | `results/v0.6.0/compare_vs_prev.json`: `compile` (`same_cz_gates`, `same_initial_layout`, `same_final_layout`, `same_circuit`); the CZ gates agree as a multiset, their order in the circuit text differs in three scenarios |
| Final compiler changes five of the six main-run circuits; 73 of 108 extended circuits with fewer CZ, none with more; 26 of 36 scenarios change; 16 scenarios with at least 14% | `compilation/results/20261108-010221_final-hw-recompile/hw_recompile.json` |
| Table "Extended study" (59/51/7/14, 49/7; 60/43/2/27, 43/2; 60/49/6/17, 48/6; seed 0: 58/51/7/14, 47/7) | `results/20261107_extended-qz01/summary_{A,B,all}.json`: `tally` (`avg|all`, `seed0|all`) |
| Extended study, compilation: 202 distinct circuits; fewer CZ in 32 / 31 of 36 scenarios, 93 fewer and 15 equal of 108 per seed; 22% fewer; depth larger in 1 of 216 | `summary_all.json`: `compile_tally` |
| Extended study, success: 25/2/9 and 24/4/8; 182 and 166 of 216 pairs; per-seed 30, 30, 28 and 28, 27, 29; drift 0.125; Spearman -0.42 / -0.40 and -0.61 / -0.53 (175 points); 1225 jobs | `summary_all.json`: `tally`, `per_seed_wins`, `round_sd_mean`, `correlation`, `n_jobs` |
| Appendix table "Extended hardware study" (per scenario) | `summary_all.json`: `comparisons` (`avg`, `cz_q`, `cz_b`, `depth_q`, `depth_b`, `verdict_avg`); `tables_all.md` |
| Table "Re-run of the extended study" (9/2/5, 9/3/4, 21, 18/5; 12/3/1, 15/0/1, 29, 27/3; 13/3/0, 14/2/0, 27, 27/5); baseline change +0.102; drift 0.040; 535 jobs | `results/20261108_final-extended-subset/compare_all.json`: `tally_avg_old`, `tally_avg_new`, `tally_seed0_new`, `baseline_drift`, `round_sd_mean`, `n_jobs` |
| Appendix table "Re-run ... with the final circuits" (per scenario) | `results/20261108_final-extended-subset/summary_all.json`: `comparisons`; `compare_all.json`: `rows`; `compare_all.md` |
| Payload checks (total variation distance below 2e-15, at most 2.3e-13) | `wire_gate_counts` in the run files, `wire_check.json` (`max_tvd`), `verify.json` |

## Re-submission

Re-submission needs your own account and credentials for the provider's cloud service, the
provider SDK, and a quspect checkout of the version under test:

```
export HW_API_KEY=<your API key>
python -m hardware.list_devices                                   # current device data
HW_RESULTS_DIR=<new run dir> python -m hardware.prepare           # compile and check
HW_RESULTS_DIR=<new run dir> python -m hardware.run_hw --device QZ01-repetition_code --rep 1 --probe
python hardware/results/20261107_extended-qz01/submit_ext.py <run dir> --rounds 3   # extended design
```

The key is read from the environment only and is never written to a file. Protocol: all
versions of a scenario are submitted back to back, the order of the compilers is rotated between
rounds, the two coupling graphs are interleaved, every job has 4000 shots. Absolute success
probabilities depend on the state of the device on the day and will differ from the archived
ones.
