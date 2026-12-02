"""Regression checks for Gate C.3.4 R2 execution-window runbook corrections.

Validates that preparation/DORY-C34-EXECUTION-WINDOW-R1/README.md enforces the
final readiness defects closed by DORY-C34-FINAL-EXECUTION-READINESS-V1 without
modifying approved R2 artifacts.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "preparation" / "DORY-C34-EXECUTION-WINDOW-R1" / "README.md"
PREFLIGHT = (
    ROOT
    / "preparation"
    / "DORY-C34-HOST-PREFLIGHT-R1"
    / "Invoke-DoryC34HostPreflight.ps1"
)


class ExecutionWindowReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = README.read_text(encoding="utf-8")
        cls.lower = cls.text.lower()

    def test_readme_and_preflight_paths_are_isolated_worktree(self) -> None:
        self.assertTrue(README.is_file())
        self.assertTrue(PREFLIGHT.is_file())
        self.assertIn(str(PREFLIGHT).replace("/", "\\"), self.text.replace("/", "\\"))
        self.assertNotIn(
            r"C:\Users\eejon\DonumDei-Atlas\preparation\DORY-C34-HOST-PREFLIGHT-R1",
            self.text,
        )

    def test_guest_isolation_is_enforced_not_display_only(self) -> None:
        self.assertIn("assert_isolated", self.text)
        self.assertIn("fail closed", self.lower)
        self.assertIn('grep -Eq "^eth0[[:space:]]+DOWN', self.text)
        self.assertTrue(
            ("Display-only" in self.text) or ("display-only" in self.lower),
            "Runbook must reject display-only isolation checks",
        )
        # Empty nftables output must follow a successful nft invocation.
        self.assertIn('NFT_OUT="$(nft list tables)"', self.text)
        self.assertIn('[ -z "$NFT_OUT" ]', self.text)
        # Must not treat bare display of ip/nft as sufficient isolation evidence.
        self.assertNotRegex(
            self.text,
            re.compile(r'ip -br link;\s*\[\s*-z\s*"\$\(nft list tables\)"\s*\]'),
        )

    def test_evidence_bound_to_current_launcher_invocation(self) -> None:
        self.assertIn("Staged at", self.text)
        self.assertIn("evidence at", self.text)
        self.assertIn("provenance.txt", self.text)
        self.assertIn(
            "cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56",
            self.text,
        )
        self.assertIn(
            "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf",
            self.text,
        )
        self.assertIn("never accept", self.lower)
        self.assertNotIn('ls -1dt /root/dory-c34-r2-evidence-*', self.text)
        self.assertIn('preflight.exit', self.text)
        self.assertIn('validate.exit', self.text)
        self.assertIn("sha256sum", self.text)

    def test_post_execution_isolation_and_umount_on_failure_paths(self) -> None:
        self.assertIn("trap cleanup EXIT", self.text)
        self.assertIn("assert_isolated", self.text)
        self.assertIn("umount /mnt/c34r2", self.text)
        self.assertIn("mountpoint -q /mnt/c34r2", self.text)
        self.assertIn("both success and failure paths", self.lower)
        # Soft unmount that ignores failure is forbidden for restoration complete.
        self.assertNotIn("umount /mnt/c34r2 || true", self.text)

    def test_no_dory_control_or_manual_results_write_instructions(self) -> None:
        self.assertNotIn("record evidence into `dory-loop-control`", self.lower)
        self.assertNotIn("record evidence into dory-loop-control", self.lower)
        self.assertIn("do **not** write evidence into", self.lower)
        self.assertIn("atlas/manual-results", self.lower)
        self.assertIn("not authorized into dory control", self.lower)
        # Positive authorization to publish into control/manual-results is forbidden.
        self.assertNotRegex(
            self.lower,
            re.compile(r"record evidence into .*atlas/manual-results"),
        )

    def test_approved_r2_pins_and_secure_mount_preserved(self) -> None:
        self.assertIn("CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D", self.text)
        self.assertIn("809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7", self.text)
        self.assertIn("DORYC34R2", self.text)
        self.assertIn("mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34r2", self.text)
        self.assertIn("python3 -IB", self.text)
        self.assertIn("stops before `apply`", self.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
