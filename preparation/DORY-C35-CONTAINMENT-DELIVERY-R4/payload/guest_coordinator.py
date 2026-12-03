#!/usr/bin/env python3
"""Bounded guest coordinator for ContainmentR2 (C35 delivery R4 — fail-closed).

Lifecycle (requires DORY_C35_LIVE_APPLY=1):
  preflight → validate → apply → accept → export
  → rollback → baseline verify → final export (post-rollback artifact names)

Fail-closed rules:
  - export phases require verified=True; never final_rc=0 on evidence fail
  - SIGINT/SIGTERM across full lifecycle with deterministic recovery
  - exclusive lifecycle lock (concurrency ownership)
  - no recovery mutation after preflight refusal
  - recovery failure → link-down + firewall retention ONLY when both verified live
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from containment_r2 import (  # noqa: E402
    ADDRESS,
    Refuse,
    ContainmentR2,
    VOLATILE_EVIDENCE,
    verify_r2_payload,
)

try:
    import fcntl
except ImportError:
    fcntl = None  # type: ignore[assignment]

try:
    import msvcrt
except ImportError:
    msvcrt = None  # type: ignore[assignment]

MANIFEST_PIN = "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"
LIVE_AUTH_ENV = "DORY_C35_LIVE_APPLY"
QUALIFICATION_NOTE = "MOCKED_OR_LIVE_GUEST_COORDINATOR"
LIFECYCLE_LOCK = Path("/run/lock/dory-c35-lifecycle.lock")
POST_ROLLBACK_EVIDENCE = (
    "preflight.json",
    "validate.json",
    "journal.json",
    "before.nft",
    "before-addresses",
    "before-routes4",
    "before-routes6",
    "squid.conf.before-rollback",
)
_POST_APPLY_PHASES = {
    "apply",
    "accept",
    "export_after_accept",
    "rollback",
    "baseline_verify",
    "export_final",
}


class LifecycleInterrupted(Exception):
    """Deterministic interrupt during coordinator lifecycle."""

    def __init__(self, signum: int) -> None:
        super().__init__(f"Interrupted by signal {signum}")
        self.signum = signum


def _live_authorized() -> bool:
    return os.environ.get(LIVE_AUTH_ENV, "").strip() == "1"


def _emit(obj: Any) -> None:
    print(json.dumps(obj, indent=2, sort_keys=True, default=str), flush=True)


_DELIVERY_REQUIRED = {
    "90-dory-c3.yaml",
    "c3.py",
    "c3_accept.py",
    "containment_r2.py",
    "DORY-Pilot-Gateway.nft",
    "DORY-Pilot-Gateway.squid.conf",
    "guest_coordinator.py",
    "SHA256SUMS",
}


def verify_delivery_manifest(payload_dir: Path) -> dict[str, str]:
    """Full delivery-manifest SHA-256 pin + exact membership before staged exec."""
    delivery = payload_dir / "DELIVERY.SHA256SUMS"
    if not delivery.is_file() or delivery.is_symlink():
        raise Refuse("DELIVERY.SHA256SUMS missing or unsafe")
    expected: dict[str, str] = {}
    for line in delivery.read_text(encoding="ascii").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, sep, name = line.partition("  ")
        if not sep or not name or name in expected:
            raise Refuse(f"Invalid DELIVERY.SHA256SUMS line: {line}")
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
            raise Refuse(f"Invalid digest in DELIVERY.SHA256SUMS for {name}")
        expected[name] = digest.lower()
    if set(expected) != _DELIVERY_REQUIRED:
        raise Refuse(
            f"DELIVERY.SHA256SUMS membership mismatch got={sorted(expected)} "
            f"expected={sorted(_DELIVERY_REQUIRED)}"
        )
    for name, digest in expected.items():
        path = payload_dir / name
        if not path.is_file() or path.is_symlink():
            raise Refuse(f"Delivery pin member missing: {name}")
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != digest:
            raise Refuse(f"Delivery pin mismatch for {name}")
    verify_r2_payload(payload_dir, MANIFEST_PIN)
    return expected


def build_controller(payload_dir: Path | None = None, **kwargs: Any) -> ContainmentR2:
    return ContainmentR2(payload_dir=payload_dir or ROOT, **kwargs)


def _lifecycle_lock(lock_path: Path):
    """Exclusive non-blocking lifecycle ownership."""

    class _Lock:
        def __enter__(self_inner) -> None:
            lock_path.parent.mkdir(parents=True, exist_ok=True)
            if lock_path.is_symlink():
                raise Refuse(f"Refusing symlink lifecycle lock: {lock_path}")
            self_inner.fh = lock_path.open("a+b")
            self_inner.locked = False
            if fcntl is not None:
                try:
                    fcntl.flock(self_inner.fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    self_inner.locked = True
                except BlockingIOError as exc:
                    self_inner.fh.close()
                    raise Refuse("Concurrent containment lifecycle holds exclusive lock") from exc
            elif msvcrt is not None:
                try:
                    self_inner.fh.seek(0)
                    if self_inner.fh.seek(0, os.SEEK_END) == 0:
                        self_inner.fh.write(b"\0")
                        self_inner.fh.flush()
                    self_inner.fh.seek(0)
                    msvcrt.locking(self_inner.fh.fileno(), msvcrt.LK_NBLCK, 1)
                    self_inner.locked = True
                except OSError as exc:
                    self_inner.fh.close()
                    raise Refuse("Concurrent containment lifecycle holds exclusive lock") from exc
            return None

        def __exit__(self_inner, *args: Any) -> None:
            if getattr(self_inner, "locked", False):
                if fcntl is not None:
                    fcntl.flock(self_inner.fh.fileno(), fcntl.LOCK_UN)
                elif msvcrt is not None:
                    try:
                        self_inner.fh.seek(0)
                        msvcrt.locking(self_inner.fh.fileno(), msvcrt.LK_UNLCK, 1)
                    except OSError:
                        pass
            self_inner.fh.close()

    return _Lock()


def _install_signal_handlers() -> dict[int, Any]:
    prev: dict[int, Any] = {}

    def _handler(signum: int, _frame: Any) -> None:
        raise LifecycleInterrupted(signum)

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            prev[sig] = signal.signal(sig, _handler)
        except (ValueError, OSError):
            pass
    return prev


def _restore_signal_handlers(prev: dict[int, Any]) -> None:
    for sig, handler in prev.items():
        try:
            signal.signal(sig, handler)
        except (ValueError, OSError):
            pass


def _export_require_verified(
    ctrl: ContainmentR2, required: tuple[str, ...] | None = None
) -> dict[str, Any]:
    result = ctrl.export_evidence(required_artifacts=required)
    if result.get("verified") is not True:
        raise Refuse("export_evidence returned verified!=True")
    return result


def _observe_link_and_firewall(ctrl: ContainmentR2) -> dict[str, Any]:
    """Read live guest state; never invent confirmed retention."""
    observed: dict[str, Any] = {
        "link_down_confirmed": False,
        "firewall_present_confirmed": False,
        "observe_error": None,
    }
    try:
        _nic, link = ctrl.identity()
        observed["link_down_confirmed"] = "UP" not in link.get("flags", [])
        tables = ctrl.runner.run(("nft", "list", "tables"))
        rc, out, err = tables
        if rc != 0:
            observed["observe_error"] = f"nft list tables rc={rc} err={err!r}"
            return observed
        text = (out or "").strip()
        observed["firewall_present_confirmed"] = bool(text)
        observed["nft_tables"] = text
    except Exception as exc:  # noqa: BLE001
        observed["observe_error"] = f"{type(exc).__name__}: {exc}"
    return observed


def _guarded_recovery(ctrl: ContainmentR2, *, allow_mutation: bool) -> dict[str, Any]:
    if not allow_mutation:
        return {"skipped": True, "reason": "preflight_or_pre_apply_refusal_no_recovery_mutation"}
    try:
        return ctrl.reconcile_after_crash()
    except Exception as exc:  # noqa: BLE001
        hold_down_error = None
        held = None
        try:
            held = ctrl.hold_down(None)
        except Exception as exc2:  # noqa: BLE001
            hold_down_error = f"{type(exc2).__name__}: {exc2}"
        observed = _observe_link_and_firewall(ctrl)
        retained = (
            observed["link_down_confirmed"] is True
            and observed["firewall_present_confirmed"] is True
            and hold_down_error is None
        )
        return {
            "recovery_failed": True,
            # Confirmed retention ONLY when both live observations verify.
            "link_down_firewall_retained": retained,
            "link_down_confirmed": observed["link_down_confirmed"],
            "firewall_present_confirmed": observed["firewall_present_confirmed"],
            "hold_down": held,
            "reconcile_error": f"{type(exc).__name__}: {exc}",
            "hold_down_error": hold_down_error,
            "observe_error": observed.get("observe_error"),
            "nft_tables": observed.get("nft_tables"),
        }


def run_lifecycle(
    ctrl: ContainmentR2 | None = None,
    manifest_pin: str = MANIFEST_PIN,
    require_live_auth: bool = True,
    lock_path: Path | None = None,
    verify_delivery: bool = True,
    on_phase: Callable[[str, dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    pin = manifest_pin.lower().strip()
    ctrl = ctrl or build_controller()
    report: dict[str, Any] = {
        "qualification": QUALIFICATION_NOTE,
        "live_auth": _live_authorized(),
        "phases": {},
        "blocked_at": None,
        "final_rc": 0,
        "address_contract": ADDRESS,
    }

    if require_live_auth and not _live_authorized():
        report["blocked_at"] = "live_auth"
        report["final_rc"] = 10
        report["error"] = f"Mutation refused: set {LIVE_AUTH_ENV}=1 for authorized live application"
        return report

    if verify_delivery:
        try:
            report["delivery_pins"] = verify_delivery_manifest(ctrl.payload_dir)
        except Refuse as exc:
            report["blocked_at"] = "delivery_manifest"
            report["final_rc"] = 2
            report["phases"]["delivery_manifest"] = {"ok": False, "refuse": str(exc)}
            report["recovery"] = _guarded_recovery(ctrl, allow_mutation=False)
            return report

    phases: list[tuple[str, Callable[[], dict[str, Any]]]] = [
        ("preflight", lambda: ctrl.preflight(pin)),
        ("validate", lambda: ctrl.validate(pin)),
        ("apply", lambda: ctrl.apply(pin)),
        ("accept", lambda: ctrl.record_acceptance(pin)),
        ("export_after_accept", lambda: _export_require_verified(ctrl, VOLATILE_EVIDENCE)),
        ("rollback", lambda: ctrl.rollback(pin)),
        ("baseline_verify", lambda: _baseline_verify(ctrl)),
        (
            "export_final",
            lambda: _export_require_verified(ctrl, POST_ROLLBACK_EVIDENCE),
        ),
    ]

    prev_handlers = _install_signal_handlers()
    last_phase: str | None = None
    try:
        try:
            lock_cm = _lifecycle_lock(lock_path or LIFECYCLE_LOCK)
        except Refuse as exc:
            report["blocked_at"] = "lifecycle_lock"
            report["final_rc"] = 2
            report["error"] = str(exc)
            report["recovery"] = _guarded_recovery(ctrl, allow_mutation=False)
            return report
        try:
            with lock_cm:
                for name, fn in phases:
                    last_phase = name
                    try:
                        result = fn()
                        report["phases"][name] = {"ok": True, "result": result}
                        if on_phase:
                            on_phase(name, result if isinstance(result, dict) else {"value": result})
                    except LifecycleInterrupted as exc:
                        report["phases"][name] = {"ok": False, "interrupted": exc.signum}
                        report["blocked_at"] = name
                        report["final_rc"] = 130
                        report["recovery"] = _guarded_recovery(
                            ctrl,
                            allow_mutation=name in _POST_APPLY_PHASES
                            or last_phase in _POST_APPLY_PHASES,
                        )
                        return report
                    except Refuse as exc:
                        report["phases"][name] = {"ok": False, "refuse": str(exc)}
                        report["blocked_at"] = name
                        report["final_rc"] = 2
                        allow = name in _POST_APPLY_PHASES
                        if name == "preflight":
                            allow = False
                        report["recovery"] = _guarded_recovery(ctrl, allow_mutation=allow)
                        return report
                    except Exception as exc:  # noqa: BLE001
                        report["phases"][name] = {
                            "ok": False,
                            "error": f"{type(exc).__name__}: {exc}",
                        }
                        report["blocked_at"] = name
                        report["final_rc"] = 3
                        allow = name in _POST_APPLY_PHASES
                        if name == "preflight":
                            allow = False
                        report["recovery"] = _guarded_recovery(ctrl, allow_mutation=allow)
                        return report
        except Refuse as exc:
            report["blocked_at"] = "lifecycle_lock"
            report["final_rc"] = 2
            report["error"] = str(exc)
            report["recovery"] = _guarded_recovery(ctrl, allow_mutation=False)
            return report
    finally:
        _restore_signal_handlers(prev_handlers)

    for export_name in ("export_after_accept", "export_final"):
        exp = report["phases"].get(export_name, {})
        result = exp.get("result") if isinstance(exp, dict) else None
        if not isinstance(result, dict) or result.get("verified") is not True:
            report["blocked_at"] = export_name
            report["final_rc"] = 2
            report["error"] = "export verified!=True after lifecycle"
            return report

    report["final_rc"] = 0
    return report


def _baseline_verify(ctrl: ContainmentR2) -> dict[str, Any]:
    ctrl.baseline()
    return {"baseline": "ok", "isolation": "restored"}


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
        print("usage: guest_coordinator.py [lifecycle|auth-check] [manifest_pin]", file=sys.stderr)
        return 1

    report = run_lifecycle(manifest_pin=pin, require_live_auth=True)
    _emit(report)
    return int(report["final_rc"])


if __name__ == "__main__":
    raise SystemExit(main())
