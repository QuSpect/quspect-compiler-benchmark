# Bit-identity of the ablation build with all switches off (final version)

Same method as `20261106-212259_previous-ablation-bitident` (`analysis.ablation.digest`).

- `dig_*_ref.json`: unmodified final version, quspect commit be4ecda.
- `dig_*_abl.json`: ablation build of the final version, commit c82472d, with `QUSPECT_ABLATE` unset.
- `dig_*.json.selected.json`: for every case, the candidate that the compiler selected.
- `dig_*.json.numeric.jsonl.gz`: the cases whose selected output contains numerically resynthesised blocks
  (logical circuit, output circuit, layouts); input of `analysis/verification/numeric_cases.py`.
- `log_*.txt`: output of each digest run; `compare.log`: output of the comparisons. Standard-42 with the CZ gate
  set at O1 / O2 / O3 (630 cases each), synthetic suite O3 (476), Large-20 O3 (80), arXiv evaluation set O3
  (825) and development set O3 (785): 0 cases differ. The first comparison of the synthetic suite was started
  before its reference digest had been written and was repeated (last two lines of `compare.log`).
