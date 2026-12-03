#!/usr/bin/env python3
"""Bounded guest coordinator for ContainmentR2 (C35 delivery R2).

One Founder-authorized lifecycle (requires DORY_C35_LIVE_APPLY=1 for mutation):
  preflight → validate → apply → accept → export
  → rollback → verify isolation/baseline → final export

Failures block the next phase and attempt guarded reconcile/hold-down recovery.
Does not weaken credentials, open uplink, or mutate approved R2 payload bytes.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from containment_r2 import ContainmentR2, Refuse  # noqa: E402

MANIFEST_PIN = "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"
LIVE_AUTH_ENV = "DORY_C35_LIVE_APPLY"
QUALIFICATION_NOTE = "MOCKED_OR_LIVE_GUEST_COORDINATOR"


def _live_authorized() -> bool:
    return os.environ.get(LIVE_AUTH_ENV, "").strip() == "1"


def _emit(obj: Any) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True, default=str), flush=True)


def build_controller(payload_dir: Path | None = None, **kwargs: Any) -> ContainmentR2:
    return ContainmentR2(payload_dir=payload_dir or ROOT, **kwargs)


def run_lifecycle(
    ctrl: ContainmentR2 | None = None,
    manifest_pin: str = MANIFEST_PIN,
    require_live_auth: bool = True,
    on_phase: Callable[[str, dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Execute the bounded C.3.5 delivery lifecycle.

    If require_live_auth and DORY_C35_LIVE_APPLY!=1: refuse before any mutation
    (still allows dry inventory of auth state for readiness checks).
    """
    pin = manifest_pin.lower().strip()
    ctrl = ctrl or build_controller()
    report: dict[str, Any] = {
        "qualification": QUALIFICATION_NOTE,
        "live_auth": _live_authorized(),
        "phases": {},
        "blocked_at": None,
        "final_rc": 0,
    }

    if require_live_auth and not _live_authorized():
        report["blocked_at"] = "live_auth"
        report["final_rc"] = 10
        report["error"] = f"Mutation refused: set {LIVE_AUTH_ENV}=1 for authorized live application"
        return report

    phases: list[tuple[str, Callable[[], dict[str, Any]]]] = [
        ("preflight", lambda: ctrl.preflight(pin)),
        ("validate", lambda: ctrl.validate(pin)),
        ("apply", lambda: ctrl.apply(pin)),
        ("accept", lambda: ctrl.record_acceptance(pin)),
        ("export_after_accept", lambda: ctrl.export_evidence()),
        ("rollback", lambda: ctrl.rollback(pin)),
        ("baseline_verify", lambda: _baseline_verify(ctrl)),
        ("export_final", lambda: ctrl.export_evidence()),
    ]

    for name, fn in phases:
        try:
            result = fn()
            report["phases"][name] = {"ok": True, "result": result}
            if on_phase:
                on_phase(name, result if isinstance(result, dict) else {"value": result})
        except Refuse as exc:
            report["phases"][name] = {"ok": False, "refuse": str(exc)}
            report["blocked_at"] = name
            report["final_rc"] = 2
            report["recovery"] = _guarded_recovery(ctrl)
            return report
        except Exception as exc:  # noqa: BLE001
            report["phases"][name] = {
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
            }
            report["blocked_at"] = name
            report["final_rc"] = 3
            report["recovery"] = _guarded_recovery(ctrl)
            return report

    report["final_rc"] = 0
    return report


def _baseline_verify(ctrl: ContainmentR2) -> dict[str, Any]:
    """Confirm isolation/baseline after rollback (eth0 down, no nft, protection)."""
    ctrl.baseline()
    return {"baseline": "ok", "isolation": "restored"}


def _guarded_recovery(ctrl: ContainmentR2) -> dict[str, Any]:
    try:
        return ctrl.reconcile_after_crash()
    except Exception as exc:  # noqa: BLE001
        try:
            held = ctrl.hold_down(None)
            return {"hold_down": held, "reconcile_error": f"{type(exc).__name__}: {exc}"}
        except Exception as exc2:  # noqa: BLE001
            return {
                "recovery_failed": True,
                "reconcile_error": f"{type(exc).__name__}: {exc}",
                "hold_down_error": f"{type(exc2).__name__}: {exc2}",
            }


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if os.geteuid() != 0 and os.environ.get("DORY_C35_ALLOW_NONROOT_TEST") != "1":
        print("guest_coordinator: root/sudo required", file=sys.stderr)
        return 1

    mode = argv[0] if argv else "lifecycle"
    pin = argv[1] if len(argv) > 1 else MANIFEST_PIN

    if mode == "auth-check":
        ok = _live_authorized()
        _emit({"live_auth": ok, "env": LIVE_AUTH_ENV})
        return 0 if ok else 10

    if mode != "lifecycle":
        print(f"usage: guest_coordinator.py [lifecycle|auth-check] [manifest_pin]", file=sys.stderr)
        return 1

    report = run_lifecycle(manifest_pin=pin, require_live_auth=True)
    _emit(report)
    return int(report["final_rc"])


if __name__ == "__main__":
    raise SystemExit(main())
