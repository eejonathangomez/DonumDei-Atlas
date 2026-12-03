"""Behavioral qualification for guest_r2_validate.sh with synthetic command fixtures.

Executes the actual shell logic under Git Bash with stubbed ip/nft/mount/umount/
python3/etc. Does NOT substitute README string assertions for behavior.
Approved R2 ISO/launcher artifacts are never modified.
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

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(__file__).resolve().parent / "guest_r2_validate.sh"
BASH = Path(r"C:\Program Files\Git\bin\bash.exe")
STAGE_HASH = "809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7"


def write_exec(path: Path, body: str) -> None:
    path.write_text(body.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    mode = path.stat().st_mode
    path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class GuestR2ValidateBehaviorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.assertTrue(SCRIPT.is_file(), f"missing {SCRIPT}")
        cls.assertTrue(BASH.is_file(), "Git Bash required for behavioral shell tests")

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bin = self.root / "bin"
        self.state = self.root / "state"
        self.mnt = self.root / "mnt" / "c34r2"
        self.media = self.root / "media"
        self.bin.mkdir()
        self.state.mkdir()
        self.mnt.mkdir(parents=True)
        self.media.mkdir()
        (self.media / "payload.zip").write_bytes(b"payload")
        stage = self.media / "stage.py"
        stage.write_text("# fixture stage\n", encoding="utf-8")
        # sha256sum -c needs the file to match STAGE_HASH — write exact bytes via hash override stub.
        self.cfg = {
            "link_lines": "lo UNKNOWN 00:00:00:00:00:00\neth0 DOWN 00:15:5d:01:34:02\n",
            "addr_line": "eth0 DOWN 00:15:5d:01:34:02",
            "nft_rc": 0,
            "nft_out": "",
            "umount_rc": 0,
            "still_mounted_after_umount": False,
            "launcher_rc": 0,
            "validate_exit": "0",
        }
        self._write_stubs()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _write_cfg(self) -> None:
        (self.state / "cfg.json").write_text(json.dumps(self.cfg), encoding="utf-8")

    def _write_stubs(self) -> None:
        self._write_cfg()
        cfg_u = self._unix(self.state / "cfg.json")
        state_u = self._unix(self.state)
        media_u = self._unix(self.media)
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
                    print(cfg["addr_line"])
                    sys.exit(0)
                print("unexpected ip args", args, file=sys.stderr)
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
                if cfg.get("nft_out") and not str(cfg.get("nft_out")).endswith("\\n"):
                    sys.stdout.write("\\n")
                sys.exit(int(cfg.get("nft_rc", 0)))
                PY
                """
            ),
        )
        write_exec(
            self.bin / "blkid",
            textwrap.dedent(
                """\
                #!/usr/bin/env bash
                echo DORYC34R2
                exit 0
                """
            ),
        )
        write_exec(
            self.bin / "mount",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                # Fake optical mount by populating mountpoint from fixture media.
                DEST="${{@: -1}}"
                mkdir -p "$DEST"
                cp -f "{media_u}/payload.zip" "$DEST/payload.zip"
                cp -f "{media_u}/stage.py" "$DEST/stage.py"
                echo mounted > "{state_u}/mounted"
                exit 0
                """
            ),
        )
        write_exec(
            self.bin / "umount",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                "{py}" - "$CFG" "{state_u}" <<'PY'
                import json, sys
                from pathlib import Path
                cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
                state = Path(sys.argv[2])
                rc = int(cfg.get("umount_rc", 0))
                if rc == 0 and not cfg.get("still_mounted_after_umount"):
                    (state / "mounted").unlink(missing_ok=True)
                sys.exit(rc)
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
                "{py}" - "$CFG" "{state_u}" <<'PY'
                import json, sys
                from pathlib import Path
                cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
                state = Path(sys.argv[2])
                if cfg.get("still_mounted_after_umount"):
                    sys.exit(0)  # still a mountpoint
                if (state / "mounted").exists():
                    sys.exit(0)
                sys.exit(1)
                PY
                """
            ),
        )
        write_exec(
            self.bin / "sha256sum",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                # Accept the pinned STAGE hash for any checked path in fixtures.
                if [ "$1" = "-c" ] || [ "$1" = "--check" ]; then
                  while IFS= read -r line; do
                    hash="${{line%% *}}"
                    if [ "$hash" != "{STAGE_HASH}" ]; then
                      echo "sha256sum: FAILED" >&2
                      exit 1
                    fi
                  done
                  echo "stage.py: OK"
                  exit 0
                fi
                # Passthrough-ish for evidence fingerprint printing.
                for f in "$@"; do
                  echo "deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef  $f"
                done
                exit 0
                """
            ),
        )
        write_exec(
            self.bin / "python3",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                CFG="{cfg_u}"
                STATE_WIN="{str(self.state).replace(chr(92), '/')}"
                "{py}" - "$CFG" "$STATE_WIN" <<'PY'
                import json, sys
                from pathlib import Path
                cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
                state = Path(sys.argv[2])
                staged = (state / "staged").resolve()
                evidence = (state / "evidence").resolve()
                staged.mkdir(exist_ok=True)
                evidence.mkdir(exist_ok=True)
                staged_s = staged.as_posix()
                evidence_s = evidence.as_posix()
                prov = (
                    staged_s + "\\n"
                    + "cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56\\n"
                    + "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf\\n"
                )
                (evidence / "provenance.txt").write_text(prov, encoding="ascii", newline="\\n")
                (evidence / "preflight.log").write_text("ok\\n", encoding="utf-8", newline="\\n")
                (evidence / "preflight.exit").write_text("0\\n", encoding="ascii", newline="\\n")
                (evidence / "validate.log").write_text("ok\\n", encoding="utf-8", newline="\\n")
                (evidence / "validate.exit").write_text(str(cfg.get("validate_exit", "0")) + "\\n", encoding="ascii", newline="\\n")
                print(f"Staged at {{staged_s}}; evidence at {{evidence_s}}", flush=True)
                sys.exit(int(cfg.get("launcher_rc", 0)))
                PY
                """
            ),
        )
        # Ensure common utilities remain available via system PATH after our bin.
        for name in ("mkdir", "ls", "find", "tr", "sort", "mktemp", "cat", "grep", "tail", "cmp", "sync", "awk", "sed", "wc", "printf", "echo", "cp", "true", "false"):
            # Prefer Git usr/bin tools via later PATH; stubs not required.
            pass

    def _unix(self, path: Path) -> str:
        # Git Bash accepts /c/... paths more reliably than Windows PATH separators.
        p = path.resolve().as_posix()
        if len(p) >= 2 and p[1] == ":":
            return f"/{p[0].lower()}{p[2:]}"
        return p

    def _run(self) -> subprocess.CompletedProcess[str]:
        self._write_cfg()
        local_script = self.root / "guest_r2_validate.sh"
        text = SCRIPT.read_text(encoding="utf-8").replace("/mnt/c34r2", self._unix(self.mnt))
        local_script.write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
        bin_unix = self._unix(self.bin)
        script_unix = self._unix(local_script)
        # Force fixture stubs ahead of Git coreutils; use Unix PATH separators for bash.
        cmd = (
            f'export PATH="{bin_unix}:/usr/bin:/bin"; '
            f'export DORY_C34_FORCE_MAIN=1; '
            f'bash "{script_unix}"'
        )
        return subprocess.run(
            [str(BASH), "-lc", cmd],
            capture_output=True,
            text=True,
            cwd=str(self.root),
        )

    def test_01_successful_execution(self) -> None:
        res = self._run()
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("preserving validation_rc=0", res.stderr)
        self.assertFalse((self.state / "mounted").exists())

    def test_02_unexpected_nic(self) -> None:
        self.cfg["link_lines"] = "lo UNKNOWN\neth0 DOWN\neth1 DOWN\n"
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unexpected physical NIC", res.stderr)

    def test_03_addressed_nic(self) -> None:
        self.cfg["addr_line"] = "eth0 DOWN 00:15:5d:01:34:02 172.31.253.1/30"
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("still addressed", res.stderr)

    def test_04_active_nic(self) -> None:
        self.cfg["link_lines"] = "lo UNKNOWN\neth0 UP\n"
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("not administratively DOWN", res.stderr)

    def test_05_failed_nft_command(self) -> None:
        self.cfg["nft_rc"] = 1
        self.cfg["nft_out"] = ""
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("nft list tables failed", res.stderr)

    def test_06_unexpected_firewall_table(self) -> None:
        self.cfg["nft_out"] = "table inet dory_pilot\n"
        res = self._run()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unexpected nftables tables", res.stderr)

    def test_07_validation_failure_preserves_nonzero_when_cleanup_ok(self) -> None:
        self.cfg["launcher_rc"] = 1
        self.cfg["validate_exit"] = "1"
        res = self._run()
        self.assertEqual(res.returncode, 1, msg=res.stderr + res.stdout)
        self.assertIn("preserving validation_rc=1", res.stderr)
        self.assertNotIn("cleanup: FAIL", res.stderr)

    def test_08_failed_unmount_never_pass(self) -> None:
        self.cfg["umount_rc"] = 1
        res = self._run()
        self.assertEqual(res.returncode, 2, msg=res.stderr + res.stdout)
        self.assertIn("umount", res.stderr)
        self.assertIn("failed", res.stderr)
        self.assertIn("cleanup: FAIL", res.stderr)
        self.assertIn("final=2", res.stderr)

    def test_09_cleanup_isolation_failure_after_validation_never_pass(self) -> None:
        # Succeed through validation, then break isolation for cleanup by flipping addr after launch.
        # Simulate by making nft fail only on calls after a marker file exists.
        write_exec(
            self.bin / "nft",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                STATE="{self._unix(self.state)}"
                if [ -f "$STATE/evidence/validate.exit" ]; then
                  echo "nft boom" >&2
                  exit 1
                fi
                exit 0
                """
            ),
        )
        res = self._run()
        self.assertEqual(res.returncode, 3, msg=res.stderr + res.stdout)
        self.assertIn("cleanup: FAIL", res.stderr)
        self.assertIn("isolation_rc=", res.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
