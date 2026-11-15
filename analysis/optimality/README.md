# Stage-level gaps and routing-cost diagnostic

Data and scripts behind the section "Stage-level gaps and routing-cost diagnostic" of the paper (its table of
stage gaps and all numbers of its prose). For each stage of quspect O3 for which an exact solution or a valid lower
bound can be computed, the gap of the compiler is measured.

Unless stated otherwise the experiments use the **previous version** of the compiler (quspect `8ec73d8`, public tag
`paper-r20`), unmodified; the window LNS and the scheduler are switched off at run time where needed. The routing
comparison was repeated with the **final version** (quspect `be4ecda`, released in v0.6.3).

All commands are run from the repository root. The summary scripts need only the Python standard library; the
experiment scripts need the benchmark environment (qiskit 2.6.1, pytket 2.18.5, scipy 1.18.1, numpy) and a quspect
checkout at the stated commit on `PYTHONPATH` (written `$QUSPECT_PATH` below).

## Layout

| Directory | Stage | Reference |
|---|---|---|
| `routing/` | routing (SWAP count and merge-aware cost), layout | same-layout A*, OLSQ2, QUEKO, QUBIKOS |
| `kendall/` | layered (Kendall-tau) routing on a line | exact DP of the aligned model, per-layer exact, swap network, 2QAN |
| `orientation/` | CX orientation (IBM basis) | integer program |
| `schedule/` | depth scheduling | commutation-DAG lower bound, time-indexed MILP |

## `routing/`

| File | Content |
|---|---|
| `small_exact.py` | compiles 60 circuits with 4-8 qubits on line / ring / grid / heavy-hex (240 instances) with the LNS on and off, records the selected routing candidate and runs quspect's exhaustive A* from the same initial layout (minimum SWAP count; minimum merge-aware cost) |
| `results/small_exact.jsonl` | result for the previous version (`8ec73d8`) |
| `results/small_exact_final.jsonl` | result for the final version (`be4ecda`, run with `QUSPECT_ABLATE=repass,pp_pre,num3q`, i.e. recompilation, pre-routing second start and whole-circuit instantiation off) |
| `olsq_run.py`, `olsq_one.py` | run OLSQ2 (free layout, SWAP objective, 600 s) on the routing DAGs exported by `small_exact.py` |
| `results/olsq.jsonl` | OLSQ2 results, keyed by a hash of the routing DAG (previous version only) |
| `known_optimal.py` | quspect O3 / Qiskit O3 / tket O2 on QUEKO (248 circuits) and QUBIKOS (60 circuits) |
| `results/known_optimal.jsonl`, `results/known_optimal_local.jsonl` | results of that run (shared by two machines; the second file wins for duplicates) |
| `qubikos/meta.json` | the 60 QUBIKOS instances: name, device, planted optimal SWAP count, two-qubit gates, generator seed |
| `summarize.py` | writes the two summaries below |
| `summary_tables.md` | previous version: QUEKO / QUBIKOS tables, same-layout and free-layout gaps, LNS on / off, per-instance table |
| `summary_tables_final.md` | final version: same-layout gaps, breakdown by the family of the selected candidate, comparison of the final two-qubit count with the previous version |

Regenerate the summaries:

    python analysis/optimality/routing/summarize.py > analysis/optimality/routing/summary_tables.md
    python analysis/optimality/routing/summarize.py --version final > analysis/optimality/routing/summary_tables_final.md

Re-run the experiments (minutes to hours):

    PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/routing/small_exact.py --jobs 6
    QUSPECT_ABLATE=repass,pp_pre,num3q PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/routing/small_exact.py \
        --jobs 6 --out analysis/optimality/routing/results/small_exact_final.jsonl
    OLSQ_PYTHON=<python of the OLSQ2 environment> python analysis/optimality/routing/olsq_run.py --olsq <OLSQ2 checkout>
    PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/routing/known_optimal.py \
        --queko <QUEKO checkout> --qubikos <QUBIKOS checkout> --jobs 6

### Third-party benchmarks and tools (not bundled)

| Name | Source | Licence | Use |
|---|---|---|---|
| QUEKO | https://github.com/tbcdebug/QUEKO-benchmark (now redirected to `qu-tan-um/QUEKO-benchmark`), commit `d654227` | BSD-3-Clause | circuits `BNTF/`, `BSS/`, `BIGD/` and the device edge lists of `CONNECTION.py` are read from a local checkout (`--queko`) |
| QUBIKOS | https://github.com/ping-shuo-hao/qubikos, commit `442a994` | none stated upstream | the generator `QUBIKOS.py` is imported from a local checkout (`--qubikos`) |
| OLSQ2 | https://github.com/WanHsuanLin/OLSQ2, commit `2b83601` | BSD-3-Clause | called by `olsq_one.py` from a local checkout, in its own environment (z3-solver) |

The QUBIKOS circuits themselves are **not distributed** here, because the upstream generator carries no licence.
`qubikos/meta.json` contains only our own parameters (seeds, device names, planted SWAP counts and gate counts).
When the `.qasm` files are missing, `known_optimal.py` re-creates them in `routing/qubikos/` with the upstream
generator and these seeds (`seed = 1000 * sum(ord(c) for c in device) + 10 * swaps + repetition`, minimum two-qubit
gate count `max(60, 25 * swaps)`) and stops if the regenerated metadata differ from `meta.json`. The devices are a
4x4 grid and the 19-qubit heavy-hex graph of this benchmark, and Aspen-4 and Sycamore-54 from QUEKO's
`CONNECTION.py`.

## `kendall/`

Quantum-volume circuits on a line (`qasm/qv_<n>_s<seed>.qasm`, generated by `qv_gen.py` with qiskit's
`QuantumVolume`; 36 instances with n = 6 ... 50).

| File | Content |
|---|---|
| `instances.py`, `qv_gen.py` | instance list, circuit generation, extraction of the block layers |
| `aligned_dp.py` | exact DP over all n! arrangements of the aligned model (n <= 10), per-layer exact (greedy) router, midpoint odd-even swap network |
| `async_exact.py`, `run_async_check.py` | exact optimum of the non-aligned (asynchronous) model for n = 6 |
| `run_models.py` -> `results/models.jsonl` | DP optimum, per-layer exact, swap network and asynchronous optimum per instance |
| `run_alap.py` -> `results/alap_dp.jsonl` | aligned DP with ALAP instead of ASAP layering (n = 8, 10) |
| `results/async_check.jsonl` | asynchronous against aligned optimum on 30 further six-qubit instances |
| `run_compile.py` -> `results/compile.jsonl` | quspect O3 / Qiskit O3 / tket O2 on the same instances |
| `run_candidates.py` -> `results/quspect_candidates.jsonl` | scores of all routing candidates of quspect O3 (n <= 20) |
| `dump_layers.py` -> `results/layers.json`, `run_2qan.py` -> `results/twoqan.jsonl` | 2QAN applied layer by layer |
| `summarize.py` -> `results/summary.csv`, `results/summary_tables.txt` | summary |

    python analysis/optimality/kendall/summarize.py > analysis/optimality/kendall/results/summary_tables.txt

2QAN (https://github.com/lllingoo/2QAN, Apache-2.0, `py2qan` 0.0.3) is not bundled; `run_2qan.py` ran in a separate
environment with Python 3.10 and qiskit-terra 0.20.2.

## `orientation/`

| File | Content |
|---|---|
| `capture.py` -> `capture.jsonl`, `instances.tar.gz` | records the 645 orientation problems that quspect O3 solves on Standard-42 and the synthetic suite under the IBM basis (189 compilations); the archive holds `instances/<circuit>__<topology>.pkl`, Python pickles of quspect circuit objects (loading them requires quspect; unpickle only files you trust) |
| `model.py` | exact chain-DP model of the orientation objective and the integer program (scipy / HiGHS) |
| `validate.py` | checks the model against quspect's C++ kernel |
| `evaluate.py` -> `results.jsonl` | five orientations per instance: none, greedy single flips, quspect local, quspect Lagrangian, ILP optimum |
| `variants.py` -> `variants.jsonl` | kernel variants (beam 64, 400 iterations, Lagrangian + hill climbing) |
| `summarize.py` -> `summary_tables.md`, `per_instance.csv` | summary |

    python analysis/optimality/orientation/summarize.py
    # re-run: (cd analysis/optimality/orientation && tar xzf instances.tar.gz && \
    #          PYTHONPATH=$QUSPECT_PATH:../../..:. python evaluate.py --jobs 5)

## `schedule/`

| File | Content |
|---|---|
| `compile_outputs.py` -> `rows.jsonl`, `qasm/<variant>/<case>.qasm.gz` | 350 cases (Standard-42 and the synthetic families with 6-20 qubits on five topologies), four circuits each: `quspect_O3` (final output), `quspect_O3_presched` (the same gates in their order before scheduling), `quspect_O3_nosched` (pipeline without scheduling), `qiskit_O3` |
| `lower_bound.py` | critical-path bound of the commutation DAG with a single-machine relaxation per qubit |
| `selftest.py`, `selftest_milp.py` | the bound and the MILP against exhaustive enumeration on random small circuits |
| `analyze.py` -> `bounds.csv` | depths and bounds of the saved circuits |
| `exact_opt.py` -> `exact_opt.csv` | time-indexed MILP on the 147 cases with at most 400 gates |
| `summarize.py` -> `summary_tables.md` | summary |

    python analysis/optimality/schedule/selftest.py        # 400 random circuits, bound never above the optimum
    python analysis/optimality/schedule/analyze.py         # recomputes bounds.csv from qasm/ (about 30 s)
    python analysis/optimality/schedule/summarize.py

The circuits under `schedule/qasm/` and `kendall/qasm/` are outputs of this benchmark (compiled or generated by the
scripts above), not third-party files.

## Paper items

Table of stage gaps (previous version):

| Row | Numbers | Source |
|---|---|---|
| Routing, merge-aware cost (158 routed instances) | +90 CZ (1.2%), 136 at 0, 156 within 6 CZ; LNS off +229 CZ (3.0%) | `routing/summary_tables.md`, "LNS on" / "LNS off", line "total gap ..." |
| Routing, SWAP count (150) | 1.134x, +17.9%; LNS off 1.151x | same file, line "SWAP count against the same-layout optimum" |
| Exact layout (QUEKO, 248) | 0 SWAPs in 241; Qiskit O3 247, tket O2 161 | same file, QUEKO table, row "Total" (cases at the optimum) |
| Routing, SWAP count (QUBIKOS, 60) | 2.51x; Qiskit O3 4.10x, tket O2 9.83x | same file, line "SWAPs / optimal SWAPs" |
| Layered routing (15 instances, n <= 10) | optimal in 14, +1 SWAP in 1; per-layer exact | `kendall/results/summary_tables.txt` |
| CX orientation (611) | energy 1.049x, 1q gates +3.3%; greedy 1.046x, local only +5.3% | `orientation/summary_tables.md`, first block |
| Depth scheduling (350) | 1.003x (2q depth 1.013x); default order 1.115x | `schedule/summary_tables.md`, rows "all" |
| Depth scheduling (147) | 1.002x, optimal in 93%, bound = optimum in 98% | `schedule/summary_tables.md`, MILP table |

Prose:

| Statement | Source |
|---|---|
| 240 instances, 173 need SWAPs, A* finished on 158 / 150; 18% more SWAPs; SWAP-minimal routings more expensive in 94 of 150, by 811 CZ; exceptions; LNS off 1.7% (39 worse, none better); 124 instances, 912 against 889 | `routing/summary_tables.md` |
| final compiler: 13.6% (1446 against 1273), 1.117x over 152, equal in 85; 556 CZ over 159, 94 without gap, 137 within 6 CZ; 445 CZ (45 instances) + 28 CZ (25) + 83 CZ (89); 26,143 against 28,431 (-8.0%); LNS off 1.9% (36 worse, 7 better) | `routing/summary_tables_final.md` |
| QUEKO misses (7 circuits, 1-8 SWAPs); QUBIKOS per device (10-21% more SWAPs than Qiskit on the 16-19-qubit devices, 43% of Qiskit and 5.3 times the optimum on Sycamore); 0.712 times the two-qubit gates of Qiskit O3, 59 of 60 | `routing/summary_tables.md`, QUEKO / QUBIKOS sections |
| layered routing: 14 of 15; Qiskit O3 1.09 (n = 6) to 1.31 (n = 50); 35 asynchronous instances; five of ten below the ASAP-aligned optimum | `kendall/results/summary_tables.txt` |
| orientation: 645 problems, 2-3811 CX, 611 solved; 4.9% / 216; 4.6% on 562; 7.3%; 157 / 154 / 251; 3.3% and 5.3%; 28-58%; 237 of 611 | `orientation/summary_tables.md`; QAOA-SK-10 (214 against 379) in `orientation/per_instance.csv`, row `qiskit_qaoa_sk_10__full_10` |
| scheduling: 400 random circuits; 0.3% / 1.3%, 87%; 280 cases 0.998 / 1.000; 93%, 0.2%, 98%; 11.5%; QFT-10 89 against 73; 19 cases below the gate-level bound | `schedule/selftest.py`, `schedule/summary_tables.md` |
