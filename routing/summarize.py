"""Per-device summary of inserted SWAPs: LightSABRE / SimpleTES / quspect beam, with per-instance
win/tie/loss counts (backs Table "tab:beam-routing" and the prose numbers of the routing-only comparison).

Usage (cwd = routing/):
  python summarize.py --beam results/<run>/quspect_native_117.json --stes results/<run>/simpletes_117.json
  python summarize.py --beam results/<run>/quspect_native_72.json --stes results/<run>/simpletes_72.json --light 72

LightSABRE baseline (Qiskit LightSABRE, max_iterations=4, layout_trials=20, swap_trials=20):
- 117 instances: `original_cnot_added / 3` of the suite, copied into the SimpleTES result file
  (computed by make_suite_117.py with Qiskit 2.6.1).
- 72 instances: pass `--light 72` (reads python/qiskit_lightsabre_20x20.json from the SimpleTES checkout,
  SIMPLETES_ROOT) or `--light <file>`; the value is `additional_cnot_added / 3` per instance. That file is
  not bundled. Without --light the column shows `original_cnot_added / 3` of SimpleTES's sabre_suite.json,
  which is a different, weaker baseline and NOT the one used in the paper.
"""

from __future__ import annotations

import argparse
import json


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--beam", required=True, help="output json of run_beam.py")
    ap.add_argument("--stes", required=True, help="per-instance SimpleTES result json (list `cases`)")
    ap.add_argument("--light", default="",
                    help="LightSABRE result json (with rust_results.cases), or `72` to read it from the "
                         "SimpleTES checkout; see the module docstring")
    ap.add_argument("--worst", type=int, default=0, help="list the N instances with the largest loss against SimpleTES")
    a = ap.parse_args()

    beam = {c["id"]: c for c in json.load(open(a.beam))["cases"]}
    stes = {c["id"]: c for c in json.load(open(a.stes))["cases"]}
    light_ref = {c["id"]: c["original_cnot_added"] // 3 for c in stes.values()}
    if a.light:
        light_file = a.light
        if a.light == "72":
            import simpletes_paths

            light_file = simpletes_paths.swap_reduction_dir() / "python" / "qiskit_lightsabre_20x20.json"
        lj = json.load(open(light_file))
        light_ref = {c["id"]: c["additional_cnot_added"] // 3 for c in lj.get("rust_results", lj)["cases"]}
    missing = sorted(set(stes) - set(beam))
    if missing:
        print("instances missing in the beam file:", missing)
    invalid = [i for i, c in beam.items() if not c["valid"]]
    print("invalid beam instances:", invalid)

    agg: dict[str, list] = {}
    rows = []
    for cid, s in stes.items():
        if cid not in beam:
            continue
        light = light_ref[cid]
        st = s["additional_cnot_added"] // 3
        bm = beam[cid]["final_swaps"]
        a_ = agg.setdefault(s["topology"], [0, 0, 0, [0, 0, 0], [0, 0, 0], [0, 0, 0]])
        a_[0] += light
        a_[1] += st
        a_[2] += bm
        a_[3][0 if bm < st else 1 if bm == st else 2] += 1
        a_[4][0 if bm < light else 1 if bm == light else 2] += 1
        a_[5][0 if st < light else 1 if st == light else 2] += 1
        rows.append((bm - st, cid, st, bm))

    tot = [0, 0, 0, [0, 0, 0], [0, 0, 0], [0, 0, 0]]
    print(f"{'topology':10} {'LightSABRE':>10} {'SimpleTES':>10} {'beam':>8} {'beam/STES':>9} {'beam/Light':>10} "
          f"{'STES/Light':>10}  W/T/L beam vs STES | beam vs Light | STES vs Light")
    for t, (l, s, b, wtl, wtl_l, wtl_sl) in sorted(agg.items()):
        print(f"{t:10} {l:10} {s:10} {b:8} {100 * (b / s - 1):+8.1f}% {100 * (b / l - 1):+9.1f}% "
              f"{100 * (s / l - 1):+9.1f}%  {wtl} | {wtl_l} | {wtl_sl}")
        tot[0] += l
        tot[1] += s
        tot[2] += b
        tot[3] = [x + y for x, y in zip(tot[3], wtl)]
        tot[4] = [x + y for x, y in zip(tot[4], wtl_l)]
        tot[5] = [x + y for x, y in zip(tot[5], wtl_sl)]
    l, s, b, wtl, wtl_l, wtl_sl = tot
    print(f"{'total':10} {l:10} {s:10} {b:8} {100 * (b / s - 1):+8.1f}% {100 * (b / l - 1):+9.1f}% "
          f"{100 * (s / l - 1):+9.1f}%  {wtl} | {wtl_l} | {wtl_sl}")
    print(f"SimpleTES vs LightSABRE: {100 * (s / l - 1):+.1f}%")
    t_beam = sum(c.get("t_beam", 0) + c.get("t_sabre", 0) + c.get("t", 0) for c in beam.values())
    t_stes = sum(c["time_ms"] for c in stes.values()) / 1000
    print(f"time: beam {t_beam:.0f} s, SimpleTES {t_stes:.0f} s (sum over cases)")
    for d, cid, st, bm in sorted(rows, reverse=True)[: a.worst]:
        print(f"  {cid:32} STES {st:6} beam {bm:6} diff {d:+d}")


if __name__ == "__main__":
    main()
