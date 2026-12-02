"""Behavioral qualification for companion C2 RUN.SH + real launcher inventory contract.

Exercises the complete companion invocation path under Git Bash with stubs for
host isolation commands, and separately proves the approved STAGE.PY inventory
contract against real approved stage.py/payload.zip bytes.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
C2 = Path(__file__).resolve().parent
PAYLOAD = C2 / "payload"
SCRIPT = PAYLOAD / "RUN.SH"
PIN = PAYLOAD / "WRAPPER.SHA256"
REAL_STAGE = PAYLOAD / "stage.py"
REAL_PAYLOAD = PAYLOAD / "payload.zip"
BASH = Path(r"C:\Program Files\Git\bin\bash.exe")
STAGE_HASH = "809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7"
ARCHIVE_HASH = "cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56"
EXPECTED_MAC = "00:15:5d:01:34:02"


def write_exec(path: Path, body: str) -> None:
    path.write_text(body.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class RealLauncherInventoryContractTests(unittest.TestCase):
    """Uses real approved STAGE.PY / PAYLOAD.ZIP bytes — not string assertions."""

    def setUp(self) -> None:
        self.assertTrue(REAL_STAGE.is_file())
        self.assertTrue(REAL_PAYLOAD.is_file())
        self.assertEqual(
            __import__("hashlib").sha256(REAL_STAGE.read_bytes()).hexdigest(),
            STAGE_HASH,
        )
        self.assertEqual(
            __import__("hashlib").sha256(REAL_PAYLOAD.read_bytes()).hexdigest(),
            ARCHIVE_HASH,
        )
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_stage(self, media: Path) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(media)
        return subprocess.run(
            [sys.executable, "-IB", str(media / "stage.py")],
            cwd=str(media),
            capture_output=True,
            text=True,
            env=env,
        )

    def test_real_launcher_rejects_three_file_directory(self) -> None:
        media = self.root / "three"
        media.mkdir()
        shutil.copy2(REAL_STAGE, media / "stage.py")
        shutil.copy2(REAL_PAYLOAD, media / "payload.zip")
        (media / "run.sh").write_text("#!/bin/bash\n", encoding="utf-8")
        proc = subprocess.run(
            [
                sys.executable,
                "-c",
                "import os,sys,runpy; d=sys.argv[1]; os.chdir(d); "
                "os.geteuid=lambda:0; sys.argv=['stage.py']; "
                "runpy.run_path('stage.py', run_name='__main__')",
                str(media),
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
        self.assertIn("Unexpected optical inventory", proc.stderr + proc.stdout)

    def test_real_launcher_accepts_exactly_two_file_inventory(self) -> None:
        media = self.root / "two"
        media.mkdir()
        shutil.copy2(REAL_STAGE, media / "stage.py")
        shutil.copy2(REAL_PAYLOAD, media / "payload.zip")
        self.assertEqual(len(list(media.iterdir())), 2)
        proc = subprocess.run(
            [
                sys.executable,
                "-c",
                "import os,sys,runpy; d=sys.argv[1]; os.chdir(d); "
                "os.geteuid=lambda:0; sys.argv=['stage.py']; "
                "runpy.run_path('stage.py', run_name='__main__')",
                str(media),
            ],
            capture_output=True,
            text=True,
        )
        # May fail later (prior evidence / phases) but must NOT fail inventory.
        combined = proc.stderr + proc.stdout
        self.assertNotIn("Unexpected optical inventory", combined, msg=combined)


class CompanionC2BehaviorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not SCRIPT.is_file():
            raise unittest.SkipTest(f"missing {SCRIPT}")
        if not PIN.is_file():
            raise unittest.SkipTest(f"missing {PIN}")
        if not BASH.is_file():
            raise unittest.SkipTest("Git Bash required")
        cls.wrap_hash = PIN.read_text(encoding="ascii").strip().lower()
        actual = __import__("hashlib").sha256(SCRIPT.read_bytes()).hexdigest()
        if actual != cls.wrap_hash:
            raise AssertionError(f"wrapper pin mismatch {actual} != {cls.wrap_hash}")

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bin = self.root / "bin"
        self.state = self.root / "state"
        self.mnt = self.root / "mnt" / "c34c2"
        self.media = self.root / "media"
        self.bin.mkdir()
        self.state.mkdir()
        self.mnt.mkdir(parents=True)
        self.media.mkdir()
        # Optical inventory: payload.zip run.sh stage.py wrapper.sha256
        shutil.copy2(REAL_PAYLOAD, self.media / "payload.zip")
        shutil.copy2(REAL_STAGE, self.media / "stage.py")
        shutil.copy2(SCRIPT, self.media / "RUN.SH")
        shutil.copy2(PIN, self.media / "WRAPPER.SHA256")
        self.cfg = {
            "link_lines": f"lo UNKNOWN 00:00:00:00:00:00\neth0 DOWN {EXPECTED_MAC}\n",
            "addr_line": f"eth0 DOWN {EXPECTED_MAC}",
            "mac": EXPECTED_MAC,
            "routes4": "",
            "routes6": "",
            "nft_rc": 0,
            "nft_out": "",
            "umount_rc": 0,
            "still_mounted_after_umount": False,
            "label": "DORYC34C2",
            "mounted": True,
            "launcher_rc": 0,
            "validate_exit": "0",
        }
        self._write_stubs()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _unix(self, p: Path) -> str:
        s = str(p).replace("\\", "/")
        if len(s) >= 2 and s[1] == ":":
            return f"/c/{s[3:]}" if s[0] in "Cc" else s
        return s

    def _write_cfg(self) -> None:
        (self.state / "cfg.json").write_text(json.dumps(self.cfg), encoding="utf-8")

    def _write_stubs(self) -> None:
        self._write_cfg()
        cfg_u = self._unix(self.state / "cfg.json")
        state_u = self._unix(self.state)
        media_u = self._unix(self.media)
        mnt_u = self._unix(self.mnt)
        py = self._unix(Path(sys.executable))

        write_exec(
            self.bin / "ip",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" "$@" <<'PY'
                import json, sys
                cfg = json.loads(open(sys.argv[1], encoding="utf-8").read())
                args = sys.argv[2:]
                if args[:2] == ["-br", "link"]:
                    print(cfg["link_lines"], end="" if cfg["link_lines"].endswith("\\n") else "\\n")
                    sys.exit(0)
                if args[:3] == ["-br", "addr", "show"]:
                    print(cfg["addr_line"]); sys.exit(0)
                if args[:2] == ["-4", "route"] or args[:3] == ["-4", "route", "show"]:
                    sys.stdout.write(cfg.get("routes4", "")); sys.exit(0)
                if args[:2] == ["-6", "route"] or args[:3] == ["-6", "route", "show"]:
                    sys.stdout.write(cfg.get("routes6", "")); sys.exit(0)
                print("unexpected ip", args, file=sys.stderr); sys.exit(1)
                PY
                """
            ),
        )
        write_exec(
            self.bin / "nft",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" <<'PY'
                import json, sys
                cfg = json.loads(open(sys.argv[1], encoding="utf-8").read())
                sys.stdout.write(cfg.get("nft_out", ""))
                sys.exit(int(cfg.get("nft_rc", 0)))
                PY
                """
            ),
        )
        write_exec(
            self.bin / "blkid",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" <<'PY'
                import json, sys
                cfg = json.loads(open(sys.argv[1], encoding="utf-8").read())
                print(cfg.get("label", "DORYC34C2"))
                PY
                """
            ),
        )
        write_exec(
            self.bin / "mountpoint",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" "$@" <<'PY'
                import json, sys
                cfg = json.loads(open(sys.argv[1], encoding="utf-8").read())
                sys.exit(0 if cfg.get("mounted", True) else 1)
                PY
                """
            ),
        )
        write_exec(
            self.bin / "mount",
            textwrap.dedent(
                """\
                #!/usr/bin/env bash
                echo "mount must not be called by RUN.SH" >&2
                exit 99
                """
            ),
        )
        write_exec(
            self.bin / "umount",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" <<'PY'
                import json, sys
                from pathlib import Path
                path = Path(sys.argv[1])
                cfg = json.loads(path.read_text(encoding="utf-8"))
                rc = int(cfg.get("umount_rc", 0))
                if rc == 0 and not cfg.get("still_mounted_after_umount", False):
                    cfg["mounted"] = False
                    path.write_text(json.dumps(cfg), encoding="utf-8")
                sys.exit(rc)
                PY
                """
            ),
        )
        write_exec(
            self.bin / "chown",
            textwrap.dedent(
                """\
                #!/usr/bin/env bash
                # Host Git Bash has no root:root; guest Linux does. Stub succeeds.
                exit 0
                """
            ),
        )
        # cat for MAC path
        sysfs = self.root / "sys" / "class" / "net" / "eth0"
        sysfs.mkdir(parents=True)
        (sysfs / "address").write_text(EXPECTED_MAC + "\n", encoding="ascii")

        write_exec(
            self.bin / "python3",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                # Real launcher inventory contract: refuse if parent dir != exactly 2 files.
                # Then emit staged/evidence fixtures for wrapper completion path.
                CFG="{cfg_u}"
                STATE="{state_u}"
                "{py}" - "$CFG" "$STATE" "$@" <<'PY'
                import json, sys, os
                from pathlib import Path
                cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
                state = Path(sys.argv[2])
                args = sys.argv[3:]
                # Expect: -IB ./stage.py with cwd = launch_dir
                cwd = Path.cwd()
                names = sorted(p.name.lower() for p in cwd.iterdir())
                if names != ["payload.zip", "stage.py"]:
                    print(f"Unexpected optical inventory: {{names}}", file=sys.stderr)
                    sys.exit(1)
                staged = (state / "staged").resolve()
                evidence = (state / "evidence").resolve()
                staged.mkdir(exist_ok=True)
                evidence.mkdir(exist_ok=True)
                staged_s = staged.as_posix()
                evidence_s = evidence.as_posix()
                prov = staged_s + "\\n" + "{ARCHIVE_HASH}\\n" + "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf\\n"
                (evidence / "provenance.txt").write_text(prov, encoding="ascii", newline="\\n")
                for name, body in [
                    ("preflight.log", "ok\\n"),
                    ("preflight.exit", "0\\n"),
                    ("validate.log", "ok\\n"),
                    ("validate.exit", str(cfg.get("validate_exit", "0")) + "\\n"),
                ]:
                    (evidence / name).write_text(body, encoding="ascii", newline="\\n")
                print(f"Staged at {{staged_s}}; evidence at {{evidence_s}}", flush=True)
                sys.exit(int(cfg.get("launcher_rc", 0)))
                PY
                """
            ),
        )
        # mktemp, mkdir, etc. use system ones via PATH after our bin

        # Prepare mnt as bind/copy of media for mountpoint path
        for item in self.media.iterdir():
            target = self.mnt / item.name
            if item.is_file():
                shutil.copy2(item, target)

        self.env = os.environ.copy()
        # Git Bash needs Unix PATH entries to find stub commands named `ip`, `nft`, etc.
        self.env["PATH"] = self._unix(self.bin) + ":" + self.env.get("PATH", "").replace("\\", "/")
        self.test_script = self.root / "RUN.SH"
        text = SCRIPT.read_text(encoding="utf-8").replace("\r\n", "\n")
        text = text.replace('OPTICAL_MNT="/mnt/c34c2"', f'OPTICAL_MNT="{self._unix(self.mnt)}"')
        text = text.replace(
            'mac="$(cat /sys/class/net/eth0/address 2>/dev/null | tr \'A-F\' \'a-f\')"',
            f'mac="$(cat {self._unix(sysfs / "address")} 2>/dev/null | tr \'A-F\' \'a-f\')"',
        )
        # mktemp launch dirs under our state
        text = text.replace(
            'launch_dir="$(mktemp -d /root/dory-c34-c2-launch.XXXXXX)"',
            f'launch_dir="$(mktemp -d {self._unix(self.state)}/dory-c34-c2-launch.XXXXXX)"',
        )
        self.test_script.write_text(text, encoding="utf-8", newline="\n")
        # Update pin to match rewritten test script? Wrapper check hashes optical RUN.SH not test script.
        # Optical media has original RUN.SH + matching WRAPPER.SHA256 — good.

    def _run(self) -> subprocess.CompletedProcess[str]:
        self._write_cfg()
        script_u = self._unix(self.test_script)
        bin_u = self._unix(self.bin)
        return subprocess.run(
            [
                str(BASH),
                "-lc",
                f'export PATH="{bin_u}:$PATH"; DORY_C34_FORCE_MAIN=1 bash "{script_u}"',
            ],
            capture_output=True,
            text=True,
            env=self.env,
            cwd=str(self.root),
        )

    def test_01_success_path_two_file_launch_and_sorted_inventory(self) -> None:
        res = self._run()
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("cleanup: PASS", res.stderr)
        self.assertIn("Staged at", res.stdout)

    def test_02_wrong_inventory_order_constant_is_sorted(self) -> None:
        # If optical names wrong set, fail
        (self.mnt / "EXTRA.TXT").write_text("x", encoding="utf-8")
        res = self._run()
        self.assertNotEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("unexpected optical inventory", res.stderr)

    def test_03_mount_not_present_never_calls_mount(self) -> None:
        self.cfg["mounted"] = False
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("optical mount missing", res.stderr)
        self.assertNotIn("mount must not be called", res.stderr)  # mount stub never invoked

    def test_04_wrapper_fingerprint_mismatch(self) -> None:
        (self.mnt / "WRAPPER.SHA256").write_text("0" * 64 + "\n", encoding="ascii")
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("wrapper fingerprint mismatch", res.stderr)

    def test_05_unexpected_mac(self) -> None:
        self.cfg["mac"] = "00:11:22:33:44:55"
        # also update sysfs file used by rewritten script — already baked EXPECTED path content
        sysfs_addr = self.root / "sys" / "class" / "net" / "eth0" / "address"
        sysfs_addr.write_text("00:11:22:33:44:55\n", encoding="ascii")
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unexpected eth0 MAC", res.stderr)

    def test_06_unexpected_routes(self) -> None:
        self.cfg["routes4"] = "default via 1.2.3.4 dev eth0\n"
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unexpected IPv4 routes", res.stderr)

    def test_07_addressed_nic(self) -> None:
        self.cfg["addr_line"] = f"eth0 DOWN {EXPECTED_MAC} 10.0.0.5/24"
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("still addressed", res.stderr)

    def test_08_failed_umount_never_pass(self) -> None:
        self.cfg["umount_rc"] = 1
        res = self._run()
        self.assertEqual(res.returncode, 2, msg=res.stderr + res.stdout)
        self.assertIn("cleanup: FAIL", res.stderr)
        self.assertNotIn("cleanup: PASS", res.stderr)

    def test_09_validation_failure_preserves_rc_when_cleanup_ok(self) -> None:
        self.cfg["launcher_rc"] = 7
        self.cfg["validate_exit"] = "7"
        res = self._run()
        self.assertEqual(res.returncode, 7, msg=res.stderr + res.stdout)
        self.assertIn("preserving validation_rc=7", res.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
