#!/bin/bash
# Build steps for the external opponents of the "Further opponents" comparison: GUOQ / QUESO, Quartz,
# the Qiskit AI transpiler passes and the Benchpress circuit set.
# Tested on macOS arm64; on Linux use the linux/x64 JDK archive and JAVA_HOME=$H/jdk.
# Everything is installed under $SUPEROPT_HOME (default: $HOME/superopt), separate from the benchmark's own venv.
#
# The upstream sources are cloned at pinned commits and patched locally; no upstream code is bundled in this
# repository (see README.md in this directory for the attribution of the two patches).
set -euo pipefail
H=${SUPEROPT_HOME:-$HOME/superopt}
HERE=$(cd "$(dirname "$0")" && pwd)
BENCH_PY=${BENCH_PY:-python3}   # interpreter used to create the virtual environments
mkdir -p "$H/src" "$H/dl" && cd "$H"

# JDK 21 (Temurin) and Maven 3.9.9, unpacked into $H
curl -sSL -o dl/jdk.tar.gz "https://api.adoptium.net/v3/binary/latest/21/ga/mac/aarch64/jdk/hotspot/normal/eclipse"
curl -sSL -o dl/maven.tar.gz https://repo1.maven.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.tar.gz
mkdir -p jdk maven && tar xzf dl/jdk.tar.gz -C jdk --strip-components 1 && tar xzf dl/maven.tar.gz -C maven --strip-components 1
export JAVA_HOME=$H/jdk/Contents/Home PATH=$H/jdk/Contents/Home/bin:$H/maven/bin:$PATH

# GUOQ (includes QUESO): pinned commit; the patch only makes the port of the resynthesis service configurable
# through the environment variable GUOQ_RESYNTH_PORT
git clone -q https://github.com/qqq-wisc/guoq.git src/guoq
git -C src/guoq checkout -q 8c4c3a5a6dfc9f7fc375ec16c2180139f0a8cb1a
git -C src/guoq apply "$HERE/guoq.patch"
(cd src/guoq && mvn -q package -Dmaven.test.skip -Dmaven.repo.local="$H/m2")

# venv of the resynthesis service (BQSKit 1.2.1 / qiskit 2.6.1, the versions used by the benchmark)
uv venv -q -p "$BENCH_PY" .venv-superopt
uv pip install -q -p .venv-superopt/bin/python qiskit==2.6.1 bqskit==1.2.1 bqskitrs==0.4.1 numpy networkx pybind11

# Quartz: pinned commit; the patch disables OpenMP (single-threaded; no libomp needed), raises the precision of
# angle parsing from 6 to 17 decimals, and adds the build target of the driver quartz_nam_opt.cpp
git clone -q https://github.com/quantum-compiler/quartz.git src/quartz
git -C src/quartz checkout -q 2a5892efd6dab9ce763510abb131a2615e24205c
git -C src/quartz submodule update --init --depth 1 -q
git -C src/quartz apply "$HERE/quartz.patch"
mkdir -p src/quartz/src/bench && cp "$HERE/quartz_nam_opt.cpp" src/quartz/src/bench/
cmake -S src/quartz -B build-quartz -G Ninja -DCMAKE_BUILD_TYPE=Release -DPython_EXECUTABLE="$H/.venv-superopt/bin/python"
cmake --build build-quartz --target quartz_nam_opt

# Qiskit AI transpiler passes: qiskit-ibm-transpiler 0.18.0 needs qiskit <= 2.4 (2.5 removed a module it imports)
uv venv -q -p "$BENCH_PY" .venv-aitp
uv pip install -q -p .venv-aitp/bin/python "setuptools<81" wheel
uv pip install -q -p .venv-aitp/bin/python --no-build-isolation qiskit==2.4.0 qiskit-ibm-transpiler==0.18.0
# the first run downloads the models from the public Hugging Face repositories qiskit/ai-transpiler_* into
# $HF_HOME (no IBM account needed)
HF_HOME=$H/hf .venv-aitp/bin/python -c "
from qiskit_ibm_transpiler.model_bootstrap import ensure_models_loaded
for t in ('routing', 'linear_function'): ensure_models_loaded(t)"

# Benchpress circuit set (exported to compilation/qasm_benchpress/, see export.py there)
git clone -q https://github.com/Qiskit/benchpress.git src/benchpress
git -C src/benchpress checkout -q 4c04b38a53fc231a89f1a6bc9541c1b641ed6dcf
