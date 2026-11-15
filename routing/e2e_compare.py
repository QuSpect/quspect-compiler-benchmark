"""End-to-end comparison of two quspect_O3 runs (beam candidate on / off). Every case (circuit, topology)
takes the median over seeds; the summary is per topology family and over all cases (Table "tab:beam-e2e").

Usage (cwd = package root):
  python routing/e2e_compare.py compilation/results/<on directory> compilation/results/<off directory>
"""
import math
import sys

import pandas as pd

on, off = (pd.read_csv(p + "/results.csv") for p in sys.argv[1:3])
key = ["circuit", "topology"]
ok = ("ok", "ok_unverified")
bad_on = on[~on.status.isin(ok)]
bad_off = off[~off.status.isin(ok)]
print("non-ok on:", len(bad_on), bad_on[["circuit", "topology", "status"]].values.tolist()[:10])
print("non-ok off:", len(bad_off))
m = on.merge(off, on=key + ["seed"], suffixes=("_on", "_off"))
m = m[m.status_on.isin(ok) & m.status_off.isin(ok)]
g = m.groupby(key).agg(
    on=("n_2q_on", "median"), off=("n_2q_off", "median"),
    d_on=("depth_on", "median"), d_off=("depth_off", "median"),
    t_on=("compile_seconds_on", "median"), t_off=("compile_seconds_off", "median"),
).reset_index()
g["topo"] = g.topology.str.replace(r"_\d.*", "", regex=True)


def gm(x):
    x = [v for v in x if v > 0]
    return math.exp(sum(math.log(v) for v in x) / len(x)) if x else float("nan")


rows = []
for t, d in [*g.groupby("topo"), ("ALL", g)]:
    r = (d.on / d.off).where(d.off > 0, 1.0)
    rows.append((t, len(d), gm(r), gm((d.d_on / d.d_off).where(d.d_off > 0, 1.0)),
                 int((d.on < d.off).sum()), int((d.on == d.off).sum()), int((d.on > d.off).sum()),
                 d.on.sum(), d.off.sum(), d.t_on.sum(), d.t_off.sum()))
print(f"{'topo':10} {'n':>4} {'2q on/off':>9} {'depth':>7}  W/T/L        sum2q_on  sum2q_off   t_on(s)  t_off(s)")
for t, n, r2, rd, w, ti, l, so, sf, to, tf in rows:
    print(f"{t:10} {n:4} {r2:9.4f} {rd:7.4f}  {w:3}/{ti:3}/{l:3}  {so:9.0f} {sf:9.0f} {to:9.1f} {tf:9.1f}")
worse = g[g.on > g.off]
if len(worse):
    print("worse cases:")
    print(worse[["circuit", "topology", "on", "off"]].to_string(index=False))
best = g.assign(gain=g.off - g.on).sort_values("gain", ascending=False).head(8)
print("biggest gains:")
print(best[["circuit", "topology", "on", "off", "t_on", "t_off"]].to_string(index=False))
