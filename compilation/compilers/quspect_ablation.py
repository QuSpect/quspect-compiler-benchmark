"""Ablation configurations of quspect O3: sets ``QUSPECT_ABLATE`` during compilation to disable components.

Wraps the quspect adapter and is only meaningful for the ablation builds of quspect (source
trees of the previous and of the final version with ablation switches; the switches are
defined in ``quspect/_ablation.py`` of those trees). Compiler labels:
``quspect_O3_no_<component>`` (single-component ablation), ``quspect_O3_grp_<name>`` (group
ablation / contribution ladder on the previous version, disabling all components in
``ABLATION_GROUPS[name]`` at once) and ``quspect_O3_grp_final_<name>`` (the same on the final
version, with ``ABLATION_GROUPS_FINAL[name]``).
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from compilation.compilers.quspect_compiler import QuspectTranspileCompiler

if TYPE_CHECKING:
    from compilation.compilers.base import CompileResult
    from compilation.topologies import Topology

ABLATION_COMPONENTS = (
    "vf2",
    "qap",
    "mirror",
    "comm",
    "lns",
    "kendall",
    "rollout",
    "select",
    "stab",
    "qsd",
    "phase",
    "approx",
    "orient",
    "orient_dual",
    "sched",
    # components added in the final version (ablation build of the final version)
    "pp_small",
    "pp_large",
    "pp_twolevel",
    "pp_raw",
    "pp_pre",
    "num3q",
    "numblk",
    "plain",
    "repass",
    "beam",
)


# Groups (the component groups of Section 4 of the paper)
G_ROUTE = ("vf2", "qap", "mirror", "comm", "lns", "kendall", "rollout")
G_SYNTH = ("qsd", "phase", "approx", "stab")
G_POST = ("sched", "orient")
G_SELECT = ("select",)
G_ALL_EXT = G_ROUTE + G_SYNTH + G_POST + G_SELECT
# Base switches: kak = block consolidation + KAK resynthesis; sabre2 = the routing
# enhancements of SABRE v2; gauge = single-qubit gauge minimization
NAIVE = (*G_ALL_EXT, "kak", "sabre2")


def _minus(base: tuple[str, ...], *groups: tuple[str, ...]) -> tuple[str, ...]:
    drop = {c for g in groups for c in g}
    return tuple(c for c in base if c not in drop)


ABLATION_GROUPS: dict[str, tuple[str, ...]] = {
    # group ablation (one group disabled relative to the full O3)
    "route": G_ROUTE,
    "synth": G_SYNTH,
    "post": G_POST,
    "select": G_SELECT,
    "allext": G_ALL_EXT,
    "allext_kak": (*G_ALL_EXT, "kak"),
    "allext_sabre2": (*G_ALL_EXT, "sabre2"),
    "naive": NAIVE,
    "naive_gauge": (*NAIVE, "gauge"),
    # Ladder A: base -> +KAK -> +SABRE v2 -> +synthesis -> +routing -> +selection -> +scheduling
    # (naive, allext_sabre2, allext and post are shared with the entries above)
    "ladA_synth": _minus(G_ALL_EXT, G_SYNTH),  # = routing + scheduling + selection off
    "ladA_route": _minus(G_ALL_EXT, G_SYNTH, G_ROUTE),  # = scheduling + selection off
    # Ladder B: base -> +SABRE v2 -> +KAK -> +routing -> +synthesis -> +selection -> +scheduling
    # (allext_kak is shared with the entries above; from +synthesis on it coincides with
    # ladA_route of ladder A)
    "ladB_route": _minus(G_ALL_EXT, G_ROUTE),  # = synthesis + scheduling + selection off
    # Ladder C: ... +SABRE v2 -> +selection -> +routing -> +synthesis -> +scheduling
    "ladC_select": _minus(G_ALL_EXT, G_SELECT),  # = routing + synthesis + scheduling off
    "ladC_route": _minus(G_ALL_EXT, G_SELECT, G_ROUTE),  # = synthesis + scheduling off
}


# Final version (its ablation build): groups of the new components and two ladders.
# Compiler labels quspect_O3_grp_final_<name>
G_PP = ("pp_small", "pp_large", "pp_twolevel", "pp_raw", "pp_pre")
G_NUM = ("num3q", "numblk")
G_CAND_FINAL = ("plain", "beam")
G_FINAL = (*G_PP, *G_NUM, *G_CAND_FINAL, "repass")
G_ALL_FINAL = G_ALL_EXT + G_FINAL
NAIVE_FINAL = (*G_ALL_FINAL, "kak", "sabre2")

ABLATION_GROUPS_FINAL: dict[str, tuple[str, ...]] = {
    # group ablation (one group disabled relative to the full O3)
    "final": G_FINAL,
    "pp": G_PP,
    "num": G_NUM,
    "cand": G_CAND_FINAL,
    "route": G_ROUTE,
    "synth": G_SYNTH,
    # base (the four groups of the previous version and all final-version components off)
    "allext": G_ALL_FINAL,
    "allext_sabre2": (*G_ALL_FINAL, "sabre2"),
    "naive": NAIVE_FINAL,
    # Ladder A: naive -> +KAK -> +SABRE v2 -> +synthesis -> +routing -> +selection
    # -> +final-version components -> +scheduling
    "ladA_synth": _minus(G_ALL_FINAL, G_SYNTH),
    "ladA_route": _minus(G_ALL_FINAL, G_SYNTH, G_ROUTE),
    "ladA_select": (*G_POST, *G_FINAL),
    # Ladder B: ... +SABRE v2 -> +final-version components -> +synthesis -> +routing
    # -> +selection -> +scheduling
    "ladB_final": G_ALL_EXT,
    "ladB_synth": _minus(G_ALL_EXT, G_SYNTH),
    "ladB_route": (*G_POST, *G_SELECT),
}


class QuspectAblationCompiler:
    def __init__(
        self,
        component: str,
        level: int = 3,
        components: tuple[str, ...] | None = None,
    ) -> None:
        self.component = component
        self.components = (component,) if components is None else components
        self.inner = QuspectTranspileCompiler(level)
        self.name = (
            f"quspect_O{level}_no_{component}"
            if components is None
            else f"quspect_O{level}_grp_{component}"
        )

    def compile(self, qasm: str, topology: Topology, seed: int) -> CompileResult:
        from quspect._ablation import COMPONENTS  # the tree under test must have the ablation switches

        missing = set(self.components) - COMPONENTS
        if missing:
            raise ValueError(f"the quspect under test has no ablation switch {sorted(missing)}")
        old = os.environ.get("QUSPECT_ABLATE")
        os.environ["QUSPECT_ABLATE"] = ",".join(self.components)
        try:
            return self.inner.compile(qasm, topology, seed)
        finally:
            if old is None:
                del os.environ["QUSPECT_ABLATE"]
            else:
                os.environ["QUSPECT_ABLATE"] = old
