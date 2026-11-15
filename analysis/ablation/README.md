# Ablation analysis

Scripts and summaries behind the section "Where the advantage comes from" of the paper: the leave-one-out and
grouped ablations of the previous version of the compiler, the ablation of the final compiler, and the two
contribution-ladder figures.

All commands are run from the repository root. The scripts only read `compilation/results/*/results.csv`;
they do not compile anything (except `digest.py`).

## Compiler builds

The ablation switches are not part of the released compiler. They live on two tags of the quspect repository:

| tag | compiler |
|---|---|
| `paper-r20-ablation` | previous version (quspect `8ec73d8`, tag `paper-r20`) with ablation switches |
| `paper-r21-ablation` | final version (quspect `be4ecda`) with ablation switches |

A switch is selected through the compiler label of `compilation/compilers/quspect_ablation.py`:
`quspect_O3_no_<component>` removes one component, `quspect_O3_grp_<name>` a group of components of the
previous version, and `quspect_O3_grp_final_<name>` a group in the final version (the group that removes all
components added in the final version is itself named `final`, hence the label `quspect_O3_grp_final_final`).
With all switches off, both builds are bit-identical to the unmodified compiler (see "Bit-identity" below).

## Files

| file | content |
|---|---|
| `summarize.py` | Leave-one-out summary of one result directory: geometric-mean ratio without / with each component and better / same / worse counts, per-case medians over seeds. |
| `ladder.py` | Grouped ablation and contribution ladders of one result directory, relative to the full compiler and to Qiskit O3 on the common case set. `--final` selects the configurations of the final compiler. |
| `ladder_figure.py` | Draws the contribution-ladder figure from the ladder summaries. |
| `final_summary.py` | Runs `summarize` and `ladder` on all result directories of the final-compiler ablation and writes the three files below. |
| `final_summary.json`, `final_summary.md` | Generated: per suite, leave-one-out table, group table and ladders of the final compiler, and a row-by-row check that the baseline of each ablation job equals an independent run of the final compiler. |
| `final_tables.md` | Generated: the same numbers with the suites as columns; the paper table is typed from this file. |
| `digest.py` | SHA-256 digests of compiler outputs (circuit and layouts), used for the bit-identity checks. |

## Result directories used

Previous version (three seeds), under `compilation/results/`:

| directory | content | Qiskit O3 reference |
|---|---|---|
| `20261106-222254_previous-ablation-qasm-cz` | leave-one-out, Standard-42, CZ | `20261029-231157_previous-std-cz` |
| `20261106-233910_previous-ablation-full` | leave-one-out, synthetic suite, CZ | `20261029-232736_previous-full` |
| `20261106-222300_previous-ablation-large` | leave-one-out, Large-20, CZ | `20261029-234009_previous-large` |
| `20261106-233829_previous-ablation-arxiv` | leave-one-out, arXiv evaluation set, CZ | `20261030-013909_previous-arxiv-cz` |
| `20261106-234548_previous-ablation-qasm-ibm` | orientation / stabilizer selection, Standard-42, IBM basis | `20261029-230009_previous-std-ibm` |
| `20261107-001128_previous-ablation-arxiv-ibm` | orientation / stabilizer selection, arXiv evaluation set, IBM basis | none |
| `20261107-001405_previous-ablation-qasm-cx` | orientation / stabilizer selection, Standard-42, CX basis | `20261029-224823_previous-std-cx` |
| `20261107-030642_previous-ablation-grp-qasm-cz` | groups and ladders, Standard-42 | `20261029-231157_previous-std-cz` |
| `20261107-035944_previous-ablation-grp-full` | groups and ladders, synthetic suite | `20261029-232736_previous-full` |
| `20261107-024431_previous-ablation-grp-large` | groups and ladders, Large-20 | `20261029-234009_previous-large` |
| `20261107-035944_previous-ablation-grp-arxiv` | groups and ladders, arXiv evaluation set | `20261030-013909_previous-arxiv-cz` |

Each leave-one-out directory contains its `ablation_summary.json`, each group directory its
`ladder_summary.json`.

Final compiler (seed 0), under `compilation/results/`:

| suite | new components, groups and ladders | earlier components | Qiskit O3 reference | unmodified final compiler |
|---|---|---|---|---|
| Standard-42 | `20261108-021228_final-ablation-qasm-cz` | `20261108-043625_final-ablation-old-qasm-cz` | `20261029-231157_previous-std-cz` | `20261108-002244_devcheck-std-cz` |
| synthetic | `20261108-031915_final-ablation-full` | `20261108-051958_final-ablation-old-full` | `20261029-232736_previous-full` | `20261108-003536_devcheck-full` |
| Large-20 | `20261108-040547_final-ablation-large` | not run | `20261029-234009_previous-large` | `20261108-004755_devcheck-large` |
| arXiv evaluation set | `20261108-030100_final-ablation-arxiv` | `20261108-050724_final-ablation-old-arxiv` | `20261030-013909_previous-arxiv-cz` | `20261108-014003_final-arxiv-cz` |
| `devset` | `20261108-054846_final-ablation-devset` (513 cases with 6-16 qubits) | not run | `20261107-155259_devset-previous` | `20261108-002246_devset-stacked-c` |

## Paper items

| paper item | source | command |
|---|---|---|
| Table "Leave-one-out ablation of quspect O3 under the CZ gate set" | `ablation_summary.json` of the four CZ leave-one-out directories | `summarize` (below) |
| Table "Single-qubit components under the IBM and CX bases" | `ablation_summary.json` of the two IBM-basis directories and the CX-basis directory | `summarize` (below) |
| Grouped ablation, ladder shares and reference-pipeline ratios in the text (previous version) | `ladder_summary.json` of the four group directories | `ladder` (below) |
| Figure "Contribution ladder of the previous version" (`paper/figures/previous/ablation_ladder.pdf`) | the four `ladder_summary.json`, ladder A | `ladder_figure` (below) |
| Table "Ablation of the final compiler" and the numbers of the text that follows it | `final_tables.md`, `final_summary.json` | `final_summary` (below) |
| Figure "Contribution ladder of the final compiler" (`paper/figures/final/ablation_ladder.pdf`) | `final_summary.json`, ladder A | `ladder_figure --final` (below) |
| Per-circuit examples in the text (GHZ, adders, quantum volume, QAOA-SK-10, ...) | `results.csv` of the leave-one-out directories | read directly |
| Bit-identity of the ablation builds with all switches off | `*-bitident` directories | `digest --compare` (below) |

In the group tables, `vs_base` is the ratio to the full compiler and `vs_qiskit` the ratio to Qiskit O3. The
rows "routing group", "synthesis group" and "scheduling" of the final-compiler table are the configurations
`route`, `synth` and `post`; "all final-round components", "CNOT-phase resynthesis", "instantiation" and
"plain-SABRE and beam" are `final`, `pp`, `num` and `cand`. In the ladders, the share of a step is its part of
the log-gap between the naive pipeline and the full compiler; the shares quoted in the text relative to
Qiskit O3 or to the reference pipeline follow from the `vs_qiskit` column.

## Commands

Previous version, one leave-one-out directory (repeat for each row of the first table; omit `--qiskit` where
there is no reference):

    python -m analysis.ablation.summarize compilation/results/20261106-222254_previous-ablation-qasm-cz \
        --qiskit compilation/results/20261029-231157_previous-std-cz \
        --json compilation/results/20261106-222254_previous-ablation-qasm-cz/ablation_summary.json

Previous version, one group directory:

    python -m analysis.ablation.ladder compilation/results/20261107-030642_previous-ablation-grp-qasm-cz \
        --qiskit compilation/results/20261029-231157_previous-std-cz \
        --json compilation/results/20261107-030642_previous-ablation-grp-qasm-cz/ladder_summary.json

Final compiler:

    python -m analysis.ablation.final_summary            # final_summary.json, final_summary.md
    python -m analysis.ablation.final_summary --tables   # final_tables.md

Figures:

    python -m analysis.ablation.ladder_figure                                               # previous version
    python -m analysis.ablation.ladder_figure --final analysis/ablation/final_summary.json  # final compiler

Bit-identity. The stored digests are in `compilation/results/20261106-212259_previous-ablation-bitident`
(`dig_*_ref.json`: previous version; `dig_*_abl.json`, `dig2_*_abl.json`: ablation build, switches off),
`20261107-024000_previous-ablation-grp-bitident` (`dig3_*.json`: ablation build after the group switches were
added, compared with the same `dig_*_ref.json`) and `20261108-010401_final-ablation-bitident` (`*_ref.json`:
final compiler; `*_abl.json`: its ablation build). To compare two stored files, or to recompute one with a
given quspect source tree:

    python -m analysis.ablation.digest --compare <ref.json> <abl.json>
    PYTHONPATH=<quspect source tree> python -m analysis.ablation.digest --suite qasm --level 3 --jobs 16 --out a.json

Rerunning an ablation itself requires a checkout of the corresponding tag on `PYTHONPATH` and
`python -m compilation.run --suite <suite> --compilers quspect_O3,quspect_O3_no_<component>,...`; the exact
arguments of every job are recorded in `meta.json` of its result directory.
