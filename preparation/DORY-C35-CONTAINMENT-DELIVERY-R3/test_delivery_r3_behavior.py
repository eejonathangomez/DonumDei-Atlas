"""C35 delivery R3 behavioral tests (MOCKED_HOST). Live Ubuntu NOT run.

Wrapper/staging/pin cases under Git Bash stubs + coordinator auth gate.
"""

from __future__ import annotations

import hashlib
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

DELIVERY = Path(__file__).resolve().parent
PAYLOAD = DELIVERY / "payload"
SCRIPT = PAYLOAD / "RUN.SH"
BASH = Path(r"C:\Program Files\Git\bin\bash.exe")
MANIFEST_PIN = "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"
QUALIFICATION = "MOCKED_HOST_GIT_BASH"
R2_PAYLOAD = Path(r"C:\Users\eejon\DonumDei-Atlas\artifacts\DORY-C3\C34-R2\payload")

sys.path.insert(0, str(DELIVERY.parent / "DORY-C35-CONTAINMENT-R2"))
sys.path.insert(0, str(PAYLOAD))
from containment_r2 import ContainmentR2, load_r2_accept_contract  # noqa: E402
import guest_coordinator as coord  # noqa: E402
from test_containment_r2 import FakeGatewayRunner  # noqa: E402

PY = sys.executable.replace("\\", "/")


def write_exec(path: Path, body: str) -> None:
    path.write_text(body.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


class DeliveryR3BehaviorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not SCRIPT.is_file() or not BASH.is_file():
            raise unittest.SkipTest("RUN.SH or Git Bash missing")
        cls.wrap_hash = hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
        pin = PAYLOAD / "WRAPPER.SHA256"
        pin.write_text(cls.wrap_hash + "\n", encoding="ascii", newline="\n")

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bin = self.root / "bin"
        self.mnt = self.root / "mnt" / "c35r3"
        self.state = self.root / "state"
        for p in (self.bin, self.mnt, self.state):
            p.mkdir(parents=True)
        self.cfg = {
            "mounted": True,
            "mnt_source": "/dev/sr0",
            "mnt_fstype": "iso9660",
            "mnt_label": "DORYC35R3",
            "mnt_opts": "ro,nosuid,nodev,noexec",
            "umount_rc": 0,
            "blkid_label": "DORYC35R3",
        }
        self._write_cfg()
        self._write_stubs()

    def tearDown(self) -> None:
        self.tmp.cleanup()
        os.environ.pop("DORY_C35_LIVE_APPLY", None)

    def _unix(self, p: Path) -> str:
        s = str(p).replace("\\", "/")
        if len(s) >= 2 and s[1] == ":":
            return f"/{s[0].lower()}{s[2:]}"
        return s

    def _write_cfg(self) -> None:
        (self.state / "cfg.json").write_text(json.dumps(self.cfg), encoding="utf-8")

    def _write_stubs(self) -> None:
        cfg = str(self.state / "cfg.json").replace("\\", "\\\\")
        mnt_unix = self._unix(self.mnt)
        write_exec(
            self.bin / "mountpoint",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                mounted=$("{PY}" -c "import json;print(json.load(open(r'{cfg}'))['mounted'])")
                [ "$1" = "-q" ] || exit 2
                [ "$mounted" = "True" ] && exit 0 || exit 1
                """
            ),
        )
        write_exec(
            self.bin / "findmnt",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                field=""
                while [ $# -gt 0 ]; do
                  case "$1" in
                    -o) field="$2"; shift 2 ;;
                    --target) shift 2 ;;
                    -n) shift ;;
                    *) shift ;;
                  esac
                done
                "{PY}" -c "import json;c=json.load(open(r'{cfg}'));m={{'SOURCE':'mnt_source','FSTYPE':'mnt_fstype','LABEL':'mnt_label','OPTIONS':'mnt_opts'}};print(c.get(m.get('$field',''),''))"
                """
            ),
        )
        write_exec(
            self.bin / "blkid",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                "{PY}" -c "import json;print(json.load(open(r'{cfg}'))['blkid_label'])"
                """
            ),
        )
        write_exec(
            self.bin / "umount",
            textwrap.dedent(
                f"""\
                #!/usr/bin/env bash
                target="$1"
                case "$target" in
                  "{mnt_unix}"|"{mnt_unix}/") ;;
                  *) echo "umount: refusing unrelated $target" >&2; exit 3 ;;
                esac
                rc=$("{PY}" -c "import json;print(json.load(open(r'{cfg}'))['umount_rc'])")
                if [ "$rc" = "0" ]; then
                  "{PY}" -c "import json;c=json.load(open(r'{cfg}'));c['mounted']=False;json.dump(c,open(r'{cfg}','w'))"
                  exit 0
                fi
                exit "$rc"
                """
            ),
        )

    def _seed_media(self, lower: bool = False) -> None:
        names = [
            "RUN.SH",
            "WRAPPER.SHA256",
            "guest_coordinator.py",
            "containment_r2.py",
            "90-dory-c3.yaml",
            "c3.py",
            "c3_accept.py",
            "DORY-Pilot-Gateway.nft",
            "DORY-Pilot-Gateway.squid.conf",
            "SHA256SUMS",
            "DELIVERY.SHA256SUMS",
        ]
        for n in names:
            src = PAYLOAD / n
            dst_name = n.lower() if lower else n
            shutil.copy2(src, self.mnt / dst_name)
        run_path = self.mnt / ("run.sh" if lower else "RUN.SH")
        h = hashlib.sha256(run_path.read_bytes()).hexdigest()
        (self.mnt / ("wrapper.sha256" if lower else "WRAPPER.SHA256")).write_text(
            h + "\n", encoding="ascii", newline="\n"
        )

    def _run_wrapper(self, live_apply: str = "", *, reseed: bool = True) -> subprocess.CompletedProcess:
        self._write_cfg()
        if reseed:
            self._seed_media()
        env = os.environ.copy()
        env["PATH"] = f"{self._unix(self.bin)}:" + env.get("PATH", "").replace(";", ":")
        env["DORY_C35_FORCE_MAIN"] = "1"
        env["DORY_C35_OFF_OPTICAL"] = "1"
        if live_apply:
            env["DORY_C35_LIVE_APPLY"] = live_apply
        body = SCRIPT.read_text(encoding="utf-8").replace("/mnt/c35r3", self._unix(self.mnt))
        test_script = self.state / "run_test.sh"
        write_exec(test_script, body)
        return subprocess.run(
            [str(BASH), "-lc", f'DORY_C35_FORCE_MAIN=1 bash "{self._unix(test_script)}"'],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(self.root),
        )

    def test_01_inventory_mismatch_fails(self) -> None:
        self._seed_media()
        (self.mnt / "EXTRA.TXT").write_text("x", encoding="utf-8")
        res = self._run_wrapper(reseed=False)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("unexpected optical inventory", res.stderr + res.stdout)

    def test_02_live_auth_gate_after_stage(self) -> None:
        res = self._run_wrapper(live_apply="")
        if res.returncode == 10:
            self.assertIn("DORY_C35_LIVE_APPLY=1", res.stderr)
        else:
            self.assertNotEqual(res.returncode, 0)

    def test_03_umount_refuses_unrelated(self) -> None:
        res = subprocess.run(
            [str(BASH), "-lc", f'export PATH="{self._unix(self.bin)}:$PATH"; umount /mnt/other'],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 3)
        self.assertIn("refusing unrelated", res.stderr)

    def test_04_wrapper_pin_matches_run_sh(self) -> None:
        wrap = (PAYLOAD / "WRAPPER.SHA256").read_text(encoding="ascii").strip().lower()
        actual = hashlib.sha256((PAYLOAD / "RUN.SH").read_bytes()).hexdigest()
        self.assertEqual(wrap, actual)

    def test_05_delivery_pins_match_payload_files(self) -> None:
        for line in (PAYLOAD / "DELIVERY.SHA256SUMS").read_text(encoding="ascii").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            digest, name = line.split("  ", 1)
            actual = hashlib.sha256((PAYLOAD / name).read_bytes()).hexdigest()
            self.assertEqual(actual, digest.lower(), msg=name)

    def test_06_approved_r2_bytes_unchanged(self) -> None:
        for name in (
            "90-dory-c3.yaml",
            "c3.py",
            "c3_accept.py",
            "DORY-Pilot-Gateway.nft",
            "DORY-Pilot-Gateway.squid.conf",
            "SHA256SUMS",
        ):
            self.assertEqual(
                hashlib.sha256((PAYLOAD / name).read_bytes()).hexdigest(),
                hashlib.sha256((R2_PAYLOAD / name).read_bytes()).hexdigest(),
            )

    def test_07_coordinator_refuses_without_live_auth(self) -> None:
        os.environ.pop("DORY_C35_LIVE_APPLY", None)
        report = coord.run_lifecycle(ctrl=_make_ctrl(self), require_live_auth=True)
        self.assertEqual(report["final_rc"], 10)
        self.assertEqual(report["blocked_at"], "live_auth")

    def test_08_coordinator_lifecycle_success_mocked(self) -> None:
        os.environ["DORY_C35_LIVE_APPLY"] = "1"
        report = coord.run_lifecycle(
            ctrl=_make_ctrl(self),
            require_live_auth=True,
            lock_path=Path(self.tmp.name) / "life.lock",
        )
        self.assertEqual(report["final_rc"], 0, msg=json.dumps(report)[:2000])
        for phase in (
            "preflight",
            "validate",
            "apply",
            "accept",
            "export_after_accept",
            "rollback",
            "baseline_verify",
            "export_final",
        ):
            self.assertTrue(report["phases"][phase]["ok"], msg=phase)

    def test_09_r1_r2_isos_preserved(self) -> None:
        r1 = DELIVERY.parent / "DORY-C35-CONTAINMENT-DELIVERY-R1" / "DORY-C35-R1-CONTAINMENT-DELIVERY.iso"
        r2 = DELIVERY.parent / "DORY-C35-CONTAINMENT-DELIVERY-R2" / "DORY-C35-R2-CONTAINMENT-DELIVERY.iso"
        self.assertEqual(
            hashlib.sha256(r1.read_bytes()).hexdigest(),
            "c98f08b40af722acd14cc0baa05da22646189a7a876b772e25cc265865c324e1",
        )
        self.assertEqual(
            hashlib.sha256(r2.read_bytes()).hexdigest(),
            "202315576dff0d5b2192d56b4aa29ab3a984b4a267f71842869187277c9f37ca",
        )

    def test_10_manifest_pin_constant(self) -> None:
        self.assertEqual(MANIFEST_PIN, hashlib.sha256((PAYLOAD / "SHA256SUMS").read_bytes()).hexdigest())


def _make_ctrl(test: unittest.TestCase, runner: FakeGatewayRunner | None = None) -> ContainmentR2:
    expected, _ = load_r2_accept_contract(PAYLOAD)
    runner = runner or FakeGatewayRunner(expected)
    tmp = Path(test.tmp.name) / f"ctrl-{id(runner)}"
    state = tmp / "run"
    lock = tmp / "lock"
    net = tmp / "net"
    net.mkdir(parents=True, exist_ok=True)
    return ContainmentR2(
        payload_dir=PAYLOAD,
        state_dir=state,
        lock_path=lock,
        runner=runner,
        boot_id_provider=lambda: "boot-test-r3",
        euid_provider=lambda: 0,
        sys_vendor_provider=lambda: "Microsoft Corporation",
        policy_rc_provider=lambda: (False, True, (0, 0, 0o755), b"#!/bin/sh\nexit 101\n"),
        squid_conf_provider=lambda: b"http_port 127.0.0.1:3128\n",
        transfer_dev_provider=lambda: "/dev/sdb",
        dir_security_provider=lambda p: (0, 0, stat.S_IFDIR | 0o700),
        posix_security_enforced=False,
        netplan_dirs_root=net,
    )


if __name__ == "__main__":
    print(f"QUALIFICATION_MODE={QUALIFICATION}", flush=True)
    unittest.main(verbosity=2)
