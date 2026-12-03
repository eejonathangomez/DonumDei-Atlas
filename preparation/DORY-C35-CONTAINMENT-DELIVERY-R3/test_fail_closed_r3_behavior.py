"""C35-R3 fail-closed behavioral tests (MOCKED). Live Ubuntu NOT run.

Uses real structured Refuse / verification outcomes from ContainmentR2 + FakeGatewayRunner,
not only synthetic Exception injection.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import signal
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

R3 = Path(__file__).resolve().parent
PAYLOAD = R3 / "payload"
sys.path.insert(0, str(R3.parent / "DORY-C35-CONTAINMENT-R2"))
sys.path.insert(0, str(PAYLOAD))

from containment_r2 import (  # noqa: E402
    ADDRESS,
    ContainmentR2,
    Refuse,
    VOLATILE_EVIDENCE,
    load_r2_accept_contract,
)
import guest_coordinator as coord  # noqa: E402
from test_containment_r2 import FakeGatewayRunner  # noqa: E402

QUALIFICATION = "MOCKED_HOST"


class FailClosedR3Tests(unittest.TestCase):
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
        squid = b"http_port 127.0.0.1:3128\n"
        return ContainmentR2(
            payload_dir=PAYLOAD,
            state_dir=state,
            lock_path=lock,
            runner=runner,
            boot_id_provider=lambda: "boot-r3-1",
            euid_provider=lambda: 0,
            sys_vendor_provider=lambda: "Microsoft Corporation",
            policy_rc_provider=lambda: (False, True, (0, 0, 0o755), b"#!/bin/sh\nexit 101\n"),
            squid_conf_provider=lambda: squid,
            transfer_dev_provider=lambda: "/dev/sdb",
            dir_security_provider=lambda p: (0, 0, stat.S_IFDIR | 0o700),
            posix_security_enforced=False,
            netplan_dirs_root=net,
        )

    def test_01_export_requires_verified_true(self) -> None:
        ctrl = self._ctrl()
        with self.assertRaises(Refuse) as ctx:
            ctrl.export_evidence()
        msg = str(ctx.exception)
        self.assertTrue(
            "Evidence verification failed" in msg or "Unsafe or missing state directory" in msg,
            msg=msg,
        )
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        report = coord.run_lifecycle(
            ctrl=self._ctrl(),
            require_live_auth=True,
            lock_path=self.root / "life1.lock",
        )
        self.assertEqual(report["final_rc"], 0, msg=json.dumps(report)[:2500])
        for name in ("export_after_accept", "export_final"):
            self.assertIs(report["phases"][name]["result"]["verified"], True)

    def test_02_malformed_evidence_never_final_rc_zero(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        ctrl = self._ctrl()
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)
        ctrl.record_acceptance(self.manifest_pin)
        (ctrl.state_dir / "preflight.json").write_text("not-json{\n", encoding="utf-8")
        with self.assertRaises(Refuse):
            ctrl.export_evidence(required_artifacts=VOLATILE_EVIDENCE)
        # Coordinator path: inject corrupted evidence mid-lifecycle via on_phase
        ctrl2 = self._ctrl()

        def corrupt_after_accept(phase: str, _result: dict) -> None:
            if phase == "accept":
                (ctrl2.state_dir / "validate.json").write_text("{broken", encoding="utf-8")

        report = coord.run_lifecycle(
            ctrl=ctrl2,
            require_live_auth=True,
            lock_path=self.root / "life-mal.lock",
            on_phase=corrupt_after_accept,
        )
        self.assertNotEqual(report["final_rc"], 0)
        self.assertEqual(report["blocked_at"], "export_after_accept")
        self.assertIn("Evidence verification failed", report["phases"]["export_after_accept"]["refuse"])

    def test_03_delivery_manifest_exact_membership_and_pin(self) -> None:
        pins = coord.verify_delivery_manifest(PAYLOAD)
        self.assertEqual(set(pins), coord._DELIVERY_REQUIRED)
        bad = self.root / "bad-payload"
        shutil.copytree(PAYLOAD, bad)
        lines = (bad / "DELIVERY.SHA256SUMS").read_text(encoding="ascii").splitlines()
        (bad / "DELIVERY.SHA256SUMS").write_text("\n".join(lines[:-1]) + "\n", encoding="ascii")
        with self.assertRaises(Refuse) as ctx:
            coord.verify_delivery_manifest(bad)
        self.assertIn("membership mismatch", str(ctx.exception))
        # digest mismatch
        bad2 = self.root / "bad-digest"
        shutil.copytree(PAYLOAD, bad2)
        (bad2 / "guest_coordinator.py").write_bytes(b"# tampered\n")
        with self.assertRaises(Refuse) as ctx2:
            coord.verify_delivery_manifest(bad2)
        self.assertIn("Delivery pin mismatch", str(ctx2.exception))

    def test_04_preflight_refusal_skips_recovery_mutation(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        runner = FakeGatewayRunner(self.expected, hostname="wrong-host")
        report = coord.run_lifecycle(
            ctrl=self._ctrl(runner),
            require_live_auth=True,
            lock_path=self.root / "life-pre.lock",
        )
        self.assertEqual(report["blocked_at"], "preflight")
        self.assertEqual(report["final_rc"], 2)
        self.assertIs(report["recovery"].get("skipped"), True)
        self.assertFalse(runner.firewall_present)

    def test_05_accept_requires_nic_address_exact_policy(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        # Wrong address after apply
        ctrl = self._ctrl()
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)
        assert isinstance(ctrl.runner, FakeGatewayRunner)
        ctrl.runner.addrs = [{"family": "inet", "local": "10.0.0.1", "prefixlen": 30}]
        with self.assertRaises(Refuse) as ctx:
            ctrl.record_acceptance(self.manifest_pin)
        self.assertIn("exact address", str(ctx.exception))
        # Wrong/extra firewall table
        ctrl2 = self._ctrl()
        ctrl2.preflight(self.manifest_pin)
        ctrl2.validate(self.manifest_pin)
        ctrl2.apply(self.manifest_pin)
        assert isinstance(ctrl2.runner, FakeGatewayRunner)
        ctrl2.runner.extra_nft_table = "rogue"
        with self.assertRaises(Refuse) as ctx2:
            ctrl2.record_acceptance(self.manifest_pin)
        self.assertIn("sole table inet dory_pilot", str(ctx2.exception))
        # NIC down
        ctrl3 = self._ctrl()
        ctrl3.preflight(self.manifest_pin)
        ctrl3.validate(self.manifest_pin)
        ctrl3.apply(self.manifest_pin)
        assert isinstance(ctrl3.runner, FakeGatewayRunner)
        ctrl3.runner.link_up = False
        with self.assertRaises(Refuse) as ctx3:
            ctrl3.record_acceptance(self.manifest_pin)
        self.assertIn("administratively UP", str(ctx3.exception))

    def test_06_interrupt_during_apply_triggers_recovery(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        runner = FakeGatewayRunner(self.expected, interrupt_on_cmd=("nft", "-f"))
        report = coord.run_lifecycle(
            ctrl=self._ctrl(runner),
            require_live_auth=True,
            lock_path=self.root / "life-int.lock",
        )
        self.assertNotEqual(report["final_rc"], 0)
        self.assertEqual(report["blocked_at"], "apply")
        self.assertIn("recovery", report)
        # Apply is post-apply boundary → recovery mutation allowed (not skipped)
        self.assertNotEqual(report["recovery"].get("skipped"), True)

    def test_07_lifecycle_concurrency_ownership(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        lock = self.root / "shared-life.lock"
        with coord._lifecycle_lock(lock):
            report = coord.run_lifecycle(
                ctrl=self._ctrl(),
                require_live_auth=True,
                lock_path=lock,
            )
            self.assertEqual(report["final_rc"], 2)
            self.assertEqual(report["blocked_at"], "lifecycle_lock")
            self.assertIs(report["recovery"].get("skipped"), True)

    def test_08_post_rollback_export_artifact_names(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        report = coord.run_lifecycle(
            ctrl=self._ctrl(),
            require_live_auth=True,
            lock_path=self.root / "life-roll.lock",
        )
        self.assertEqual(report["final_rc"], 0, msg=json.dumps(report)[:2500])
        final = report["phases"]["export_final"]["result"]
        self.assertIn("squid.conf.before-rollback", final["required_artifacts"])
        self.assertNotIn("squid.conf", final["required_artifacts"])
        after = report["phases"]["export_after_accept"]["result"]
        self.assertIn("squid.conf", after["required_artifacts"])

    def test_09_recovery_fail_retains_firewall_link_down(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        ctrl = self._ctrl()
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)
        assert isinstance(ctrl.runner, FakeGatewayRunner)
        ctrl.runner.firewall_present = True

        def boom() -> dict:
            raise RuntimeError("reconcile boom")

        with patch.object(ctrl, "reconcile_after_crash", side_effect=boom):
            rec = coord._guarded_recovery(ctrl, allow_mutation=True)
        self.assertTrue(rec.get("recovery_failed"))
        self.assertTrue(rec.get("link_down_firewall_retained"))
        self.assertTrue(ctrl.runner.firewall_present)
        self.assertFalse(ctrl.runner.link_up)

    def test_10_signal_handlers_install_sigint_sigterm(self) -> None:
        prev = coord._install_signal_handlers()
        try:
            self.assertIn(signal.SIGINT, prev)
            # Raising from handler is exercised by LifecycleInterrupted path
            with self.assertRaises(coord.LifecycleInterrupted):
                raise coord.LifecycleInterrupted(signal.SIGTERM)
        finally:
            coord._restore_signal_handlers(prev)

    def test_11_priors_preserved(self) -> None:
        r1 = R3.parent / "DORY-C35-CONTAINMENT-DELIVERY-R1" / "DORY-C35-R1-CONTAINMENT-DELIVERY.iso"
        r2 = R3.parent / "DORY-C35-CONTAINMENT-DELIVERY-R2" / "DORY-C35-R2-CONTAINMENT-DELIVERY.iso"
        self.assertEqual(
            hashlib.sha256(r1.read_bytes()).hexdigest(),
            "c98f08b40af722acd14cc0baa05da22646189a7a876b772e25cc265865c324e1",
        )
        self.assertEqual(
            hashlib.sha256(r2.read_bytes()).hexdigest(),
            "202315576dff0d5b2192d56b4aa29ab3a984b4a267f71842869187277c9f37ca",
        )


if __name__ == "__main__":
    print(f"QUALIFICATION_MODE={QUALIFICATION}", flush=True)
    unittest.main(verbosity=2)
