"""Summary of the beam ablation: per configuration, inserted SWAPs per topology, change against `default`,
per-instance win/tie/loss and the number of failures (Tables "tab:beam-ablation" and "tab:beam-stress").

Usage: python summarize_ablation.py <result directory> <tag>   (tag = 72, 117, line or stress)
Only the topologies that occur under the tag are listed; the sum of the fewest SWAPs of quspect SABRE
(sabre_swaps) is printed as a reference. Failed instances (stalled / over the SWAP cap / replay check
failed) are excluded from the sums; delta and W/T/L compare only instances that both sides routed.
Writes <result directory>/summary_<tag>.json.
"""
import json
import sys
from pathlib import Path

ORDER = ["default", "w1", "w8", "w32", "nodedup", "novalve", "noiter", "ident", "ident_noiter",
         "nodecay", "novalve_nodecay", "nodedup_nodecay", "nolook", "roll_w8", "qiu"]
TOPO = {"q20": "Q20", "willow": "Willow", "heron_fez": "Heron", "line20": "Line-20", "line32": "Line-32", "line50": "Line-50"}


def load(d, name, tag):
    f = Path(d) / f"{name}_{tag}.json"
    if not f.exists():
        return None
    return {c["id"]: c for c in json.loads(f.read_text())["cases"]}


def topo(cid):
    return next((k for k in TOPO if cid.endswith("_" + k)), "other")


def main():
    d, tag = sys.argv[1], sys.argv[2]
    base = load(d, "default", tag)
    out = {}
    cols = [t for t in TOPO if any(topo(i) == t for i in base)]
    sabre = {t: sum(c.get("sabre_swaps", 0) for i, c in base.items() if topo(i) == t) for t in cols}
    print(f"quspect SABRE, fewest SWAPs: total {sum(sabre.values()):,} ("
          + ", ".join(f"{TOPO[t]} {sabre[t]:,}" for t in cols) + ")")
    print("| config | " + " | ".join(TOPO[t] for t in cols) + " | total | Δ vs default | W/T/L vs default | failed | beam time (s) |")
    print("|---|" + "---:|" * len(cols) + "---:|---:|---|---:|---:|")
    for name in ORDER:
        r = load(d, name, tag)
        if r is None:
            continue
        ok = {i: c for i, c in r.items() if c.get("valid") and c.get("final_swaps", -1) >= 0}
        fails = [i for i in r if i not in ok]
        stuck = sum(1 for i in fails if r[i].get("final_swaps") == -2)
        per = {t: 0 for t in [*TOPO, "other"]}
        for i, c in ok.items():
            per[topo(i)] += c["final_swaps"]
        tot = sum(per.values())
        both = [i for i in ok if i in base and base[i].get("valid")]
        a = sum(ok[i]["final_swaps"] for i in both)
        b = sum(base[i]["final_swaps"] for i in both)
        w = sum(ok[i]["final_swaps"] < base[i]["final_swaps"] for i in both)
        l = sum(ok[i]["final_swaps"] > base[i]["final_swaps"] for i in both)
        t_beam = sum(c.get("t_beam", 0) for c in r.values())
        fs = f"{len(fails)}" + (f" ({stuck} stuck)" if stuck else "")
        print(f"| {name} | " + " | ".join(f"{per[t]:,}" for t in cols) + f" | {tot:,} | "
              f"{100 * (a / b - 1):+.1f}% | {w}/{len(both) - w - l}/{l} | {fs} | {t_beam:.0f} |")
        out[name] = dict(per=per, total=tot, delta=a / b - 1, wtl=[w, len(both) - w - l, l],
                         failed=len(fails), stuck=stuck, failed_ids=fails, t_beam=t_beam)
    Path(d, f"summary_{tag}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
