"""List every backend visible on the provider's cloud service and write them to ``hardware/devices.json``.

Usage (from the package root; the API key is read from the environment variable ``HW_API_KEY``; the
output path can be changed with ``HW_DEVICES_JSON``)::

    PYTHONPATH=<quspect checkout>:. python -m hardware.list_devices
"""

from __future__ import annotations

import datetime as dt
import json

from hardware.lqenv import DEVICES_JSON, provider


def main() -> None:
    p = provider()
    raw = p.list_backends()
    out = []
    for b in raw:
        b = dict(b)
        topo = b.get("topology") or {}
        props = b.get("properties") or {}
        edges = topo.get("coupling_map") or []
        summary = {
            "num_qubits": b.get("qubits"),
            "num_edges": len(edges),
            "status": b.get("status"),
            "native_gates_reported": b.get("native_gates"),
            "native_gates_sdk": "cz (the only native two-qubit gate) + single-qubit gates su2 / rz / x,y half "
            "rotations; cx, h, u etc. are decomposed locally by the provider SDK",
            "queue": {
                k: b.get(k)
                for k in (
                    "qpu_idle_eta_seconds",
                    "qpu_expected_idle_at",
                    "batch_running",
                    "exclusive_now",
                    "local_locked",
                    "health_fail_count",
                    "last_health_check_at",
                )
            },
        }
        cz = [c.get("cz_fidelity") for c in props.get("coupler_metrics", []) if c.get("cz_fidelity")]
        qm = props.get("qubit_metrics", [])
        if cz:
            summary["cz_fidelity_mean"] = sum(cz) / len(cz)
            summary["cz_fidelity_min"] = min(cz)
        if qm:
            for key in ("t1", "t2", "measure_f0", "measure_f1", "xeb_fidelity"):
                vals = [q[key] for q in qm if isinstance(q.get(key), (int, float))]
                if vals:
                    summary[f"{key}_mean"] = sum(vals) / len(vals)
        b["summary"] = summary
        out.append(b)
    doc = {
        "queried_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "backends": out,
    }
    DEVICES_JSON.parent.mkdir(parents=True, exist_ok=True)
    DEVICES_JSON.write_text(json.dumps(doc, indent=1, ensure_ascii=False, default=str))
    for b in out:
        s = b["summary"]
        print(
            f"{b['name']:24s} {b.get('chip_architecture')!s:10s} n={s['num_qubits']:>3} "
            f"edges={s['num_edges']:>3} status={s['status']} "
            f"cz={s.get('cz_fidelity_mean', float('nan')):.4f} "
            f"T1={s.get('t1_mean', float('nan')):.1f}us T2={s.get('t2_mean', float('nan')):.1f}us "
            f"idle_eta={s['queue']['qpu_idle_eta_seconds']}"
        )


if __name__ == "__main__":
    main()
