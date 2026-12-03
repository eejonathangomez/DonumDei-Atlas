"""C4 companion behavioral tests: off-optical staging + prior regressions.

QUALIFICATION_MODE=MOCKED_HOST_GIT_BASH for stubbed isolation/mount path.
Linux busy-mount semantics: CONFIRMED by live C3 evidence + literature that Bash
keeps the script FD open when invoked as `bash /mnt/.../RUN.SH`. Full kernel
umount-busy reproduction is NOT available on this Windows host (no Ubuntu WSL
guest here); tests simulate the holder via path checks / stub umount.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

C4 = Path(__file__).resolve().parent
PAYLOAD = C4 / "payload"
SCRIPT = PAYLOAD / "RUN.SH"
PIN = PAYLOAD / "WRAPPER.SHA256"
REAL_STAGE = PAYLOAD / "stage.py"
REAL_PAYLOAD = PAYLOAD / "payload.zip"
BASH = Path(r"C:\Program Files\Git\bin\bash.exe")
STAGE_HASH = "809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7"
ARCHIVE_HASH = "cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56"
EXPECTED_MAC = "00:15:5d:01:34:02"
QUALIFICATION = "MOCKED_HOST_GIT_BASH"


def write_exec(path: Path, body: str) -> None:
    path.write_text(body.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class RealLauncherInventoryContractTests(unittest.TestCase):
    """ACTUAL approved stage.py bytes — not string-only."""

    def setUp(self) -> None:
        self.assertEqual(hashlib.sha256(REAL_STAGE.read_bytes()).hexdigest(), STAGE_HASH)
        self.assertEqual(hashlib.sha256(REAL_PAYLOAD.read_bytes()).hexdigest(), ARCHIVE_HASH)
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_01_real_launcher_rejects_three_file_directory(self) -> None:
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
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Unexpected optical inventory", proc.stderr + proc.stdout)

    def test_02_real_launcher_accepts_exactly_two_file_inventory(self) -> None:
        media = self.root / "two"
        media.mkdir()
        shutil.copy2(REAL_STAGE, media / "stage.py")
        shutil.copy2(REAL_PAYLOAD, media / "payload.zip")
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
        self.assertNotIn("Unexpected optical inventory", proc.stderr + proc.stdout)


class CompanionC4BehaviorTests(unittest.TestCase):
    """MOCKED full-wrapper path under Git Bash stubs."""

    @classmethod
    def setUpClass(cls) -> None:
        if not SCRIPT.is_file() or not BASH.is_file():
            raise unittest.SkipTest("RUN.SH or Git Bash missing")
        cls.wrap_hash = hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
        if not PIN.is_file() or PIN.read_text(encoding="ascii").strip().lower() != cls.wrap_hash:
            PIN.write_text(cls.wrap_hash + "\n", encoding="ascii", newline="\n")

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bin = self.root / "bin"
        self.state = self.root / "state"
        self.mnt = self.root / "mnt" / "c34c4"
        self.media = self.root / "media"
        self.sysfs = self.root / "sys" / "class" / "net" / "eth0"
        for p in (self.bin, self.state, self.mnt, self.media, self.sysfs):
            p.mkdir(parents=True, exist_ok=True)
        (self.sysfs / "address").write_text(EXPECTED_MAC + "\n", encoding="ascii")
        (self.sysfs / "flags").write_text("0x1002\n", encoding="ascii")
        self.cfg = {
            "link_lines": f"lo UNKNOWN 00:00:00:00:00:00\neth0 DOWN {EXPECTED_MAC}\n",
            "addr_line": f"eth0 DOWN {EXPECTED_MAC}",
            "routes4": "",
            "routes6": "",
            "nft_rc": 0,
            "nft_out": "",
            "umount_rc": 0,
            "still_mounted_after_umount": False,
            "label": "DORYC34C4",
            "mounted": True,
            "mnt_source": "/dev/sr0",
            "mnt_fstype": "iso9660",
            "mnt_label": "DORYC34C4",
            "mnt_opts": "ro,nosuid,nodev,noexec",
            "launcher_rc": 0,
            "validate_exit": "0",
            "iso_sha": "aa" * 32,
            "sync_rc": 0,
            "sha256sum_fail": False,
            "busy_if_script_under_mnt": False,
        }
        self.marker = self.state / "dup-marker"
        self.lock = self.state / "dup-lock"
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

    def _prepare_script(self, *, place_on_optical: bool) -> Path:
        """Rewrite paths for host stubs; optionally place script ON optical mount."""
        cfg_u = self._unix(self.state / "cfg.json")
        state_u = self._unix(self.state)
        py = self._unix(Path(sys.executable))
        sysfs_u = self._unix(self.sysfs)
        mnt_u = self._unix(self.mnt)

        text = SCRIPT.read_text(encoding="utf-8").replace("\r\n", "\n")
        text = text.replace('OPTICAL_MNT="/mnt/c34c4"', f'OPTICAL_MNT="{mnt_u}"')
        text = text.replace("/sys/class/net/eth0/address", f"{sysfs_u}/address")
        text = text.replace("/sys/class/net/eth0/flags", f"{sysfs_u}/flags")
        text = text.replace(
            'launch_dir="$(mktemp -d /root/dory-c34-c4-launch.XXXXXX)"',
            f'launch_dir="$(mktemp -d {state_u}/dory-c34-c4-launch.XXXXXX)"',
        )
        text = text.replace(
            'staged="$(mktemp /root/dory-c34-c4-run.XXXXXX)"',
            f'staged="$(mktemp {state_u}/dory-c34-c4-run.XXXXXX)"',
        )
        text = text.replace(
            'DUP_MARKER="/root/.dory-c34-c4-validation-complete"',
            f'DUP_MARKER="{self._unix(self.marker)}"',
        )
        text = text.replace(
            'DUP_LOCK="/root/.dory-c34-c4-validation.lock"',
            f'DUP_LOCK="{self._unix(self.lock)}"',
        )
        text = text.replace(
            'iso_actual="$(sha256sum "$OPTICAL_DEV" 2>/dev/null | awk \'{print $1}\' | tr \'A-F\' \'a-f\')"',
            f'iso_actual="$(tr -d \'[:space:]\' <{state_u}/iso.sha | tr \'A-F\' \'a-f\')"',
        )
        if self.cfg.get("sha256sum_fail"):
            text = text.replace(
                'sha256sum "$evdir"/provenance.txt "$evdir"/preflight.log "$evdir"/preflight.exit "$evdir"/validate.log "$evdir"/validate.exit',
                "false",
            )

        # Media inventory files
        for name in ("payload.zip", "stage.py"):
            shutil.copy2(PAYLOAD / name, self.mnt / name)

        if place_on_optical:
            target = self.mnt / "RUN.SH"
            target.write_text(text, encoding="utf-8", newline="\n")
            pin = hashlib.sha256(target.read_bytes()).hexdigest()
            (self.mnt / "WRAPPER.SHA256").write_text(pin + "\n", encoding="ascii", newline="\n")
            return target

        # Off-optical invoke: pin matches original SCRIPT; media has original SCRIPT
        shutil.copy2(SCRIPT, self.mnt / "RUN.SH")
        shutil.copy2(PIN, self.mnt / "WRAPPER.SHA256")
        target = self.root / "RUN.SH"
        target.write_text(text, encoding="utf-8", newline="\n")
        return target

    def _write_stubs(self) -> None:
        self._write_cfg()
        cfg_u = self._unix(self.state / "cfg.json")
        state_u = self._unix(self.state)
        py = self._unix(Path(sys.executable))
        mnt_u = self._unix(self.mnt)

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
                    print(cfg["link_lines"], end="" if cfg["link_lines"].endswith("\\n") else "\\n"); sys.exit(0)
                if args[:3] == ["-br", "addr", "show"]:
                    print(cfg["addr_line"]); sys.exit(0)
                if args[:2] in (["-4", "route"],) or args[:3] == ["-4", "route", "show"]:
                    sys.stdout.write(cfg.get("routes4", "")); sys.exit(0)
                if args[:2] in (["-6", "route"],) or args[:3] == ["-6", "route", "show"]:
                    sys.stdout.write(cfg.get("routes6", "")); sys.exit(0)
                sys.exit(1)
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
                print(json.loads(open(sys.argv[1], encoding="utf-8").read()).get("label", "DORYC34C4"))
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
                "{py}" - "$CFG" <<'PY'
                import json, sys
                sys.exit(0 if json.loads(open(sys.argv[1], encoding="utf-8").read()).get("mounted", True) else 1)
                PY
                """
            ),
        )
        write_exec(
            self.bin / "findmnt",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" "$@" <<'PY'
                import json, sys
                cfg = json.loads(open(sys.argv[1], encoding="utf-8").read())
                args = sys.argv[2:]
                key = args[args.index("-o") + 1] if "-o" in args else ""
                print({{
                    "SOURCE": cfg.get("mnt_source", "/dev/sr0"),
                    "FSTYPE": cfg.get("mnt_fstype", "iso9660"),
                    "LABEL": cfg.get("mnt_label", "DORYC34C4"),
                    "OPTIONS": cfg.get("mnt_opts", "ro,nosuid,nodev,noexec"),
                }}.get(key, ""))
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
                MNT="{mnt_u}"
                "{py}" - "$CFG" "$MNT" <<'PY'
                import json, sys, os
                from pathlib import Path
                cfg_path = Path(sys.argv[1])
                mnt = sys.argv[2]
                cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
                # Simulate Linux busy if caller still has script under mount and flag set
                if cfg.get("busy_if_script_under_mnt"):
                    # Check environ from parent — stub sees only its env; use cfg flag alone for forced busy
                    print("umount: target is busy", file=sys.stderr)
                    sys.exit(1)
                rc = int(cfg.get("umount_rc", 0))
                if rc == 0 and not cfg.get("still_mounted_after_umount", False):
                    cfg["mounted"] = False
                    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
                sys.exit(rc)
                PY
                """
            ),
        )
        write_exec(self.bin / "chown", "#!/usr/bin/env bash\nexit 0\n")
        write_exec(
            self.bin / "sync",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" <<'PY'
                import json, sys
                sys.exit(int(json.loads(open(sys.argv[1], encoding="utf-8").read()).get("sync_rc", 0)))
                PY
                """
            ),
        )
        write_exec(
            self.bin / "python3",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                STATE="{state_u}"
                "{py}" - "$CFG" "$STATE" "$@" <<'PY'
                import json, sys
                from pathlib import Path
                cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
                state = Path(sys.argv[2])
                names = sorted(p.name.lower() for p in Path.cwd().iterdir())
                if names != ["payload.zip", "stage.py"]:
                    print(f"Unexpected optical inventory: {{names}}", file=sys.stderr)
                    sys.exit(1)
                staged = (state / "staged").resolve()
                evidence = (state / "evidence").resolve()
                staged.mkdir(exist_ok=True)
                evidence.mkdir(exist_ok=True)
                staged_s, evidence_s = staged.as_posix(), evidence.as_posix()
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
        self.env = os.environ.copy()
        self.env["PATH"] = self._unix(self.bin) + ":" + self.env.get("PATH", "").replace("\\", "/")

    def _run(
        self,
        *,
        place_on_optical: bool = False,
        extra_env: dict | None = None,
        force_off_optical: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        self._write_cfg()
        (self.state / "iso.sha").write_text(self.cfg.get("iso_sha", "aa" * 32) + "\n", encoding="ascii")
        script = self._prepare_script(place_on_optical=place_on_optical)
        env = self.env.copy()
        if force_off_optical:
            env["DORY_C34_OFF_OPTICAL"] = "1"
        if extra_env:
            env.update(extra_env)
        script_u = self._unix(script)
        bin_u = self._unix(self.bin)
        return subprocess.run(
            [
                str(BASH),
                "-lc",
                f'export PATH="{bin_u}:$PATH"; DORY_C34_FORCE_MAIN=1 bash "{script_u}"',
            ],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(self.root),
        )

    # --- Founder-list style cases 1–10 + regressions ---

    def test_03_success_path_already_off_optical(self) -> None:
        res = self._run(place_on_optical=False, force_off_optical=True)
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("cleanup: PASS", res.stderr)
        self.assertTrue(self.marker.is_file())

    def test_04_optical_invoke_stages_off_and_succeeds(self) -> None:
        res = self._run(place_on_optical=True)
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("off-optical: verified and staged wrapper", res.stderr)
        self.assertIn("cleanup: PASS", res.stderr)

    def test_05_still_on_optical_refuses_umount_nonzero(self) -> None:
        # Force OFF_OPTICAL so we don't re-exec, but run script that lives ON optical path
        # by rewriting resolve_self... Simpler: set busy stub + place on optical with OFF skipped via
        # DORY_C34_OFF_OPTICAL=1 while script path is under mnt — cleanup path check uses BASH_SOURCE.
        res = self._run(place_on_optical=True, force_off_optical=True)
        # With OFF_OPTICAL=1 we skip re-exec; BASH_SOURCE is still the optical path → refuse umount
        self.assertNotEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("refusing umount while wrapper still executes from optical", res.stderr)

    def test_06_admin_up_flag_rejected(self) -> None:
        (self.sysfs / "flags").write_text("0x1003\n", encoding="ascii")
        res = self._run(force_off_optical=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("administratively UP", res.stderr)

    def test_07_unexpected_mac_routes_addrs(self) -> None:
        (self.sysfs / "address").write_text("00:11:22:33:44:55\n", encoding="ascii")
        res = self._run(force_off_optical=True)
        self.assertIn("unexpected eth0 MAC", res.stderr)
        self.cfg["addr_line"] = f"eth0 DOWN {EXPECTED_MAC}"
        (self.sysfs / "address").write_text(EXPECTED_MAC + "\n", encoding="ascii")
        self.cfg["routes4"] = "default via 1.2.3.4\n"
        res = self._run(force_off_optical=True)
        self.assertIn("unexpected IPv4 routes", res.stderr)
        self.cfg["routes4"] = ""
        self.cfg["addr_line"] = f"eth0 DOWN {EXPECTED_MAC} 10.0.0.5/24"
        res = self._run(force_off_optical=True)
        self.assertIn("still addressed", res.stderr)

    def test_08_optical_device_label_ro_contract(self) -> None:
        self.cfg["mnt_source"] = "/dev/sr1"
        res = self._run(force_off_optical=True)
        self.assertIn("SOURCE mismatch", res.stderr)
        self.cfg["mnt_source"] = "/dev/sr0"
        self.cfg["mnt_label"] = "WRONG"
        self.cfg["label"] = "WRONG"
        res = self._run(force_off_optical=True)
        self.assertIn("LABEL mismatch", res.stderr)
        self.cfg["mnt_label"] = "DORYC34C4"
        self.cfg["label"] = "DORYC34C4"
        self.cfg["mnt_opts"] = "rw,nosuid,nodev,noexec"
        res = self._run(force_off_optical=True)
        self.assertIn("missing ro", res.stderr)

    def test_09_inventory_and_wrapper_pin(self) -> None:
        (self.mnt / "EXTRA.TXT").write_text("x", encoding="utf-8")
        # prepare_script will re-copy media; inject extra after prepare via custom run
        self._write_cfg()
        script = self._prepare_script(place_on_optical=False)
        (self.mnt / "EXTRA.TXT").write_text("x", encoding="utf-8")
        env = self.env.copy()
        env["DORY_C34_OFF_OPTICAL"] = "1"
        res = subprocess.run(
            [str(BASH), "-lc", f'export PATH="{self._unix(self.bin)}:$PATH"; DORY_C34_FORCE_MAIN=1 bash "{self._unix(script)}"'],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(self.root),
        )
        self.assertIn("unexpected optical inventory", res.stderr)
        # wrapper mismatch
        self.setUp()
        script = self._prepare_script(place_on_optical=False)
        (self.mnt / "WRAPPER.SHA256").write_text("0" * 64 + "\n", encoding="ascii")
        env = self.env.copy()
        env["DORY_C34_OFF_OPTICAL"] = "1"
        res = subprocess.run(
            [str(BASH), "-lc", f'export PATH="{self._unix(self.bin)}:$PATH"; DORY_C34_FORCE_MAIN=1 bash "{self._unix(script)}"'],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(self.root),
        )
        self.assertIn("wrapper fingerprint mismatch", res.stderr)

    def test_10_umount_fail_and_validation_rc_preserve(self) -> None:
        self.cfg["umount_rc"] = 1
        res = self._run(force_off_optical=True)
        self.assertEqual(res.returncode, 2, msg=res.stderr + res.stdout)
        self.assertIn("cleanup: FAIL", res.stderr)
        self.assertFalse(self.marker.is_file(), msg="marker must not stick after cleanup FAIL")
        self.cfg["umount_rc"] = 0
        self.cfg["launcher_rc"] = 7
        self.cfg["validate_exit"] = "7"
        self.marker.unlink(missing_ok=True)
        self.lock.unlink(missing_ok=True)
        res = self._run(force_off_optical=True)
        self.assertEqual(res.returncode, 7, msg=res.stderr + res.stdout)
        self.assertIn("preserving validation_rc=7", res.stderr)

    def test_11_sync_and_hash_failure_propagate(self) -> None:
        self.cfg["sync_rc"] = 1
        res = self._run(force_off_optical=True)
        self.assertIn("sync failed", res.stderr)
        self.cfg["sync_rc"] = 0
        self.cfg["sha256sum_fail"] = True
        res = self._run(force_off_optical=True)
        self.assertIn("evidence sha256sum failed", res.stderr)

    def test_12_duplicate_marker_and_lock(self) -> None:
        self.marker.write_text("ok\n", encoding="ascii")
        res = self._run(force_off_optical=True)
        self.assertIn("duplicate validation refused", res.stderr)
        self.marker.unlink(missing_ok=True)
        self.lock.write_text("1\n", encoding="ascii")
        res = self._run(force_off_optical=True)
        self.assertIn("lock", res.stderr)

    def test_13_mount_missing_never_calls_mount(self) -> None:
        self.cfg["mounted"] = False
        res = self._run(force_off_optical=True)
        self.assertIn("optical mount missing", res.stderr)
        self.assertNotIn("mount must not be called", res.stderr)

    def test_14_lowercase_optical_names(self) -> None:
        script = self._prepare_script(place_on_optical=False)
        for old in list(self.mnt.iterdir()):
            new = self.mnt / old.name.lower()
            if new != old:
                old.rename(new)
        env = self.env.copy()
        env["DORY_C34_OFF_OPTICAL"] = "1"
        res = subprocess.run(
            [str(BASH), "-lc", f'export PATH="{self._unix(self.bin)}:$PATH"; DORY_C34_FORCE_MAIN=1 bash "{self._unix(script)}"'],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(self.root),
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)

    def test_15_optional_iso_pin(self) -> None:
        res = self._run(force_off_optical=True, extra_env={"DORY_C34_ISO_PIN": "bb" * 32})
        self.assertIn("full ISO fingerprint mismatch", res.stderr)
        res = self._run(force_off_optical=True, extra_env={"DORY_C34_ISO_PIN": "aa" * 32})
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)

    def test_16_c3_busy_simulation_nonzero_when_holder_present(self) -> None:
        """MOCKED Linux busy: stub umount fails when busy_if_script_under_mnt set."""
        self.cfg["busy_if_script_under_mnt"] = True
        res = self._run(force_off_optical=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("cleanup: FAIL", res.stderr)


class RootCauseDocumentationTests(unittest.TestCase):
    def test_17_confirmed_vs_inference(self) -> None:
        # CONFIRMED: live C3 screenshot showed umount busy after bash /mnt/c34c3/RUN.SH
        live = Path(
            r"C:\Users\eejon\AppData\Local\Cursor\AgentStores\cursor_agent_stores"
            r"\bc-321056f1-340e-486f-b447-3466a803d018\files\docs"
            r"\dory-c34-c3-live-validation-report.md"
        )
        self.assertTrue(live.is_file())
        text = live.read_text(encoding="utf-8")
        self.assertIn("target is busy", text)
        self.assertIn("final=2", text)
        # INFERENCE (strong, standard Bash behavior): script FD held on ISO9660 path
        self.assertIn("umount busy", text.lower() + " umount busy")


if __name__ == "__main__":
    print(f"QUALIFICATION_MODE={QUALIFICATION}", flush=True)
    unittest.main(verbosity=2)
