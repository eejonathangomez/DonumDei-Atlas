"""C35-R4 Phase 0 Atlas findings tests (MOCKED). Live Ubuntu NOT run."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

R4 = Path(__file__).resolve().parent
PAYLOAD = R4 / "payload"
sys.path.insert(0, str(R4.parent / "DORY-C35-CONTAINMENT-R2"))
sys.path.insert(0, str(PAYLOAD))

from containment_r2 import ContainmentR2, Refuse, load_r2_accept_contract  # noqa: E402
import guest_coordinator as coord  # noqa: E402
from test_containment_r2 import FakeGatewayRunner  # noqa: E402

QUALIFICATION = "MOCKED_HOST"


class Phase0R4Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.expected, _ = load_r2_accept_contract(PAYLOAD)
        self.manifest_pin = hashlib.sha256((PAYLOAD / "SHA256SUMS").read_bytes()).hexdigest()

    def tearDown(self) -> None:
        self.tmp.cleanup()
        os.environ.pop("DORY_C35_LIVE_APPLY", None)

    def _ctrl(self, runner: FakeGatewayRunner | None = None) -> ContainmentR2:
        runner = runner or FakeGatewayRunner(self.expected)
        state = self.root / f"state-{id(runner)}"
        lock = self.root / f"lock-{id(runner)}"
        net = self.root / f"net-{id(runner)}"
        net.mkdir(parents=True, exist_ok=True)
        return ContainmentR2(
            payload_dir=PAYLOAD,
            state_dir=state,
            lock_path=lock,
            runner=runner,
            boot_id_provider=lambda: "boot-r4-1",
            euid_provider=lambda: 0,
            sys_vendor_provider=lambda: "Microsoft Corporation",
            policy_rc_provider=lambda: (False, True, (0, 0, 0o755), b"#!/bin/sh\nexit 101\n"),
            squid_conf_provider=lambda: b"http_port 127.0.0.1:3128\n",
            transfer_dev_provider=lambda: "/dev/sdb",
            dir_security_provider=lambda p: (0, 0, stat.S_IFDIR | 0o700),
            posix_security_enforced=False,
            netplan_dirs_root=net,
        )

    def test_01_reviewed_delivery_pin_present_in_wrapper(self) -> None:
        text = (PAYLOAD / "RUN.SH").read_text(encoding="utf-8")
        m = re.search(r'^REVIEWED_DELIVERY_PIN="([0-9a-f]{64})"$', text, re.M)
        self.assertIsNotNone(m)
        pin = m.group(1)
        self.assertNotEqual(pin, "0" * 64)
        actual = hashlib.sha256((PAYLOAD / "DELIVERY.SHA256SUMS").read_bytes()).hexdigest()
        self.assertEqual(pin, actual)

    def test_02_reviewed_wrapper_body_pin_stable(self) -> None:
        text = (PAYLOAD / "RUN.SH").read_text(encoding="utf-8")
        m = re.search(r'^REVIEWED_WRAPPER_BODY_PIN="([0-9a-f]{64})"$', text, re.M)
        self.assertIsNotNone(m)
        pin = m.group(1)
        blanked = re.sub(
            r'^(REVIEWED_WRAPPER_BODY_PIN=")[^"]*(")$',
            r"\1\2",
            text,
            flags=re.M,
        )
        body = hashlib.sha256(blanked.encode("utf-8")).hexdigest()
        self.assertEqual(pin, body)
        wrap = (PAYLOAD / "WRAPPER.SHA256").read_text(encoding="ascii").strip().lower()
        self.assertEqual(wrap, hashlib.sha256((PAYLOAD / "RUN.SH").read_bytes()).hexdigest())

    def test_03_recovery_fail_unverified_hold_down_not_retained(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        ctrl = self._ctrl()
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)
        assert isinstance(ctrl.runner, FakeGatewayRunner)
        ctrl.runner.firewall_present = True
        # hold_down fails → must NOT claim confirmed retention
        with patch.object(ctrl, "reconcile_after_crash", side_effect=RuntimeError("boom")):
            with patch.object(ctrl, "hold_down", side_effect=RuntimeError("hold fail")):
                rec = coord._guarded_recovery(ctrl, allow_mutation=True)
        self.assertTrue(rec["recovery_failed"])
        self.assertIs(rec["link_down_firewall_retained"], False)
        self.assertIsNotNone(rec.get("hold_down_error"))

    def test_04_recovery_fail_claims_retention_only_when_both_verified(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        ctrl = self._ctrl()
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)
        assert isinstance(ctrl.runner, FakeGatewayRunner)
        ctrl.runner.firewall_present = True
        with patch.object(ctrl, "reconcile_after_crash", side_effect=RuntimeError("boom")):
            rec = coord._guarded_recovery(ctrl, allow_mutation=True)
        self.assertTrue(rec["recovery_failed"])
        # FakeGatewayRunner hold_down via identity should bring link down; firewall still present
        self.assertIs(rec["link_down_firewall_retained"], True)
        self.assertIs(rec["link_down_confirmed"], True)
        self.assertIs(rec["firewall_present_confirmed"], True)

    def test_05_recovery_fail_link_still_up_not_retained(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        ctrl = self._ctrl()
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)
        assert isinstance(ctrl.runner, FakeGatewayRunner)
        ctrl.runner.firewall_present = True
        ctrl.runner.sticky_link_up_after_down = True
        with patch.object(ctrl, "reconcile_after_crash", side_effect=RuntimeError("boom")):
            rec = coord._guarded_recovery(ctrl, allow_mutation=True)
        self.assertTrue(rec["recovery_failed"])
        self.assertIs(rec["link_down_firewall_retained"], False)
        self.assertIs(rec["link_down_confirmed"], False)

    def test_06_interrupt_recovery_never_final_rc_zero(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        runner = FakeGatewayRunner(self.expected, interrupt_on_cmd=("nft", "-f"))
        report = coord.run_lifecycle(
            ctrl=self._ctrl(runner),
            require_live_auth=True,
            lock_path=self.root / "life-int.lock",
        )
        self.assertNotEqual(report["final_rc"], 0)
        self.assertEqual(report["blocked_at"], "apply")
        # Interrupted apply may retain firewall; must not PASS lifecycle
        self.assertNotEqual(report.get("final_rc"), 0)

    def test_07_lifecycle_success_still_mocked(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        report = coord.run_lifecycle(
            ctrl=self._ctrl(),
            require_live_auth=True,
            lock_path=self.root / "life-ok.lock",
        )
        self.assertEqual(report["final_rc"], 0, msg=json.dumps(report)[:2000])

    def test_08_priors_preserved(self) -> None:
        r1 = R4.parent / "DORY-C35-CONTAINMENT-DELIVERY-R1" / "DORY-C35-R1-CONTAINMENT-DELIVERY.iso"
        r2 = R4.parent / "DORY-C35-CONTAINMENT-DELIVERY-R2" / "DORY-C35-R2-CONTAINMENT-DELIVERY.iso"
        r3 = R4.parent / "DORY-C35-CONTAINMENT-DELIVERY-R3" / "DORY-C35-R3-CONTAINMENT-DELIVERY.iso"
        self.assertEqual(
            hashlib.sha256(r1.read_bytes()).hexdigest(),
            "c98f08b40af722acd14cc0baa05da22646189a7a876b772e25cc265865c324e1",
        )
        self.assertEqual(
            hashlib.sha256(r2.read_bytes()).hexdigest(),
            "202315576dff0d5b2192d56b4aa29ab3a984b4a267f71842869187277c9f37ca",
        )
        self.assertEqual(
            hashlib.sha256(r3.read_bytes()).hexdigest(),
            "f81078d5b21552935e4b4a778e852225899eeaa9b4897d66528d7325d899564a",
        )


if __name__ == "__main__":
    print(f"QUALIFICATION_MODE={QUALIFICATION}", flush=True)
    unittest.main(verbosity=2)
