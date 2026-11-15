# Build recipe for the external opponents

Files:

- `setup.sh` - clones GUOQ (with QUESO), Quartz and Benchpress at pinned commits, applies the two patches below,
  builds them, and creates the virtual environments for the resynthesis service and for the Qiskit AI transpiler
  passes. Everything is installed under `$SUPEROPT_HOME` (default `$HOME/superopt`), which is where
  `compilation/compilers/` looks for the tools.
- `guoq.patch` - patch for GUOQ (https://github.com/qqq-wisc/guoq, commit
  `8c4c3a5a6dfc9f7fc375ec16c2180139f0a8cb1a`): the port of the resynthesis service is read from the environment
  variable `GUOQ_RESYNTH_PORT` (default 8080), so that several instances can run side by side.
- `quartz.patch` - patch for Quartz (https://github.com/quantum-compiler/quartz, commit
  `2a5892efd6dab9ce763510abb131a2615e24205c`): OpenMP disabled (single-threaded runs), angle parsing with 17
  instead of 6 decimals, and a build target for `quartz_nam_opt`.
- `quartz_nam_opt.cpp` - driver written for this benchmark (not part of Quartz); it links against the Quartz runtime
  and makes the greedy and search phases reject rewrites that would place a CX on a non-coupled pair.

## Attribution

GUOQ and Quartz are distributed by their authors under the Apache License, Version 2.0. The two `.patch` files in
this directory are modifications of files of those projects (the changed files are listed in the patch headers) and
are provided under the same licence, http://www.apache.org/licenses/LICENSE-2.0. No upstream source code is bundled
in this repository beyond the context lines of the patches; `setup.sh` fetches the upstream sources at the pinned
commits.

## What the outputs back

The opponents built here produce the runs `compilation/results/*_opponents-*`, which `analysis/competitors/analyze.py`
summarizes into `analysis/competitors/summary_{final,previous}.{json,md}` (Table "Further opponents" and the
Benchpress paragraph of the paper). `analysis/competitors/traces/` holds the per-case records of the
superoptimizer runs on the arXiv evaluation set; for GUOQ and QUESO they include the two-qubit count after 10, 30,
60, 120 and 300 s of search, which backs the 60 s / 300 s convergence statement (key `_traces` of the summaries).
