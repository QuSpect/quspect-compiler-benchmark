# Bit-identity of the ablation build with all switches off (previous version)

`analysis.ablation.digest` runs `transpile` for every (circuit, topology, seed) and takes the SHA-256 of the
exported physical-circuit QASM text together with the initial / final layout.

- `dig_*_ref.json`: unmodified previous version, quspect commit 8ec73d8 (recompiled on the same machine).
- `dig_*_abl.json`: ablation build, commit a3092a4, with `QUSPECT_ABLATE` unset.
- `compare.log`: result of the comparison. Standard-42 with the CZ gate set at O1 / O2 / O3 (630 cases each),
  synthetic suite O3 (476), arXiv evaluation set O3 (825) and Large-20 O3 (80): 0 cases differ.
- `dig2_*_abl.json`, `compare2.log`: digests recomputed with the ablation build after the cache-isolation fix
  (commit 46b640a, one memo table per ablation state), compared with the same `*_ref.json`: again 0 cases differ.

Regenerate one digest with
`QBENCH_BASIS=cz python -m analysis.ablation.digest --suite qasm --level 3 --out <file>` and compare two with
`python -m analysis.ablation.digest --compare <ref> <abl>` (see `analysis/ablation/README.md`).
