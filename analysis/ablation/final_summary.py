"""Summary of the ablation of the final compiler (quspect be4ecda with ablation switches).

Each suite has up to two result directories, both run with seed 0 only: one with the baseline, the
leave-one-out configurations of the components added in the final version and the group / ladder
configurations (``new``), and one with the baseline and the leave-one-out configurations of the earlier
components (``earlier``). The leave-one-out tables use ``summarize.summarize`` (ratios to the baseline of
the same job); groups and ladders use ``ladder.summarize(final=True)`` (ratios to seed 0 of Qiskit O3 on
the common case set). The baseline of every job is also compared row by row (n_2q / depth / n_1q) with an
existing result of the unmodified final compiler, to confirm that the baseline is the evaluated version.

Usage (from the repository root)::

    python -m analysis.ablation.final_summary            # writes analysis/ablation/final_summary.{md,json}
    python -m analysis.ablation.final_summary --tables   # writes analysis/ablation/final_tables.md
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import pandas as pd

from analysis.ablation import ladder, summarize

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "compilation" / "results"
OUT = Path(__file__).resolve().parent

# suite -> tag of the ``new`` directory, tag of the ``earlier`` directory, directory with the Qiskit O3
# reference, directory with the unmodified final compiler
SUITES: dict[str, dict[str, str | None]] = {
    "Std-42 CZ": {
        "new": "final-ablation-qasm-cz",
        "earlier": "final-ablation-old-qasm-cz",
        "qiskit": "20261029-231157_previous-std-cz",
        "ref": "20261108-002244_devcheck-std-cz",
    },
    "Synthetic": {
        "new": "final-ablation-full",
        "earlier": "final-ablation-old-full",
        "qiskit": "20261029-232736_previous-full",
        "ref": "20261108-003536_devcheck-full",
    },
    "Large-20": {
        "new": "final-ablation-large",
        "earlier": None,
        "qiskit": "20261029-234009_previous-large",
        "ref": "20261108-004755_devcheck-large",
    },
    "arXiv": {
        "new": "final-ablation-arxiv",
        "earlier": "final-ablation-old-arxiv",
        "qiskit": "20261030-013909_previous-arxiv-cz",
        "ref": "20261108-014003_final-arxiv-cz",
    },
    "devset": {
        "new": "final-ablation-devset",
        "earlier": None,
        "qiskit": "20261107-155259_devset-previous",
        "ref": "20261108-002246_devset-stacked-c",
    },
}


def _find(tag: str | None) -> Path | None:
    if tag is None:
        return None
    hits = sorted(p for p in RES.glob(f"*_{tag}") if (p / "results.csv").exists())
    return hits[-1] if hits else None


def _find_ref(name: str | None) -> Path | None:
    if name is None:
        return None
    p = RES / name
    return p if (p / "results.csv").exists() else None


def _baseline_check(run: Path, ref: Path | None) -> dict[str, Any]:
    if ref is None:
        return {}
    a = pd.read_csv(run / "results.csv")
    b = pd.read_csv(ref / "results.csv")
    key = ["circuit", "topology", "seed"]
    a = a[a["compiler"] == "quspect_O3"].set_index(key)
    b = b[b["compiler"] == "quspect_O3"].set_index(key)
    common = a.index.intersection(b.index)
    cols = ["n_2q", "depth", "n_1q"]
    diff = (a.loc[common, cols] != b.loc[common, cols]).any(axis=1)
    return {"ref": ref.name, "rows": len(common), "differ": int(diff.sum())}


def _nan(x: Any) -> Any:
    if isinstance(x, float) and math.isnan(x):
        return None
    return str(x)


def main() -> None:
    out: dict[str, Any] = {}
    md: list[str] = ["# Ablation of the final compiler: summary (generated)", ""]
    for suite, cfg in SUITES.items():
        new, earlier = _find(cfg["new"]), _find(cfg["earlier"])
        if new is None:
            md += [f"## {suite}: result directory missing", ""]
            continue
        rec: dict[str, Any] = {"new": new.name, "earlier": earlier.name if earlier else None}
        qk = RES / str(cfg["qiskit"])
        rec["baseline_check"] = [
            _baseline_check(d, _find_ref(cfg["ref"])) for d in (new, earlier) if d is not None
        ]
        single = summarize.summarize(new, qk)
        if earlier is not None:
            s2 = summarize.summarize(earlier, qk)
            single["configs"].update(s2["configs"])
        rec["single"] = single
        rec["ladder"] = ladder.summarize(new, qk, final=True, qiskit_seeds="0")
        out[suite] = rec
        md += [
            f"## {suite}",
            "",
            f"Directories: `{new.name}`" + (f", `{earlier.name}`" if earlier else ""),
            "",
        ]
        md += [f"Baseline check: {json.dumps(rec['baseline_check'])}", ""]
        md += [summarize.markdown(single), "", ladder.markdown(rec["ladder"]), ""]
    (OUT / "final_summary.json").write_text(json.dumps(out, indent=1, default=_nan) + "\n")
    (OUT / "final_summary.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


# ---------------------------------------------------------------------------
# Combined tables with the suites as columns (source of the paper table "ablation of the final compiler")


ORDER_NEW = ["pp_small", "pp_large", "pp_twolevel", "pp_raw", "pp_pre", "num3q", "numblk",
             "plain", "repass", "beam"]
ORDER_EARLIER = ["vf2", "qap", "mirror", "comm", "lns", "kendall", "rollout", "select", "qsd",
                 "phase", "approx", "stab"]
GROUPS = ["final", "pp", "num", "cand", "route", "synth", "post", "allext", "naive"]


def tables() -> str:
    data = json.loads((OUT / "final_summary.json").read_text())
    suites = list(data)
    out: list[str] = []
    for metric, title in (("n_2q", "two-qubit count"), ("depth", "depth")):
        out += [f"#### Leave-one-out ablation, {title} (geometric mean of without / full O3; "
                "in parentheses better/same/worse)", "",
                "| removed | " + " | ".join(suites) + " |", "|---" * (len(suites) + 1) + "|"]
        for name in ORDER_NEW + ORDER_EARLIER:
            cells = []
            for s in suites:
                c = data[s]["single"]["configs"].get(name)
                cells.append("–" if c is None else
                             f"{c[metric]['ratio']:.3f} ({c[metric]['better']}/{c[metric]['same']}/{c[metric]['worse']})")
            out.append(f"| {name} | " + " | ".join(cells) + " |")
        out.append("")
    out += ["#### Grouped ablation (two-qubit / depth ratio to full O3; common case set)", "",
            "| configuration | " + " | ".join(suites) + " |", "|---" * (len(suites) + 1) + "|"]
    for g in GROUPS:
        cells = []
        for s in suites:
            c = data[s]["ladder"]["configs"].get(g)
            cells.append("–" if c is None else f"{c['n_2q']['vs_base']:.3f} / {c['depth']['vs_base']:.3f}")
        out.append(f"| {g} | " + " | ".join(cells) + " |")
    out.append("")
    for lname in ladder.LADDERS_FINAL:
        out += [f"#### Ladder {lname} (configuration / Qiskit O3: two-qubit count · depth)", "",
                "| step | " + " | ".join(suites) + " |", "|---" * (len(suites) + 1) + "|"]
        steps = None
        for s in suites:
            rows = data[s]["ladder"]["ladders"].get(lname)
            if rows:
                steps = [r["step"] for r in rows if r["metric"] == "n_2q"]
        for i, step in enumerate(steps or []):
            cells = []
            for s in suites:
                rows = data[s]["ladder"]["ladders"].get(lname)
                if not rows:
                    cells.append("–")
                    continue
                two = [r for r in rows if r["metric"] == "n_2q"][i]
                dep = [r for r in rows if r["metric"] == "depth"][i]
                cells.append(f"{two['vs_qiskit']:.3f} · {dep['vs_qiskit']:.3f}")
            out.append(f"| {step} | " + " | ".join(cells) + " |")
        out.append("")
    text = "\n".join(out)
    (OUT / "final_tables.md").write_text(text + "\n")
    return text


if __name__ == "__main__":
    if "--tables" in sys.argv:
        print(tables())
    else:
        main()
