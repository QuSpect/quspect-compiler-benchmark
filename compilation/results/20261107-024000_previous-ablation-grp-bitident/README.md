# Bit-identity after adding the reference-pipeline switches (previous version)

Same method as `20261106-212259_previous-ablation-bitident` (`analysis.ablation.digest`). `dig3_*.json` are the
digests of the ablation build at commit 16fbb94 (which adds the `kak` / `sabre2` / `gauge` switches) with
`QUSPECT_ABLATE` unset. They are compared with `20261106-212259_previous-ablation-bitident/dig_*_ref.json`
(unmodified previous version, commit 8ec73d8, recompiled on the same machine). Standard-42 with the CZ gate set at
O1 / O2 / O3 (630 cases each), synthetic suite O3 (476), arXiv evaluation set O3 (825) and Large-20 O3 (80):
0 cases differ (`compare.log`).
