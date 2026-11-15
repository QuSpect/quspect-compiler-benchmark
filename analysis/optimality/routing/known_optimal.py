"""Routing gap on the known-optimal benchmarks QUEKO and QUBIKOS.

- QUEKO (Tan & Cong, IEEE TC 2021; https://github.com/tbcdebug/QUEKO-benchmark, commit d654227, BSD-3-Clause):
  the circuits are built on the device coupling graph, so a layout with 0 SWAPs exists and the optimal depth is known.
- QUBIKOS (Ping, Lin, Tan, Cong, arXiv:2502.08839; https://github.com/ping-shuo-hao/qubikos, commit 442a994):
  the generator builds circuits with a given optimal SWAP count (gates executed in the given order, no commutation).

Neither benchmark is bundled: pass local checkouts with ``--queko`` and ``--qubikos``. The QUBIKOS circuits are
re-created by the upstream generator from the seeds of ``qubikos/meta.json``. For every (circuit, device),
quspect O3 / Qiskit O3 / tket O2 (same wrappers as compilation/, CZ gate set) compile end to end; the SWAPs of
routing alone are counted separately (quspect: stats.num_swaps; Qiskit: after init+layout+routing; tket: after DefaultMappingPass).

Usage (repository root):
    PYTHONPATH=$QUSPECT_PATH:. python analysis/optimality/routing/known_optimal.py \
        --queko <QUEKO checkout> --qubikos <QUBIKOS checkout> --jobs 6
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import multiprocessing as mp
import random
import re
import signal
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent

COMPILERS = ("quspect_O3", "qiskit_O3", "tket_O2")
TIMEOUT = 1200

# QUEKO file-name prefix -> device (edge lists are read from CONNECTION.py of the QUEKO repository, INDEX_CONNECTION_LIST)
QUEKO_DEVICE = {"16QBT": "Aspen-4", "20QBT": "Tokyo", "53QBT": "Rochester", "54QBT": "Sycamore"}


def queko_edges(queko_dir: Path) -> dict[str, list[tuple[int, int]]]:
    src = (queko_dir / "CONNECTION.py").read_text()
    body = src[src.index("INDEX_CONNECTION_LIST") :]
    body = body[body.index("{") :]
    depth = 0
    for i, ch in enumerate(body):
        depth += ch == "{"
        depth -= ch == "}"
        if depth == 0:
            body = body[: i + 1]
            break
    import ast

    return {k: [tuple(e) for e in v] for k, v in ast.literal_eval(body).items()}


def queko_selection(queko_dir: Path) -> list[Path]:
    """All 180 BNTF circuits; BSS: two circuits for each of 100/300/500/900 cycles per device; BIGD: circuit 0 of each class."""
    sel = sorted((queko_dir / "BNTF").glob("*.qasm"))
    for f in sorted((queko_dir / "BSS").glob("*.qasm")):
        m = re.match(r"(\d+)QBT_(\d+)CYC_QSE_(\d+)\.qasm", f.name)
        if m and int(m.group(2)) in (100, 300, 500, 900) and int(m.group(3)) < 2:
            sel.append(f)
    for f in sorted((queko_dir / "BIGD").glob("*_0.qasm")):
        sel.append(f)
    return sel


def qubikos_devices() -> dict[str, list[tuple[int, int]]]:
    from compilation import topologies

    hh = topologies.heavy_hex(19)
    grid = topologies.grid(16)
    return {
        "grid_4x4": [tuple(e) for e in grid.edges],
        "heavy_hex_d3": [tuple(e) for e in hh.edges],
    }


def gen_qubikos(qubikos_dir: Path, out_dir: Path, queko_dir: Path) -> list[dict]:
    """Generate the QUBIKOS instances (fixed random seeds); writes the qasm files and returns their metadata."""
    spec = importlib.util.spec_from_file_location("QUBIKOS", qubikos_dir / "QUBIKOS.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    devices = qubikos_devices()
    qe = queko_edges(queko_dir)
    devices["aspen4"] = qe["Aspen-4"]
    devices["sycamore54"] = qe["Sycamore"]
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = []
    for dev, edges in devices.items():
        for nswap in (1, 2, 5, 10, 20):
            for rep in range(3):
                seed = sum(map(ord, dev)) * 1000 + nswap * 10 + rep
                random.seed(seed)
                n2q = max(60, 25 * nswap)
                name = f"qubikos_{dev}_s{nswap}_{rep}"
                bench, compiled = mod.generate_qubikos_circuit(
                    str(out_dir / f"{name}.qasm"),
                    str(out_dir / f"{name}_compiled.qasm"),
                    list(edges),
                    nswap,
                    n2q,
                    n2q,
                )
                g = sum(1 for i in bench.data if i.operation.num_qubits == 2)
                meta.append(
                    {"name": name, "device": dev, "opt_swaps": nswap, "n2q_input": g, "seed": seed}
                )
    return meta


def _topology(name: str, edges: list[tuple[int, int]]):
    from compilation.topologies import Topology, _norm

    n = max(max(e) for e in edges) + 1
    return Topology(name, "custom", n, _norm(list(edges)))


def _qiskit_route_swaps(qasm: str, topo) -> int:
    from qiskit import QuantumCircuit
    from qiskit.transpiler import CouplingMap, StagedPassManager
    from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

    from compilation.config import BASIS_GATES

    qc = QuantumCircuit.from_qasm_str(qasm)
    pm = generate_preset_pass_manager(
        optimization_level=3,
        coupling_map=CouplingMap(list(topo.edges) + [(b, a) for a, b in topo.edges]),
        basis_gates=list(BASIS_GATES),
        seed_transpiler=0,
    )
    sp = StagedPassManager(
        stages=["init", "layout", "routing"], init=pm.init, layout=pm.layout, routing=pm.routing
    )
    out = sp.run(qc)
    return sum(1 for i in out.data if i.operation.name == "swap")


def _tket_route_swaps(qasm: str, topo) -> tuple[int, int]:
    from pytket.architecture import Architecture
    from pytket.circuit import OpType
    from pytket.passes import DefaultMappingPass
    from pytket.qasm import circuit_from_qasm_str

    c = circuit_from_qasm_str(qasm)
    arch = Architecture([(a, b) for a, b in topo.edges])
    DefaultMappingPass(arch).apply(c)
    return c.n_gates_of_type(OpType.SWAP), c.n_gates_of_type(OpType.BRIDGE)


def run_one(job: tuple) -> dict:
    bench, name, dev, edges, qasm, comp, extra = job
    from compilation import metrics
    from compilation.circuits import normalize_qasm
    from compilation.compilers import REGISTRY

    qasm = normalize_qasm(qasm)
    topo = _topology(dev, edges)
    row = {"bench": bench, "circuit": name, "device": dev, "compiler": comp, **extra}
    t0 = time.perf_counter()
    res = REGISTRY[comp]().compile(qasm, topo, 0)
    row["seconds"] = round(time.perf_counter() - t0, 2)
    m = metrics.quality_metrics(res.circuit)
    row.update(n_2q=m["n_2q"], depth=m["depth"], depth_2q=m["depth_2q"])
    row["bad_edges"] = metrics.check_coupling(res.circuit, topo)
    row["bad_gates"] = metrics.check_basis(res.circuit)
    if topo.num_qubits <= 20:
        row["fidelity"] = metrics.check_equivalence(qasm, res, topo)
    if comp == "quspect_O3":
        row["route_swaps"] = res.extra.get("swaps")
    elif comp == "qiskit_O3":
        row["route_swaps"] = _qiskit_route_swaps(qasm, topo)
    elif comp == "tket_O2":
        row["route_swaps"], row["route_bridges"] = _tket_route_swaps(qasm, topo)
    return row


def _worker(job: tuple) -> dict:
    def alarm(signum, frame):  # noqa: ANN001, ARG001
        raise TimeoutError

    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(TIMEOUT)
    try:
        return run_one(job)
    except BaseException as exc:  # noqa: BLE001
        return {
            "bench": job[0], "circuit": job[1], "device": job[2], "compiler": job[5], **job[6],
            "error": f"{type(exc).__name__}: {exc}"[:300], "tb": traceback.format_exc()[-600:],
        }
    finally:
        signal.alarm(0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queko", required=True)
    ap.add_argument("--qubikos", required=True)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default=str(HERE / "results" / "known_optimal.jsonl"))
    ap.add_argument("--skip", default="", help="result file of another machine: its finished (circuit, compiler) pairs are skipped")
    ap.add_argument("--ascending", action="store_true", help="small circuits first (to share the run with another machine from both ends)")
    a = ap.parse_args()
    queko = Path(a.queko)
    qe = queko_edges(queko)
    jobs = []
    if a.only in ("", "queko"):
        for f in queko_selection(queko):
            dev = QUEKO_DEVICE[f.name[:5]]
            qasm = f.read_text()
            n_cx = len(re.findall(r"^\s*cx\b", qasm, flags=re.M))
            for comp in COMPILERS:
                jobs.append(("QUEKO", f"{f.parent.name}/{f.stem}", dev, qe[dev], qasm, comp,
                             {"opt_swaps": 0, "n2q_input": n_cx}))
    if a.only in ("", "qubikos"):
        qdir = HERE / "qubikos"
        meta_file = qdir / "meta.json"
        meta = json.loads(meta_file.read_text()) if meta_file.exists() else None
        if meta is None or any(not (qdir / f"{m['name']}.qasm").exists() for m in meta):
            # The circuits are not distributed (the upstream generator has no licence): regenerate them with
            # the upstream checkout. The seeds are fixed, so the stored metadata must be reproduced.
            new = gen_qubikos(Path(a.qubikos), qdir, queko)
            if meta is None:
                meta_file.write_text(json.dumps(new, indent=1))
            elif new != meta:
                raise SystemExit("regenerated QUBIKOS instances differ from qubikos/meta.json "
                                 "(check the commit of the QUBIKOS checkout: 442a994)")
            meta = meta or new
        devs = qubikos_devices()
        devs["aspen4"] = qe["Aspen-4"]
        devs["sycamore54"] = qe["Sycamore"]
        for m in meta:
            qasm = (qdir / f"{m['name']}.qasm").read_text()
            for comp in COMPILERS:
                jobs.append(("QUBIKOS", m["name"], m["device"], devs[m["device"]], qasm, comp,
                             {"opt_swaps": m["opt_swaps"], "n2q_input": m["n2q_input"]}))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["circuit"], r["compiler"]))
    if a.skip and Path(a.skip).exists():
        for line in Path(a.skip).read_text().splitlines():
            r = json.loads(line)
            if "error" not in r:
                done.add((r["circuit"], r["compiler"]))
    jobs = [j for j in jobs if (j[1], j[5]) not in done]
    # large circuits first
    jobs.sort(key=lambda j: len(j[4]) if a.ascending else -len(j[4]))
    print(len(jobs), "jobs", flush=True)
    ctx = mp.get_context("spawn")
    with ctx.Pool(a.jobs, maxtasksperchild=4) as pool, out.open("a") as f:
        for i, row in enumerate(pool.imap_unordered(_worker, jobs)):
            f.write(json.dumps(row) + "\n")
            f.flush()
            print(i, row["circuit"], row["compiler"], row.get("n_2q"), row.get("n2q_input"),
                  row.get("route_swaps"), row.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
