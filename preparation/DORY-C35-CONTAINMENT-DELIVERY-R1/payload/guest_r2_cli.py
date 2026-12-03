#!/usr/bin/env python3
"""Thin guest CLI for ContainmentR2 — minimum delivery candidate (not yet live-qualified).

Phases: preflight | validate | apply | accept | rollback | export | reconcile
Does not mutate approved R2 payload bytes. Invokes preparation ContainmentR2 only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from containment_r2 import ContainmentR2, Refuse  # noqa: E402

MANIFEST_PIN = "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"


def main() -> int:
    parser = argparse.ArgumentParser(description="DORY C.3.5 Containment R2 guest CLI (candidate)")
    parser.add_argument(
        "phase",
        choices=("preflight", "validate", "apply", "accept", "rollback", "export", "reconcile"),
    )
    parser.add_argument(
        "manifest_sha256",
        nargs="?",
        default=MANIFEST_PIN,
        help="R2 SHA256SUMS pin (default: approved manifest pin)",
    )
    args = parser.parse_args()

    if os.geteuid() != 0:
        print("guest_r2_cli: root/sudo required", file=sys.stderr)
        return 1

    ctrl = ContainmentR2(payload_dir=ROOT)
    pin = args.manifest_sha256.lower().strip()
    try:
        if args.phase == "preflight":
            result = ctrl.preflight(pin)
        elif args.phase == "validate":
            result = ctrl.validate(pin)
        elif args.phase == "apply":
            result = ctrl.apply(pin)
        elif args.phase == "accept":
            result = ctrl.record_acceptance(pin)
        elif args.phase == "rollback":
            result = ctrl.rollback(pin)
        elif args.phase == "export":
            result = ctrl.export_evidence()
        else:
            result = ctrl.reconcile_after_crash()
    except Refuse as exc:
        print(f"REFUSE: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 — fail-closed guest surface
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3

    print(json.dumps(result, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
