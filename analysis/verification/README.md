# Independent verification of compiled outputs

The benchmark's own state-vector check stops at 20 physical qubits. This directory holds the separate checks quoted
in the paper:

* limitation (ii) and the "Validity" paragraph: all 220 quspect O3 outputs with more than 20 physical qubits
  (Large-20, the wide synthetic cases, and the Standard-42 cases on heavy-hex and 25-qubit topologies in the CZ, CX
  and IBM gate sets), for the **previous version** (quspect `8ec73d8`, public tag `paper-r20`) and the **final
  version** (quspect `be4ecda`, released in v0.6.3);
* Sec. "Correctness and complexity": all 420 outputs of the final version that use numerical instantiation in the
  arXiv, synthetic and `devset` runs.

(The exact stabilizer check of the Clifford outputs on the 127- and 156-qubit devices belongs to the scaling
experiment: `compilation/xl_clifford_check.py`.)

## Layout

    compile_dump.py          re-compile the cases with more than 20 physical qubits and save circuits + layouts
    numeric_cases.py         convert the saved outputs with numerical instantiation into the same case format
    qcec_verify.py           equivalence check of saved cases: stim (Clifford), MQT QCEC (DD + ZX), dense state vectors
    unitary_check.py         full-unitary comparison (at most 12 qubits after compaction)
    dense_random_check.py    dense state vectors with random entangled inputs, for single cases
    mutation_test.py         fault injection: mutate verified outputs and re-run qcec_verify.py
    summarize.py             merge the stages into verification.csv / summary.json / summary.md
    paper_numbers.py         print every number quoted in the paper from the stored results

    previous/outputs/<basis>-<suite>/    cases of the previous version (220)
    previous/results/                    stage results, fault-injection results, summary
    final/outputs/<basis>-<suite>/       cases of the final version (220)
    final/results/                       stage results, summary
    final/numeric/outputs/numeric-<suite>/   the 420 outputs with numerical instantiation (arxiv 168, full 85, devset 167)
    final/numeric/results/               stage results, full-unitary results, summary

`<basis>-<suite>`: `cz-large_std` (Large-20, 80 cases), `cz-full` (synthetic suite, 77), `cz-qasm`, `cx-qasm`,
`ibm-qasm` (Standard-42, 21 each).

### File formats

* `outputs/*/<circuit>__<topology>__s<seed>.json.gz`: one case: `logical_qasm` (input), `compiled_qasm` (output on
  physical qubits), `initial_layout`, `final_layout`, `edges`, `global_phase`, `metrics`
  (`selected`, the label of the selected candidate, in the `numeric-*` sets).
  For inputs that are not copied into this package, `logical_qasm` is empty and `logical_qasm_note` says where
  the text comes from: the arXiv evaluation set (168 cases; `python -m compilation.qasm_arxiv.fetch`) and the
  `nam_*` / `revlib_*` circuits of the development set (57 cases;
  `python -m compilation.qasm_devset.fetch_external <GUOQ checkout>`). `qcec_verify.load_case` reads the fetched
  file, which is identical to the text that was stored. The compiled outputs and all results are unchanged.
* `outputs/*/manifest.csv`: one row per case; `reference_n_2q`, `reference_status` and `match_reference` compare the
  re-compiled output with the benchmark run it reproduces (`match_reference = yes`: two-qubit count, single-qubit
  count, depth and two-qubit depth are all equal). `outputs/*/meta.json`: compiler commit and reference run.
* `results/full-*.jsonl`: main stage (strict thresholds: trace 1e-13, fidelity 1e-12); `relaxed.jsonl`: re-check at
  1e-10 of the non-Clifford cases reported as not equivalent; `zx.jsonl`: ZX-only pass for inconclusive cases;
  `sv*.jsonl`: dense state vectors with three random product inputs; `unitary.jsonl`: full unitaries
  (`max_abs` = largest elementwise deviation after phase alignment, `one_minus_trace` = 1 - |tr|/d);
  `mutation.jsonl`: fault injection. The field `host` only says where a row was computed (`local` workstation or
  `node`, a Linux node with 2.7 GB per process).
* `results/verification.csv`: one row per case with the final verdict (`status`), the deciding method, the tolerance
  and a note; `results/summary.json`, `results/summary.md`: counts per suite and per method.

Verdicts: `equivalent` / `equivalent_up_to_global_phase` (proven by QCEC or stim), `probably_equivalent` (dense
state vectors, 1-F <= 1e-10), `not_equivalent`, `timeout` (inconclusive: time limit or out of memory).

## Regenerating

Summaries and paper numbers (standard library only, from the repository root):

    python analysis/verification/summarize.py previous
    python analysis/verification/summarize.py final
    python analysis/verification/summarize.py final/numeric
    python analysis/verification/paper_numbers.py

Re-running the checks needs a separate environment with `mqt.qcec` 3.11.0, `mqt.core` 3.11.0, qiskit 2.6.1 and stim
1.16.0 (not bundled; all from PyPI):

    python analysis/verification/qcec_verify.py analysis/verification/final/outputs/cz-large_std \
        --out scratch/full.jsonl --workers 2 --nthreads 4 --timeout 600
    python analysis/verification/qcec_verify.py analysis/verification/final/outputs/cz-qasm --mode sv --out scratch/sv.jsonl
    python analysis/verification/unitary_check.py analysis/verification/final/numeric/outputs/numeric-* --out scratch/unitary.jsonl
    python analysis/verification/dense_random_check.py \
        analysis/verification/final/outputs/cz-qasm/qasmbench_qram_20__heavy_hex_d5__s0.json.gz

Re-creating the cases needs quspect at the commit to be verified:

    PYTHONPATH=$QUSPECT_PATH python -m analysis.verification.compile_dump --suite large_std \
        --ref compilation/results/20261029-234009_previous-large --jobs 8          # see the module docstring
    python analysis/verification/numeric_cases.py compilation/results/20261108-010401_final-ablation-bitident

## Paper items

`paper_numbers.py` prints all of the following.

Limitation (ii):

| Statement | Value | Source |
|---|---|---|
| outputs with more than 20 physical qubits, identical to the reported metrics | 220 / 220 (both versions) | `*/outputs/*/manifest.csv` |
| previous version: proven / dense state vectors / not equivalent / inconclusive | 102 / 25 / 0 / 93 | `previous/results/summary.json` |
| previous version: relaxed threshold 1e-10 | 4 outputs | `previous/results/verification.csv`, column `tolerance` |
| previous version: 1-F of the dense tests | at most 3.9e-13 | `previous/results/sv.jsonl`, `sv27.jsonl` |
| previous version: Large-20 inconclusive | 66 of 80 | `previous/results/summary.json`, `cz-large_std` |
| fault injection: deletions of single gates, rz errors of 1e-3 and 1e-5, wrong output permutation | 33 detected, 6 timeouts, none accepted | `previous/results/mutation.jsonl` |
| final version: proven (relaxed) / dense / not equivalent / inconclusive | 92 (6) / 28 / 0 / 100 | `final/results/summary.json`, `verification.csv` |
| final version: Large-20 inconclusive (proven) | 65 of 80 (15) | `final/results/summary.json` |
| byte-identical outputs of the two versions | 17 of 220 | `previous/outputs`, `final/outputs` |
| `qram_20` on heavy-hex under CZ (seed 0): QCEC simulation checker reports non-equivalence at both thresholds; dense 1-F | 3.9e-13 | `final/results/full-*.jsonl`, `relaxed.jsonl`, `sv.jsonl` |

Two numbers of that paragraph are not stored and are recomputed by a script: the 1-F of random entangled inputs
for `qram_20` (`dense_random_check.py`, 7e-14 to 8e-14) and the 1-F = 2.5e-11 of a single 1e-5 rotation error
(mutation `rz_eps5` of `mutation_test.py` on the previous-version `qram_20` output, checked with
`qcec_verify.sv_check`).

Sec. "Correctness and complexity" (final version, `final/numeric/`):

| Statement | Value | Source |
|---|---|---|
| outputs with numerical instantiation | 420 | `outputs/numeric-*/manifest.csv` |
| proven equivalent by QCEC | 357, of which 90 only at 1e-10 | `results/summary.json`, `verification.csv` |
| inconclusive | 1 (`qaoa_32` on `grid_5x7`, 33 qubits) | `results/summary.md` |
| checked densely | 62 | `results/summary.json` |
| of these, reported not equivalent by QCEC | 30 at the strict thresholds (26 by the simulation checker); in the re-check at 1e-10, 13 are again not equivalent, 16 inconclusive and 1 probably equivalent | `results/full-node.jsonl`, `relaxed.jsonl` |
| full unitaries among those 30 | 16, deviation at most 1.0e-9 | `results/unitary.jsonl` |
| dense state vectors | 417 outputs, 1-F <= 1.2e-12 | `results/sv.jsonl` |
| full unitaries | 324 outputs, median deviation 1.6e-14, 7 above 1e-10, 1 above 1e-9 (`small_vqe_uccsd_n4_4` on `grid_2x2`: 1.02e-9, 1-|tr|/d = 1.3e-14) | `results/unitary.jsonl` |
