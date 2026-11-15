"""Driver of the beam-router ablation: reuses the start layouts, circuit reconstruction and replay check
of ../run_beam.py.

A configuration is a set of beam_ablate_route.py parameters plus environment switches of the C++ core.
Results are written to <out_dir>/<config>_<tag>.json.
Usage (quspect a7ba770 with beam_ablation_switches.patch applied and rebuilt, on PYTHONPATH):
  python run_ablation.py --suite S --tag 72 --configs default,w1 --jobs 6 --out-dir D
`--suite 72` reads sabre_suite.json from the SimpleTES checkout (SIMPLETES_ROOT).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run_beam  # noqa: E402

D = dict(width=128, ext_depth=8, gamma=0.7, w=0.5, alpha=3.0, iters=2, decay=1.0, identity=0, cap=0.0, env={})
CONFIGS = {
    "default": {},
    "w1": dict(width=1),
    "w8": dict(width=8),
    "w32": dict(width=32),
    "nodedup": dict(env={"QS_BEAM_NO_DEDUP": "1"}),
    "novalve": dict(cap=3.0, env={"QS_BEAM_NO_VALVE": "1"}),
    "noiter": dict(iters=0),
    "ident": dict(identity=1),
    "ident_noiter": dict(identity=1, iters=0),
    "nodecay": dict(decay=0.0),
    "novalve_nodecay": dict(decay=0.0, cap=3.0, env={"QS_BEAM_NO_VALVE": "1"}),
    "nodedup_nodecay": dict(decay=0.0, env={"QS_BEAM_NO_DEDUP": "1"}),
    "nolook": dict(w=0.0),
    # 15-step lookahead, width 8, commit one SWAP; window 7, gamma 0.7; identity layout, no layout iteration,
    # no decay penalty, no deduplication inside the lookahead
    "qiu": dict(width=8, ext_depth=7, iters=0, decay=0.0, identity=1,
                env={"QS_BEAM_COMMIT_DEPTH": "15", "QS_BEAM_NO_DEDUP": "1"}),
    # differs from w8 only by the rolling commit (15-step lookahead); everything else as the default
    "roll_w8": dict(width=8, env={"QS_BEAM_COMMIT_DEPTH": "15"}),
}


def cfg_of(name):
    c = {**D, **CONFIGS[name]}
    argv = [c["width"], c["ext_depth"], c["gamma"], c["w"], c["alpha"], c["iters"], c["decay"], c["identity"], c["cap"]]
    return c, [str(x) for x in argv]


def run_case(args):
    case, suite_dir, cfg, env = args
    os.environ.update(env)
    orig = run_beam.sabre_starts

    def patched(*a, **k):
        best, starts = orig(*a, **k)
        os.environ["QS_SABRE_BEST"] = str(best)
        return best, starts

    run_beam.sabre_starts = patched
    t0 = time.perf_counter()
    try:
        rec = run_beam.run_case((case, suite_dir, cfg))
    except Exception as e:  # noqa: BLE001
        rec = {"id": case["id"], "error": repr(e)[:300]}
    rec["t_total"] = round(time.perf_counter() - t0, 2)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--configs", required=True)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--cap", type=float, default=0.0,
                    help="SWAP cap for all configurations = cap x fewest SWAPs of quspect SABRE "
                         "(0: per configuration; used for the stress set)")
    a = ap.parse_args()
    suite = run_beam.simpletes_paths.benchmarks_dir() / "sabre_suite.json" if a.suite == "72" else Path(a.suite)
    cases = json.loads(suite.read_text())["cases"]
    for rel in sorted({c["topology_path"] for c in cases}):  # fail early if the SimpleTES checkout is missing
        run_beam.simpletes_paths.load_topology(suite.parent, rel)
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    router = str(HERE / "beam_ablate_route.py")
    for name in a.configs.split(","):
        out = out_dir / f"{name}_{a.tag}.json"
        if out.exists():
            continue
        c, argv = cfg_of(name)
        if a.cap > 0 and not c["cap"]:
            c["cap"] = a.cap
            argv[-1] = str(a.cap)
        cfg = {"dump": "", "starts": 4, "trials": 20, "argv": argv, "router": router}
        t0 = time.time()
        recs = []
        # largest instances first, so that the workers do not idle at the end
        order = sorted(cases, key=lambda x: -(suite.parent / x["qasm3_path"]).stat().st_size)
        with ProcessPoolExecutor(a.jobs) as ex:
            for r in ex.map(run_case, [(x, str(suite.parent), cfg, c["env"]) for x in order]):
                recs.append(r)
        out.write_text(json.dumps({"config": name, "params": {k: v for k, v in c.items()}, "argv": argv,
                                   "wall": round(time.time() - t0, 1), "cases": recs}, indent=1))
        bad = sum(1 for r in recs if not r.get("valid"))
        print(f"{name} {a.tag}: wall {time.time() - t0:.0f}s, swaps "
              f"{sum(r.get('final_swaps', 0) for r in recs if r.get('valid'))}, invalid {bad}", flush=True)


if __name__ == "__main__":
    main()
