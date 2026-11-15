# Benchpress circuit set (QASMBench subset)

84 circuits (2-100 qubits) used for the comparison on the Benchpress circuit selection
(`python -m compilation.run --qasm-dir compilation/qasm_benchpress --topologies line,grid,heavy_hex,full --seeds 0`).

## Sources

- **Selection:** Benchpress (P. D. Nation et al., "Benchmarking the performance of quantum computing software
  for quantum circuit creation, manipulation and compilation", Nat. Comput. Sci. 2025,
  doi:10.1038/s43588-025-00792-y), repository <https://github.com/Qiskit/benchpress>, commit `4c04b38`,
  Apache-2.0. The files are taken by the same rule as Benchpress's `abstract_transpile/test_qasmbench.py`:
  every `.qasm` under `benchpress/qasm/qasmbench-{small,medium,large}` whose file name does not contain
  `transpiled`.
- **Circuits:** QASMBench (A. Li, S. Stein, S. Krishnamoorthy and J. Ang, "QASMBench: A Low-Level Quantum
  Benchmark Suite for NISQ Evaluation and Simulation", ACM Trans. Quantum Comput. 2023),
  <https://github.com/pnnl/QASMBench>, as vendored in Benchpress at the commit above. Every file in this
  directory is derived from a QASMBench file and is redistributed under the QASMBench licence reproduced
  below.

## Processing

Each file is the output of `compilation.circuits.normalize_qasm` (final measurements and barriers removed,
gates outside `INPUT_GATES` translated by qiskit `transpile(optimization_level=0)`), named
`<set>_<name>_<qubits>.qasm`. Benchpress compiles these circuits to four abstract topologies (all-to-all,
square, heavy-hex, linear); this benchmark uses the corresponding `full` / `grid` / `heavy_hex` / `line`
(the smallest instance that fits the circuit, which need not equal the size of Benchpress's
FlexibleBackend).

Filter: at most 100 qubits and 2q + 6*ccx <= 15000 (as for `qasm_large`); circuits with mid-circuit
measurement or classical control and circuits without any multi-qubit gate are left out. Of the 123 files,
84 are exported (49 with <= 20 qubits, 35 with 21-100 qubits) and 39 skipped; `export_log.json` gives the
reason for each. To regenerate from a Benchpress checkout at the commit above:

    python -m compilation.qasm_benchpress.export /path/to/benchpress

## Licenses

### QASMBench notice (reproduced as required for redistribution)

```
Copyright © 2020, Battelle Memorial Institute

1.Battelle Memorial Institute (hereinafter Battelle) hereby grants permission
to any person or entity lawfully obtaining a copy of this software and associated
documentation files (hereinafter “the Software”) to redistribute and use the
Software in source and binary forms, with or without modification.  Such person
or entity may use, copy, modify, merge, publish, distribute, sublicense, and/or
sell copies of the Software, and may permit others to do so, subject to the
following conditions:

- Redistributions of source code must retain the above copyright notice, this list
of conditions and the following disclaimers.

- Redistributions in binary form must reproduce the above copyright notice, this list
of conditions and the following disclaimer in the documentation and/or other materials
provided with the distribution.

- Other than as used herein, neither the name Battelle Memorial Institute or Battelle
may be used in any form whatsoever without the express written consent of Battelle.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY
EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES
OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT
SHALL BATTELLE OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.


NOTICE:

This material was prepared as an account of work sponsored by an agency of the United
States Government. Neither the United States Government nor the United States Department
of Energy, nor Battelle, nor any of their employees, nor any jurisdiction or organization
that has cooperated in the development of these materials, makes any warranty, express or
implied, or assumes any legal liability or responsibility for the accuracy, completeness,
or usefulness or any information, apparatus, product, software, or process disclosed, or
represents that its use would not infringe privately owned rights.

Reference herein to any specific commercial product, process, or service by trade name,
trademark, manufacturer, or otherwise does not necessarily constitute or imply its
endorsement, recommendation, or favoring by the United States Government or any agency
thereof, or Battelle Memorial Institute. The views and opinions of authors expressed
herein do not necessarily state or reflect those of the United States Government or
any agency thereof.



                    PACIFIC NORTHWEST NATIONAL LABORATORY
                         operated by BATTELLE for the
                      UNITED STATES DEPARTMENT OF ENERGY
                       under Contract DE-AC05-76RL01830
```

### Benchpress (Apache-2.0)

Benchpress is licensed under the Apache License, Version 2.0
(<https://www.apache.org/licenses/LICENSE-2.0>). No Benchpress code is included here; only its circuit
selection rule is followed.
