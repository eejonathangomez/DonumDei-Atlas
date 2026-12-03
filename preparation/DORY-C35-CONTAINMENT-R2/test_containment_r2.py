"""Adversarial host-side regression suite for DORY-C35-CONTAINMENT-R2.

Uses real ContainmentR2 logic and real read-only R2 payload files
(`C:\\Users\\eejon\\DonumDei-Atlas\\artifacts\\DORY-C3\\C34-R2\\payload`)
paired with an explicitly MOCKED Linux command runner (`FakeGatewayRunner`)
to validate all Gate C.3.5 adversarial and Campaign 04 readiness scenarios
without guest execution.

NOTE: Live Ubuntu 24.04 execution inside DORY-Pilot-Gateway remains UNVERIFIED
until an explicit Gate C.3.5 window; POSIX `0o700`/`0o600` ownership checks are
exercised on Windows via injected `dir_security_provider` and `posix_security_enforced=True`.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import containment_r2
from containment_r2 import (
    ContainmentR2,
    Refuse,
    SubprocessRunner,
    load_r2_accept_contract,
    verify_r2_payload,
)

R2_PAYLOAD_DIR = Path(r"C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\payload")


class FakeGatewayRunner:
    """Explicitly MOCKED Linux command environment for host-side regression."""

    def __init__(
        self,
        expected_policy: str,
        *,
        fail_cmd: str | None = None,
        fail_link_down: bool = False,
        sticky_link_up_after_down: bool = False,
        interrupt_on_cmd: tuple[str, ...] | None = None,
        kill_after_nft_apply: bool = False,
        extra_nft_table: str | None = None,
        hostname: str = "dory-pilot-gateway",
        mac: str = "00:15:5d:01:34:02",
        extra_nic: str | None = None,
        baseline_link_up: bool = False,
        transfer_mounted: bool = False,
    ) -> None:
        self.expected_policy = expected_policy.strip()
        self.fail_cmd = fail_cmd
        self.fail_link_down = fail_link_down
        self.sticky_link_up_after_down = sticky_link_up_after_down
        self.interrupt_on_cmd = interrupt_on_cmd
        self.kill_after_nft_apply = kill_after_nft_apply
        self.extra_nft_table = extra_nft_table
        self.hostname = hostname
        self.mac = mac
        self.extra_nic = extra_nic
        self.transfer_mounted = transfer_mounted
        self.calls: list[tuple[str, ...]] = []
        self.nic = "eth0"
        self.link_up = baseline_link_up
        self.addrs: list[dict] = []
        self.firewall_present = False
        self.firewall_tampered = False
        self.sysctls = {
            "net.ipv4.ip_forward": "0",
            "net.ipv6.conf.all.forwarding": "0",
            "net.ipv6.conf.eth0.accept_ra": "0",
            "net.ipv6.conf.eth0.autoconf": "0",
            "net.ipv6.conf.eth0.disable_ipv6": "0",
        }

    def run(self, args: tuple[str, ...]) -> tuple[int, str, str]:
        self.calls.append(args)
        if self.kill_after_nft_apply and args[:2] == ("nft", "-f"):
            # Simulate SIGKILL immediately after kernel nftables table creation,
            # bypassing Python exception handlers (BaseException simulates abrupt exit).
            self.firewall_present = True
            raise SystemExit(137)
        if self.interrupt_on_cmd and args[: len(self.interrupt_on_cmd)] == self.interrupt_on_cmd:
            if args[:2] == ("nft", "-f"):
                self.firewall_present = True
            raise InterruptedError(f"Simulated hard kill at {args}")
        if self.fail_cmd and args[0] == self.fail_cmd:
            return 1, "", f"simulated failure in {self.fail_cmd}"
        if args == ("hostname",):
            return 0, self.hostname, ""
        if args[:3] == ("ip", "-j", "address"):
            rows = [
                {"ifname": "lo", "flags": ["LOOPBACK", "UP"], "addr_info": []},
                {
                    "ifname": self.nic,
                    "address": self.mac,
                    "flags": ["BROADCAST", "MULTICAST", *(["UP", "LOWER_UP"] if self.link_up else [])],
                    "addr_info": self.addrs,
                },
            ]
            if self.extra_nic:
                rows.append({"ifname": self.extra_nic, "address": "aa:bb:cc:dd:ee:ff", "flags": ["UP"], "addr_info": []})
            return 0, json.dumps(rows), ""
        if args[:2] == ("ip", "-j") and "route" in args:
            if not self.addrs:
                return 0, json.dumps([{"dst": "127.0.0.0/8", "dev": "lo"}]), ""
            if "-4" in args:
                return 0, json.dumps([
                    {"dst": "127.0.0.0/8", "dev": "lo"},
                    {"dst": "172.31.253.0/30", "dev": "pilot0", "table": "main", "type": "unicast"},
                    {"dst": "172.31.253.1", "dev": "pilot0", "table": "local", "type": "local"},
                    {"dst": "172.31.253.0", "dev": "pilot0", "table": "local", "type": "broadcast"},
                    {"dst": "172.31.253.3", "dev": "pilot0", "table": "local", "type": "broadcast"},
                ]), ""
            return 0, json.dumps([]), ""
        if args[:2] == ("ip", "-j") and "rule" in args:
            rules = [{"priority": 0, "src": "all", "table": "local"}, {"priority": 32766, "src": "all", "table": "main"}]
            if "-4" in args:
                rules.append({"priority": 32767, "src": "all", "table": "default"})
            return 0, json.dumps(rules), ""
        if args[:2] == ("ip", "link") and args[2:4] == ("set", "dev"):
            target = args[4]
            if args[-1] == "down":
                if self.fail_link_down:
                    return 1, "", "link down permission/device error"
                if not self.sticky_link_up_after_down:
                    self.link_up = False
            elif args[-1] == "up":
                self.link_up = True
            elif len(args) >= 7 and args[5] == "name":
                old, new = target, args[6]
                self.nic = new
                for suffix in ("accept_ra", "autoconf", "disable_ipv6"):
                    val = self.sysctls.pop(f"net.ipv6.conf.{old}.{suffix}", "0")
                    self.sysctls[f"net.ipv6.conf.{new}.{suffix}"] = val
            return 0, "", ""
        if args[:3] == ("ip", "address", "add"):
            self.addrs = [{"family": "inet", "local": "172.31.253.1", "prefixlen": 30}]
            return 0, "", ""
        if args[:3] == ("ip", "address", "del"):
            self.addrs = []
            return 0, "", ""
        if args[:2] == ("sysctl", "-n"):
            return 0, self.sysctls.get(args[2], "0"), ""
        if args[:2] == ("sysctl", "-w"):
            k, v = args[2].split("=", 1)
            self.sysctls[k] = v
            return 0, f"{k} = {v}", ""
        if args[0] == "systemctl" and "LoadState" in args:
            return 0, "masked", ""
        if args[0] == "systemctl" and "ActiveState" in args:
            return 0, "inactive", ""
        if args[:3] == ("ss", "-H", "-lntu"):
            return 0, "udp UNCONN 0 0 127.0.0.53%lo:53 0.0.0.0:*", ""
        if args[0] == "blkid":
            return 0, ("DORYTRANSFER" if "LABEL" in args else "ext4"), ""
        if args[0] == "lsblk" and "-dnro" in args:
            return 0, "8:16", ""
        if args[0] == "findmnt":
            return 0, ("8:16 /mnt/transfer" if self.transfer_mounted else "8:2 /"), ""
        if args == ("nft", "list", "tables"):
            tables = []
            if self.firewall_present:
                tables.append("table inet dory_pilot")
            if self.extra_nft_table:
                tables.append(f"table inet {self.extra_nft_table}")
            return 0, "\n".join(tables), ""
        if args[:2] == ("nft", "-f"):
            self.firewall_present = True
            return 0, "", ""
        if args == ("nft", "-nn", "-s", "list", "table", "inet", "dory_pilot") or args == ("nft", "-nn", "-s", "list", "ruleset"):
            if not self.firewall_present:
                return 1, "", "No such table"
            if self.firewall_tampered:
                return 0, self.expected_policy.replace("3128", "9999"), ""
            return 0, self.expected_policy, ""
        if args == ("nft", "delete", "table", "inet", "dory_pilot"):
            self.firewall_present = False
            return 0, "", ""
        return 0, "ok", ""


class ContainmentR2AdversarialTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest_pin = hashlib.sha256((R2_PAYLOAD_DIR / "SHA256SUMS").read_bytes()).hexdigest()
        self.expected, _ = load_r2_accept_contract(R2_PAYLOAD_DIR)
        self.tmp = tempfile.TemporaryDirectory()
        self.state_dir = Path(self.tmp.name) / "run-dory-c3"
        self.lock_path = Path(self.tmp.name) / "dory-c3.lock"
        self.netplan_root = Path(self.tmp.name) / "netplan-root"
        self.boot_id = "boot-aaa-111"
        self.euid = 0
        self.vendor = "Microsoft Corporation"
        self.squid_bytes = b"http_port 127.0.0.1:3128\n"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make_ctrl(
        self,
        runner: FakeGatewayRunner,
        payload_dir: Path = R2_PAYLOAD_DIR,
        *,
        dir_security_provider=None,
        posix_security_enforced: bool = False,
    ) -> ContainmentR2:
        return ContainmentR2(
            payload_dir=payload_dir,
            state_dir=self.state_dir,
            lock_path=self.lock_path,
            runner=runner,
            boot_id_provider=lambda: self.boot_id,
            euid_provider=lambda: self.euid,
            sys_vendor_provider=lambda: self.vendor,
            policy_rc_provider=lambda: (False, True, (0, 0, 0o755), b"#!/bin/sh\nexit 101\n"),
            squid_conf_provider=lambda: self.squid_bytes,
            transfer_dev_provider=lambda: "/dev/sdb",
            dir_security_provider=dir_security_provider,
            posix_security_enforced=posix_security_enforced,
            netplan_dirs_root=self.netplan_root,
        )

    # Scenario 1: Missing, malformed, or stale evidence
    def test_01_missing_malformed_and_stale_evidence_refused(self) -> None:
        ctrl = self.make_ctrl(FakeGatewayRunner(self.expected))
        with self.assertRaises(Refuse):
            ctrl.validate(self.manifest_pin)

        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)

        pf_path = self.state_dir / "preflight.json"
        pf = json.loads(pf_path.read_text(encoding="utf-8"))
        pf["recorded_at"] = pf["recorded_at"] + 1.0
        pf_path.write_text(json.dumps(pf), encoding="utf-8")
        with self.assertRaises(Refuse):
            ctrl.apply(self.manifest_pin)

        (self.state_dir / "preflight.json").write_text("[]\n", encoding="utf-8")
        with self.assertRaises(Refuse):
            ctrl.validate(self.manifest_pin)
        ctrl.preflight(self.manifest_pin)
        self.boot_id = "boot-next-222"
        with self.assertRaises(Refuse):
            ctrl.validate(self.manifest_pin)

    # Scenario 2: Manifest / payload mismatch
    def test_02_manifest_and_payload_mismatch_refused(self) -> None:
        verify_r2_payload(R2_PAYLOAD_DIR, self.manifest_pin)
        with self.assertRaises(Refuse):
            verify_r2_payload(R2_PAYLOAD_DIR, "0" * 64)
        with self.assertRaises(Refuse):
            verify_r2_payload(R2_PAYLOAD_DIR, "not-hex")

        copy_dir = Path(self.tmp.name) / "tampered-payload"
        shutil.copytree(R2_PAYLOAD_DIR, copy_dir)
        (copy_dir / "DORY-Pilot-Gateway.nft").write_text("# tampered\n", encoding="utf-8")
        ctrl = self.make_ctrl(FakeGatewayRunner(self.expected), payload_dir=copy_dir)
        with self.assertRaises(Refuse):
            ctrl.preflight(self.manifest_pin)

    # Scenario 3: Failed parser validation
    def test_03_failed_parser_validation_blocks_validate_and_apply(self) -> None:
        for parser_cmd in ("netplan", "nft", "squid", "apparmor_parser"):
            with self.subTest(parser=parser_cmd):
                sub_state = Path(self.tmp.name) / f"state-{parser_cmd}"
                runner = FakeGatewayRunner(self.expected)
                ctrl = ContainmentR2(
                    payload_dir=R2_PAYLOAD_DIR,
                    state_dir=sub_state,
                    lock_path=Path(self.tmp.name) / f"lock-{parser_cmd}",
                    runner=runner,
                    boot_id_provider=lambda: self.boot_id,
                    euid_provider=lambda: 0,
                    sys_vendor_provider=lambda: "Microsoft Corporation",
                    policy_rc_provider=lambda: (False, True, (0, 0, 0o755), b"#!/bin/sh\nexit 101\n"),
                    squid_conf_provider=lambda: self.squid_bytes,
                    transfer_dev_provider=lambda: "/dev/sdb",
                    netplan_dirs_root=self.netplan_root,
                )
                ctrl.preflight(self.manifest_pin)
                runner.fail_cmd = parser_cmd
                with self.assertRaises(Refuse):
                    ctrl.validate(self.manifest_pin)
                self.assertFalse((sub_state / "validate.json").exists())
                with self.assertRaises(Refuse):
                    ctrl.apply(self.manifest_pin)

    # Scenario 4: Duplicate & concurrent locking across ALL lifecycle methods (Area 1)
    def test_04_duplicate_and_concurrent_operations_refused(self) -> None:
        runner = FakeGatewayRunner(self.expected)
        ctrl = self.make_ctrl(runner)
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)

        with self.assertRaises(Refuse):
            ctrl.apply(self.manifest_pin)

        with ctrl._exclusive_lock():
            for fn in (
                lambda: ctrl.preflight(self.manifest_pin),
                lambda: ctrl.validate(self.manifest_pin),
                lambda: ctrl.apply(self.manifest_pin),
                lambda: ctrl.record_acceptance(self.manifest_pin),
                lambda: ctrl.rollback(self.manifest_pin),
                lambda: ctrl.transfer(),
                lambda: ctrl.reconcile_after_crash(),
                lambda: ctrl.export_evidence(),
            ):
                with self.assertRaises(Refuse) as ctx:
                    fn()
                self.assertIn("lock", str(ctx.exception).lower())

    # Scenario 5: Interrupted journal writes preserve intact prior JSON
    def test_05_interrupted_atomic_write_preserves_prior_journal(self) -> None:
        self.state_dir.mkdir(parents=True)
        target = self.state_dir / "journal.json"
        original = {"phase": "firewall_applied", "policy_verified": True}
        containment_r2.atomic_write_json(target, original)
        before_bytes = target.read_bytes()

        with patch.object(containment_r2.os, "replace", side_effect=OSError("simulated power loss")):
            with self.assertRaises(OSError):
                containment_r2.atomic_write_json(target, {"phase": "corrupted"})

        self.assertEqual(target.read_bytes(), before_bytes)
        self.assertEqual(json.loads(target.read_text(encoding="utf-8")), original)
        leftovers = [p for p in self.state_dir.iterdir() if p.name.startswith(".journal.json.")]
        self.assertEqual(leftovers, [])

    # Scenario 6: Hard kill at each mutation boundary + Area 3 post-kill reconciliation
    def test_06_hard_kill_at_each_mutation_boundary(self) -> None:
        r1 = FakeGatewayRunner(self.expected, interrupt_on_cmd=("nft", "-f"))
        c1 = self.make_ctrl(r1)
        c1.preflight(self.manifest_pin)
        c1.validate(self.manifest_pin)
        with self.assertRaises(InterruptedError):
            c1.apply(self.manifest_pin)
        j1 = json.loads((self.state_dir / "journal.json").read_text(encoding="utf-8"))
        self.assertEqual(j1["phase"], "stopped")
        self.assertFalse(j1["policy_verified"])
        self.assertEqual(c1.recover(j1, live_firewall_present=True, current_boot_id=self.boot_id), "link_down_and_retain")
        self.assertEqual(c1.recover(j1, live_firewall_present=False, current_boot_id=self.boot_id), "abandon_without_delete")

        # Simulated abrupt SIGKILL immediately after `nft -f` with NO exception handler cleanup:
        # journal.json remains at `applying_firewall`; reconcile_after_crash() must retain firewall!
        for p in self.state_dir.iterdir():
            p.unlink()
        r_sigkill = FakeGatewayRunner(self.expected, kill_after_nft_apply=True)
        c_sigkill = self.make_ctrl(r_sigkill)
        c_sigkill.preflight(self.manifest_pin)
        c_sigkill.validate(self.manifest_pin)
        with patch.object(c_sigkill, "hold_down") as hold_spy:
            with self.assertRaises(SystemExit):
                c_sigkill.apply(self.manifest_pin)
            # No Python cleanup ran if SIGKILL hit after nft -f; verify state manually via journal
            hold_spy.assert_called_once()  # SystemExit is BaseException; also verify direct post-kill state:
        # Force journal back to exact pre-handler `applying_firewall` state (true SIGKILL simulation)
        raw_j = json.loads((self.state_dir / "journal.json").read_text(encoding="utf-8"))
        raw_j["phase"] = "applying_firewall"
        raw_j["policy_verified"] = False
        containment_r2.atomic_write_json(self.state_dir / "journal.json", raw_j)
        rec = c_sigkill.reconcile_after_crash()
        self.assertEqual(rec["action"], "link_down_and_retain")
        self.assertTrue(r_sigkill.firewall_present)
        self.assertFalse(r_sigkill.link_up)
        self.assertEqual(rec["journal"]["phase"], "firewall_retained")
        with self.assertRaises(Refuse):
            c_sigkill.rollback(self.manifest_pin)
        self.assertTrue(r_sigkill.firewall_present)

        # Kill at `ip address add` (after policy_verified=True, before link_up)
        for p in self.state_dir.iterdir():
            p.unlink()
        r2 = FakeGatewayRunner(self.expected, interrupt_on_cmd=("ip", "address", "add"))
        c2 = self.make_ctrl(r2)
        c2.preflight(self.manifest_pin)
        c2.validate(self.manifest_pin)
        with self.assertRaises(InterruptedError):
            c2.apply(self.manifest_pin)
        j2 = json.loads((self.state_dir / "journal.json").read_text(encoding="utf-8"))
        self.assertEqual(j2["phase"], "stopped")
        self.assertTrue(j2["policy_verified"])
        self.assertEqual(c2.recover(j2, live_firewall_present=True, current_boot_id=self.boot_id), "link_down_then_delete_only_if_unchanged")

    # Scenario 7: Missing / corrupted journal refuses rollback & deletion
    def test_07_missing_or_corrupted_journal_refuses_rollback(self) -> None:
        runner = FakeGatewayRunner(self.expected)
        runner.firewall_present = True
        ctrl = self.make_ctrl(runner)
        self.state_dir.mkdir(parents=True)

        with self.assertRaises(Refuse):
            ctrl.rollback(self.manifest_pin)
        self.assertTrue(runner.firewall_present)
        self.assertEqual(ctrl.recover(None, live_firewall_present=True), "link_down_and_retain")

        (self.state_dir / "journal.json").write_text("{truncated", encoding="utf-8")
        with self.assertRaises(Refuse):
            ctrl.rollback(self.manifest_pin)
        self.assertTrue(runner.firewall_present)

        bad_obj = {"schema": "wrong", "phase": "accepted"}
        (self.state_dir / "journal.json").write_text(json.dumps(bad_obj), encoding="utf-8")
        with self.assertRaises(Refuse):
            ctrl.rollback(self.manifest_pin)
        self.assertEqual(ctrl.recover(bad_obj, live_firewall_present=True), "link_down_and_retain")
        self.assertTrue(runner.firewall_present)

    # Scenario 8: Incorrect interface identity & host baseline violations
    def test_08_incorrect_interface_identity_and_baseline_refused(self) -> None:
        bad_cases = [
            {"hostname": "wrong-host"},
            {"mac": "00:15:5d:01:34:99"},
            {"extra_nic": "eth1"},
            {"baseline_link_up": True},
            {"transfer_mounted": True},
        ]
        for kwargs in bad_cases:
            with self.subTest(kwargs=kwargs):
                ctrl = self.make_ctrl(FakeGatewayRunner(self.expected, **kwargs))
                with self.assertRaises(Refuse):
                    ctrl.preflight(self.manifest_pin)

        self.euid = 1000
        with self.assertRaises(Refuse):
            self.make_ctrl(FakeGatewayRunner(self.expected)).identity()
        self.euid = 0
        self.vendor = "QEMU"
        with self.assertRaises(Refuse):
            self.make_ctrl(FakeGatewayRunner(self.expected)).identity()

    # Scenario 9: Firewall ownership & policy mismatch (Area 6)
    def test_09_firewall_ownership_and_policy_mismatch_retained(self) -> None:
        r_clean = FakeGatewayRunner(self.expected)
        c_clean = self.make_ctrl(r_clean)
        c_clean.preflight(self.manifest_pin)
        c_clean.validate(self.manifest_pin)
        r_clean.extra_nft_table = "rogue_table"
        with self.assertRaises(Refuse):
            c_clean.apply(self.manifest_pin)
        self.assertEqual(r_clean.nic, "eth0")
        self.assertFalse(r_clean.link_up)

        # Tampered dory_pilot policy during rollback retains firewall
        for p in self.state_dir.iterdir():
            p.unlink()
        r2 = FakeGatewayRunner(self.expected)
        c2 = self.make_ctrl(r2)
        c2.preflight(self.manifest_pin)
        c2.validate(self.manifest_pin)
        c2.apply(self.manifest_pin)
        r2.firewall_tampered = True
        with self.assertRaises(Refuse):
            c2.rollback(self.manifest_pin)
        self.assertTrue(r2.firewall_present)
        self.assertFalse(r2.link_up)
        saved = json.loads((self.state_dir / "journal.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["phase"], "firewall_retained")

        # Tampered journal["policy"] (even if live policy equals tampered journal) must ALSO fail expected-policy contract
        for p in self.state_dir.iterdir():
            p.unlink()
        r3 = FakeGatewayRunner(self.expected)
        c3 = self.make_ctrl(r3)
        c3.preflight(self.manifest_pin)
        c3.validate(self.manifest_pin)
        c3.apply(self.manifest_pin)
        r3.firewall_tampered = True
        j3 = json.loads((self.state_dir / "journal.json").read_text(encoding="utf-8"))
        j3["policy"] = self.expected.replace("3128", "9999")
        containment_r2.atomic_write_json(self.state_dir / "journal.json", j3)
        with self.assertRaises(Refuse):
            c3.rollback(self.manifest_pin)
        self.assertTrue(r3.firewall_present)

    # Scenario 10: Link-down failure refuses firewall deletion (Area 4)
    def test_10_link_down_failure_refuses_firewall_deletion(self) -> None:
        for flag_kw in ({"fail_link_down": True}, {"sticky_link_up_after_down": True}):
            with self.subTest(flag_kw=flag_kw):
                sub_state = Path(self.tmp.name) / f"state-{list(flag_kw)[0]}"
                r = FakeGatewayRunner(self.expected, **flag_kw)
                c = ContainmentR2(
                    payload_dir=R2_PAYLOAD_DIR,
                    state_dir=sub_state,
                    lock_path=Path(self.tmp.name) / f"lock-{list(flag_kw)[0]}",
                    runner=r,
                    boot_id_provider=lambda: self.boot_id,
                    euid_provider=lambda: 0,
                    sys_vendor_provider=lambda: "Microsoft Corporation",
                    policy_rc_provider=lambda: (False, True, (0, 0, 0o755), b"#!/bin/sh\nexit 101\n"),
                    squid_conf_provider=lambda: self.squid_bytes,
                    transfer_dev_provider=lambda: "/dev/sdb",
                    netplan_dirs_root=self.netplan_root,
                )
                c.preflight(self.manifest_pin)
                c.validate(self.manifest_pin)
                c.apply(self.manifest_pin)
                with self.assertRaises(Refuse):
                    c.rollback(self.manifest_pin)
                self.assertTrue(r.firewall_present)
                j = json.loads((sub_state / "journal.json").read_text(encoding="utf-8"))
                self.assertFalse(j["link_down_confirmed"])
                self.assertFalse(c.deletion_permitted(j))

    # Scenario 11: Full lifecycle + Area 7 persistent evidence verification
    def test_11_full_lifecycle_and_evidence_persistence(self) -> None:
        runner = FakeGatewayRunner(self.expected)
        ctrl = self.make_ctrl(runner)
        ctrl.preflight(self.manifest_pin)
        val = ctrl.validate(self.manifest_pin)
        self.assertEqual(val["parsers"], {"netplan": 0, "nft": 0, "squid": 0, "apparmor": 0})
        ctrl.apply(self.manifest_pin)
        ctrl.record_acceptance(self.manifest_pin)
        exported = ctrl.export_evidence()
        self.assertTrue(exported["verified"])
        self.assertTrue(all(exported["artifacts"].values()))
        for name, meta in exported["files"].items():
            self.assertGreater(meta["size_bytes"], 0, f"Empty evidence file: {name}")
            self.assertIsNotNone(meta["sha256"])

        nft_idx = next(i for i, c in enumerate(runner.calls) if c[:2] == ("nft", "-f"))
        rename_idx = next(i for i, c in enumerate(runner.calls) if "pilot0" in c and "name" in c)
        up_idx = next(i for i, c in enumerate(runner.calls) if c == ("ip", "link", "set", "dev", "pilot0", "up"))
        self.assertLess(nft_idx, rename_idx)
        self.assertLess(rename_idx, up_idx)

        rb = ctrl.rollback(self.manifest_pin)
        self.assertEqual(rb["phase"], "rollback_complete")
        self.assertFalse(runner.firewall_present)
        self.assertTrue((self.state_dir / "squid.conf.before-rollback").is_file())

    # Scenario 12: Unsafe rollback refusal (Squid tampering, prior boot, terminal/incomplete phase)
    def test_12_unsafe_rollback_refused(self) -> None:
        runner = FakeGatewayRunner(self.expected)
        ctrl = self.make_ctrl(runner)
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        ctrl.apply(self.manifest_pin)

        self.squid_bytes = b"http_port 0.0.0.0:3128\n"
        with self.assertRaises(Refuse):
            ctrl.rollback(self.manifest_pin)
        self.assertTrue(runner.firewall_present)

        self.squid_bytes = b"http_port 127.0.0.1:3128\n"
        self.boot_id = "boot-ccc-333"
        with self.assertRaises(Refuse):
            ctrl.rollback(self.manifest_pin)
        self.assertTrue(runner.firewall_present)

    # Scenario 13: Trusted POSIX state-directory ownership & mode checks (Area 2)
    def test_13_posix_state_dir_security_enforced(self) -> None:
        self.state_dir.mkdir(parents=True)
        # Non-root owner rejected
        bad_owner = self.make_ctrl(
            FakeGatewayRunner(self.expected),
            dir_security_provider=lambda _p: (1000, 1000, stat.S_IFDIR | 0o700),
            posix_security_enforced=True,
        )
        with self.assertRaises(Refuse):
            bad_owner._ensure_safe_state_dir(create=False)

        # World/group-writable permissions rejected
        bad_mode = self.make_ctrl(
            FakeGatewayRunner(self.expected),
            dir_security_provider=lambda _p: (0, 0, stat.S_IFDIR | 0o777),
            posix_security_enforced=True,
        )
        with self.assertRaises(Refuse):
            bad_mode._ensure_safe_state_dir(create=False)

        # Trusted root:root 0o700 accepted
        good_dir = self.make_ctrl(
            FakeGatewayRunner(self.expected),
            dir_security_provider=lambda _p: (0, 0, stat.S_IFDIR | 0o700),
            posix_security_enforced=True,
        )
        good_dir._ensure_safe_state_dir(create=False)

    # Scenario 14: Subprocess command timeouts prevent lock wedging (Area 5)
    def test_14_command_timeout_fails_closed_and_releases_lock(self) -> None:
        sr = SubprocessRunner(timeout=0.5)
        with patch.object(
            containment_r2.subprocess,
            "run",
            side_effect=subprocess.TimeoutExpired(cmd=["nft", "-f"], timeout=0.5),
        ):
            rc, out, err = sr.run(("nft", "-f", "/tmp/x.nft"))
        self.assertEqual(rc, 124)
        self.assertEqual(out, "")
        self.assertIn("timed out", err.lower())

        # Wire timeout runner into ContainmentR2 and verify apply() fails closed cleanly
        class TimeoutRunner(FakeGatewayRunner):
            def run(self, args: tuple[str, ...]) -> tuple[int, str, str]:
                if args[:2] == ("nft", "-f"):
                    return 124, "", "Command timed out after 15.0s: nft -f"
                return super().run(args)

        ctrl = self.make_ctrl(TimeoutRunner(self.expected))
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)
        with self.assertRaises(Refuse):
            ctrl.apply(self.manifest_pin)
        # Lock must be released so subsequent operations can acquire it
        with ctrl._exclusive_lock():
            pass


if __name__ == "__main__":
    unittest.main(verbosity=2)
