"""Host-side regression tests for DORY-C35-CONTAINMENT-R2 against real R2 contracts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import signal
import tempfile
import unittest

from containment_r2 import ContainmentR2, Refuse, verify_r2_payload

R2_PAYLOAD_DIR = Path(r"C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\payload")


class FakeGatewayRunner:
    """Stateful fake Linux network/nft/sysctl/parser environment for host tests."""

    def __init__(self, expected_policy: str, fail_parser: str | None = None, interrupt_after_nft: bool = False) -> None:
        self.expected_policy = expected_policy.strip()
        self.fail_parser = fail_parser
        self.interrupt_after_nft = interrupt_after_nft
        self.calls: list[tuple[str, ...]] = []
        self.nic = "eth0"
        self.link_up = False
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
        if self.fail_parser and args[0] == self.fail_parser:
            return 1, "", f"simulated failure in {self.fail_parser}"
        if args == ("hostname",):
            return 0, "dory-pilot-gateway", ""
        if args[:3] == ("ip", "-j", "address"):
            row = {
                "ifname": self.nic,
                "address": "00:15:5d:01:34:02",
                "flags": ["BROADCAST", "MULTICAST", *(["UP", "LOWER_UP"] if self.link_up else [])],
                "addr_info": self.addrs,
            }
            return 0, json.dumps([{"ifname": "lo", "flags": ["LOOPBACK", "UP"], "addr_info": []}, row]), ""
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
                self.link_up = False
            elif args[-1] == "up":
                self.link_up = True
            elif len(args) >= 7 and args[5] == "name":
                old = target
                new = args[6]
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
        if args == ("nft", "list", "tables"):
            return 0, ("table inet dory_pilot" if self.firewall_present else ""), ""
        if args[:2] == ("nft", "-f"):
            self.firewall_present = True
            if self.interrupt_after_nft:
                raise InterruptedError(f"Interrupted by signal {signal.SIGTERM}")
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


class ContainmentR2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest_pin = hashlib.sha256((R2_PAYLOAD_DIR / "SHA256SUMS").read_bytes()).hexdigest()
        self.tmp = tempfile.TemporaryDirectory()
        self.state_dir = Path(self.tmp.name) / "run-dory-c3"
        self.netplan_root = Path(self.tmp.name) / "netplan-root"
        self.boot_id = "boot-aaa-111"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make_ctrl(self, runner: FakeGatewayRunner) -> ContainmentR2:
        return ContainmentR2(
            payload_dir=R2_PAYLOAD_DIR,
            state_dir=self.state_dir,
            runner=runner,
            boot_id_provider=lambda: self.boot_id,
            euid_provider=lambda: 0,
            sys_vendor_provider=lambda: "Microsoft Corporation",
            policy_rc_provider=lambda: (False, True, (0, 0, 0o755), b"#!/bin/sh\nexit 101\n"),
            squid_conf_provider=lambda: b"http_port 127.0.0.1:3128\n",
            netplan_dirs_root=self.netplan_root,
        )

    def test_r2_payload_contract_verifies_read_only(self) -> None:
        digests = verify_r2_payload(R2_PAYLOAD_DIR, self.manifest_pin)
        self.assertIn("c3_accept.py", digests)
        with self.assertRaises(Refuse):
            verify_r2_payload(R2_PAYLOAD_DIR, "0" * 64)

    def test_same_boot_binding_and_parser_evidence_enforced(self) -> None:
        from containment_r2 import load_r2_accept_contract

        expected, _ = load_r2_accept_contract(R2_PAYLOAD_DIR)
        runner = FakeGatewayRunner(expected)
        ctrl = self.make_ctrl(runner)

        # Cannot validate before preflight
        with self.assertRaises(Refuse):
            ctrl.validate(self.manifest_pin)

        pf = ctrl.preflight(self.manifest_pin)
        self.assertEqual(pf["exit_code"], 0)
        self.assertEqual(pf["manifest_sha256"], self.manifest_pin)

        # Cannot apply before validate
        with self.assertRaises(Refuse):
            ctrl.apply(self.manifest_pin)

        # Boot change invalidates preflight
        self.boot_id = "boot-bbb-222"
        with self.assertRaises(Refuse):
            ctrl.validate(self.manifest_pin)

        # Re-run preflight on new boot and check parser failure blocks validate.json
        bad_runner = FakeGatewayRunner(expected, fail_parser="squid")
        bad_ctrl = self.make_ctrl(bad_runner)
        bad_ctrl.preflight(self.manifest_pin)
        with self.assertRaises(Refuse):
            bad_ctrl.validate(self.manifest_pin)
        self.assertFalse((self.state_dir / "validate.json").exists())

    def test_full_lifecycle_firewall_first_and_link_down_before_delete(self) -> None:
        from containment_r2 import load_r2_accept_contract

        expected, _ = load_r2_accept_contract(R2_PAYLOAD_DIR)
        runner = FakeGatewayRunner(expected)
        ctrl = self.make_ctrl(runner)

        ctrl.preflight(self.manifest_pin)
        val = ctrl.validate(self.manifest_pin)
        self.assertEqual(val["parsers"], {"netplan": 0, "nft": 0, "squid": 0, "apparmor": 0})

        journal = ctrl.apply(self.manifest_pin)
        self.assertEqual(journal["phase"], "link_up")
        self.assertTrue(journal["policy_verified"])

        # Verify firewall-first ordering in command trace
        nft_idx = next(i for i, c in enumerate(runner.calls) if c[:2] == ("nft", "-f"))
        verify_idx = next(i for i, c in enumerate(runner.calls) if c == ("nft", "-nn", "-s", "list", "table", "inet", "dory_pilot"))
        rename_idx = next(i for i, c in enumerate(runner.calls) if "pilot0" in c and "name" in c)
        link_up_idx = next(i for i, c in enumerate(runner.calls) if c == ("ip", "link", "set", "dev", "pilot0", "up"))
        self.assertLess(nft_idx, verify_idx)
        self.assertLess(verify_idx, rename_idx)
        self.assertLess(rename_idx, link_up_idx)

        accepted = ctrl.record_acceptance(self.manifest_pin)
        self.assertEqual(accepted["phase"], "accepted")
        self.assertTrue(all(ctrl.export_evidence()["artifacts"].values()))

        # Verify link-down happens before firewall delete during rollback
        calls_before_rb = len(runner.calls)
        rb = ctrl.rollback(self.manifest_pin)
        self.assertEqual(rb["phase"], "rollback_complete")
        self.assertTrue(rb["link_down_confirmed"])
        self.assertTrue(rb["policy_unchanged"])
        rb_calls = runner.calls[calls_before_rb:]
        down_idx = next(i for i, c in enumerate(rb_calls) if c[:2] == ("ip", "link") and c[-1] == "down")
        del_idx = next(i for i, c in enumerate(rb_calls) if c == ("nft", "delete", "table", "inet", "dory_pilot"))
        self.assertLess(down_idx, del_idx)
        self.assertFalse(runner.firewall_present)
        self.assertTrue((self.state_dir / "squid.conf.before-rollback").is_file())

    def test_interruption_incomplete_journal_and_tampered_policy_refuse_deletion(self) -> None:
        from containment_r2 import load_r2_accept_contract

        expected, _ = load_r2_accept_contract(R2_PAYLOAD_DIR)
        runner = FakeGatewayRunner(expected, interrupt_after_nft=True)
        ctrl = self.make_ctrl(runner)
        ctrl.preflight(self.manifest_pin)
        ctrl.validate(self.manifest_pin)

        with self.assertRaises(InterruptedError):
            ctrl.apply(self.manifest_pin)
        # Firewall was applied, interruption stopped apply BEFORE policy_verified -> must retain
        self.assertTrue(runner.firewall_present)
        saved = json.loads((self.state_dir / "journal.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["phase"], "stopped")
        self.assertFalse(saved["policy_verified"])
        self.assertEqual(ctrl.recover(saved, live_firewall_present=True), "link_down_and_retain")
        with self.assertRaises(Refuse):
            ctrl.rollback(self.manifest_pin)
        self.assertTrue(runner.firewall_present)

        # Clean state -> full apply -> tamper policy -> rollback must retain firewall after link down
        self.state_dir.chmod(0o700)
        for p in self.state_dir.iterdir():
            p.unlink()
        runner2 = FakeGatewayRunner(expected)
        ctrl2 = self.make_ctrl(runner2)
        ctrl2.preflight(self.manifest_pin)
        ctrl2.validate(self.manifest_pin)
        ctrl2.apply(self.manifest_pin)
        runner2.firewall_tampered = True
        with self.assertRaises(Refuse):
            ctrl2.rollback(self.manifest_pin)
        self.assertTrue(runner2.firewall_present)
        self.assertFalse(runner2.link_up)
        saved2 = json.loads((self.state_dir / "journal.json").read_text(encoding="utf-8"))
        self.assertEqual(saved2["phase"], "firewall_retained")
        self.assertEqual(ctrl2.recover(saved2, live_firewall_present=True), "do_not_delete")


if __name__ == "__main__":
    unittest.main(verbosity=2)
