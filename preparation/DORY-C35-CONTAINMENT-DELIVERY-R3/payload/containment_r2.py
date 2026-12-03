"""Integrated Gate C.3.5 current-boot containment candidate (R2).

Integrates the durable crash-consistent journal state machine with the approved
DORY-C3/C34-R2 payload contract (read-only against R2 artifacts).

LOCAL CANDIDATE ONLY. Host-side regression testable via injected Runner and
state directories; does not modify R2 artifacts or R1 journal.py.

IMPLEMENTED SAFEGUARDS (verified in host-side unit/adversarial tests):
- Exclusive non-blocking lock across preflight, validate, apply,
  record_acceptance, rollback, transfer, reconcile_after_crash, export_evidence.
- Atomic fsynced file writes (0o600 on POSIX) + parent directory fsync for
  journal, preflight/validate JSON, before.* snapshots, and staged squid.conf.
- Pre-firewall durable `applying_firewall` journal state + deterministic
  post-kill reconciliation (`recover` + `reconcile_after_crash`) retaining
  protective firewall on any kill before `policy_verified=True`.
- Link-down enforcement (`ip link set dev <nic> down` + post-down `ip -j` check)
  before firewall deletion; failed or sticky-UP link retains firewall.
- Command execution timeouts (`SubprocessRunner(timeout=15.0)` -> rc=124 -> Refuse).
- Expected-policy and sole-table (`table inet dory_pilot`) ownership checks.
- POSIX state-directory ownership (`uid == 0` / expected uid) and mode (`0o700`,
  no group/world bits) checks (simulated via injectable stat provider on Windows).

PROPOSED / UNVERIFIED ON LIVE UBUNTU GUEST (requires future Gate C.3.5 window):
- Live Ubuntu 24.04 kernel/AppArmor/nftables/Squid/netplan execution inside
  `DORY-Pilot-Gateway` (host tests use MOCKED `FakeGatewayRunner`).
"""

from __future__ import annotations

from contextlib import contextmanager
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import tempfile
import time
from typing import Any, Callable, Iterator, Protocol

try:
    import fcntl
except ImportError:  # Windows host-side test environment
    fcntl = None  # type: ignore[assignment]

try:
    import msvcrt
except ImportError:
    msvcrt = None  # type: ignore[assignment]


MAC = "00:15:5d:01:34:02"
ADDRESS = "172.31.253.1/30"
TRANSFER_UUID = "700355b3-dcd7-4f2b-90d8-2d602c49ed98"
SETTINGS = {"accept_ra": "0", "autoconf": "0", "disable_ipv6": "1"}
DEFAULT_COMMAND_TIMEOUT = 15.0
REQUIRED_PAYLOAD_FILES = {
    "c3.py",
    "c3_accept.py",
    "DORY-Pilot-Gateway.nft",
    "DORY-Pilot-Gateway.squid.conf",
    "90-dory-c3.yaml",
}
# Delivery launch/optical companions may sit beside the approved R2 set.
# Anything outside required ∪ allowlist is refuse (fail-closed).
ALLOWED_EXTRA_PAYLOAD_FILES = {
    "containment_r2.py",
    "guest_coordinator.py",
    "DELIVERY.SHA256SUMS",
    "RUN.SH",
    "WRAPPER.SHA256",
}
VOLATILE_EVIDENCE = (
    "preflight.json",
    "validate.json",
    "journal.json",
    "before.nft",
    "before-addresses",
    "before-routes4",
    "before-routes6",
    "squid.conf",
)
_FIREWALL_MAY_EXIST = {
    "firewall_applied",
    "link_up",
    "accepted",
    "stopped",
    "rollback_link_down",
}
_ALL_KNOWN_PHASES = _FIREWALL_MAY_EXIST | {
    "reserved",
    "snapshotted",
    "applying_firewall",
    "firewall_retained",
    "rollback_complete",
    "abandoned_without_delete",
}
_REQUIRED_JOURNAL_KEYS = {
    "schema",
    "phase",
    "boot_id",
    "manifest_sha256",
    "sysctls",
    "squid_sha256",
    "policy_verified",
    "link_down_confirmed",
}
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class Refuse(RuntimeError):
    """Fail-closed containment error. Never triggers automatic firewall deletion."""


class CommandRunner(Protocol):
    def run(self, args: tuple[str, ...]) -> tuple[int, str, str]:
        """Execute command tuple and return (returncode, stdout, stderr)."""


class SubprocessRunner:
    env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"}

    def __init__(self, timeout: float = DEFAULT_COMMAND_TIMEOUT) -> None:
        self.timeout = timeout

    def run(self, args: tuple[str, ...]) -> tuple[int, str, str]:
        try:
            proc = subprocess.run(
                list(args),
                env=self.env,
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )
            return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
        except subprocess.TimeoutExpired:
            return 124, "", f"Command timed out after {self.timeout}s: {' '.join(args)}"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise Refuse(message)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def _fsync_dir(directory: Path) -> None:
    try:
        dir_fd = os.open(str(directory), os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(dir_fd)
    except OSError:
        pass
    finally:
        os.close(dir_fd)


def atomic_write_bytes(path: Path, data: bytes, *, mode: int = 0o600) -> None:
    require(not path.is_symlink(), f"Refusing symlink target: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    require(not path.parent.is_symlink(), f"Refusing symlink parent directory: {path.parent}")
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        if os.name == "posix":
            os.chmod(tmp_path, mode)
        os.replace(tmp_path, path)
        _fsync_dir(path.parent)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def atomic_write_text(path: Path, text: str, *, mode: int = 0o600) -> None:
    atomic_write_bytes(path, text.encode("utf-8"), mode=mode)


def atomic_write_json(path: Path, payload: dict[str, Any], *, mode: int = 0o600) -> None:
    serialized = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    atomic_write_text(path, serialized, mode=mode)


def read_json(path: Path) -> dict[str, Any]:
    require(path.is_file() and not path.is_symlink(), f"Missing or symlinked JSON artifact: {path}")
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise Refuse(f"Unreadable JSON artifact {path}: {exc}") from exc
    require(isinstance(loaded, dict), f"JSON artifact must be an object: {path}")
    return loaded


def validate_journal_structure(journal: dict[str, Any]) -> None:
    require(_REQUIRED_JOURNAL_KEYS.issubset(journal.keys()), "Corrupted journal: missing required keys")
    require(journal.get("schema") == "dory-c35-journal-v1", "Corrupted journal: unexpected schema")
    require(journal.get("phase") in _ALL_KNOWN_PHASES, f"Corrupted journal: unknown phase {journal.get('phase')}")
    require(isinstance(journal.get("boot_id"), str) and bool(journal["boot_id"]), "Corrupted journal: invalid boot_id")
    pin = journal.get("manifest_sha256")
    require(isinstance(pin, str) and bool(_HEX64.fullmatch(pin)), "Corrupted journal: invalid manifest_sha256")
    sysctls = journal.get("sysctls")
    require(
        isinstance(sysctls, dict) and set(sysctls) == set(SETTINGS) and all(sysctls[k] in {"0", "1", "2"} for k in SETTINGS),
        "Corrupted journal: invalid sysctls",
    )
    require(isinstance(journal.get("policy_verified"), bool), "Corrupted journal: invalid policy_verified")
    require(isinstance(journal.get("link_down_confirmed"), bool), "Corrupted journal: invalid link_down_confirmed")


def load_r2_accept_contract(payload_dir: Path) -> tuple[str, Callable[[str], str]]:
    """Read-only loader for R2 c3_accept.EXPECTED and c3_accept.normalize."""
    accept_path = payload_dir / "c3_accept.py"
    require(accept_path.is_file(), f"Missing R2 acceptance module: {accept_path}")
    source = accept_path.read_text(encoding="utf-8")
    expected_match = re.search(r'EXPECTED\s*=\s*"""(.*?)"""', source, flags=re.DOTALL)
    require(expected_match is not None, "Unable to read EXPECTED policy from R2 c3_accept.py")
    expected = expected_match.group(1)

    def normalize(text: str) -> str:
        text = re.sub(r"\bpriority filter\b", "priority 0", text)
        states = r"(?:new\s*,\s*established|established\s*,\s*new)"
        text = re.sub(
            rf"\bct state (?:\{{\s*{states}\s*\}}|{states})(?=\s+accept\b)",
            "ct state { new, established }",
            text,
        )
        return " ".join(text.split())

    return expected, normalize


def verify_r2_payload(payload_dir: Path, manifest_sha256: str) -> dict[str, str]:
    pin = manifest_sha256.lower() if isinstance(manifest_sha256, str) else ""
    require(bool(_HEX64.fullmatch(pin)), "manifest_sha256 must be 64 lowercase hex characters")
    require(payload_dir.is_dir() and not payload_dir.is_symlink(), f"Missing payload dir: {payload_dir}")
    manifest = payload_dir / "SHA256SUMS"
    require(manifest.is_file() and not manifest.is_symlink(), f"Missing R2 SHA256SUMS in {payload_dir}")
    entries = {
        p.name: p
        for p in payload_dir.iterdir()
        if p.name != "__pycache__" and not p.name.endswith(".pyc")
    }
    required_names = REQUIRED_PAYLOAD_FILES | {"SHA256SUMS"}
    missing = required_names - set(entries)
    require(not missing, f"Missing R2 payload files: {sorted(missing)}")
    unexpected = set(entries) - required_names - ALLOWED_EXTRA_PAYLOAD_FILES
    require(not unexpected, f"Unexpected payload files: {sorted(unexpected)}")
    for p in entries.values():
        require(stat.S_ISREG(p.lstat().st_mode), f"Payload entry must be regular file: {p}")
    require(sha256_file(manifest) == pin, "Manifest pin mismatch against R2 SHA256SUMS")

    digests: dict[str, str] = {"SHA256SUMS": pin}
    seen: set[str] = set()
    for line in manifest.read_text(encoding="ascii").splitlines():
        value, sep, name = line.partition("  ")
        require(bool(sep) and name in REQUIRED_PAYLOAD_FILES - seen, f"Invalid manifest line: {line}")
        actual = sha256_file(payload_dir / name)
        require(actual == value, f"Digest mismatch for {name}")
        digests[name] = actual
        seen.add(name)
    require(seen == REQUIRED_PAYLOAD_FILES, "Incomplete R2 SHA256SUMS manifest")
    return digests


class ContainmentR2:
    """Integrated current-boot Gate C.3.5 containment controller."""

    def __init__(
        self,
        payload_dir: Path,
        state_dir: Path = Path("/run/dory-c3"),
        lock_path: Path | None = None,
        runner: CommandRunner | None = None,
        boot_id_provider: Callable[[], str] | None = None,
        euid_provider: Callable[[], int] | None = None,
        sys_vendor_provider: Callable[[], str] | None = None,
        policy_rc_provider: Callable[[], tuple[bool, bool, tuple[int, int, int], bytes]] | None = None,
        squid_conf_provider: Callable[[], bytes] | None = None,
        transfer_dev_provider: Callable[[], str] | None = None,
        dir_security_provider: Callable[[Path], tuple[int, int, int]] | None = None,
        posix_security_enforced: bool | None = None,
        netplan_dirs_root: Path = Path("/"),
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.payload_dir = payload_dir
        self.state_dir = state_dir
        self.lock_path = lock_path or (state_dir.parent / "dory-c3.lock")
        self.runner: CommandRunner = runner or SubprocessRunner()
        self._boot_id_provider = boot_id_provider or (
            lambda: Path("/proc/sys/kernel/random/boot_id").read_text(encoding="utf-8").strip()
        )
        self._euid_provider = euid_provider or (lambda: os.geteuid() if hasattr(os, "geteuid") else 0)
        self._sys_vendor_provider = sys_vendor_provider or (
            lambda: Path("/sys/class/dmi/id/sys_vendor").read_text(encoding="utf-8").strip()
        )
        self._policy_rc_provider = policy_rc_provider or self._default_policy_rc
        self._squid_conf_provider = squid_conf_provider or (
            lambda: Path("/etc/squid/squid.conf").read_bytes()
        )
        self._transfer_dev_provider = transfer_dev_provider or (
            lambda: str(Path("/dev/disk/by-uuid", TRANSFER_UUID).resolve(strict=True))
        )
        self._dir_security_provider = dir_security_provider or self._default_dir_security
        self._posix_security_enforced = (
            (os.name == "posix") if posix_security_enforced is None else posix_security_enforced
        )
        self.netplan_dirs_root = netplan_dirs_root
        self._clock = clock
        self.expected_policy, self.normalize_policy = load_r2_accept_contract(payload_dir)

    @staticmethod
    def _default_policy_rc() -> tuple[bool, bool, tuple[int, int, int], bytes]:
        p = Path("/usr/sbin/policy-rc.d")
        meta = p.lstat()
        return p.is_symlink(), p.is_file(), (meta.st_uid, meta.st_gid, meta.st_mode & 0o7777), p.read_bytes()

    @staticmethod
    def _default_dir_security(path: Path) -> tuple[int, int, int]:
        meta = path.lstat()
        return meta.st_uid, meta.st_gid, meta.st_mode

    @contextmanager
    def _exclusive_lock(self) -> Iterator[None]:
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        require(not self.lock_path.is_symlink(), f"Refusing symlink lock path: {self.lock_path}")
        fh = self.lock_path.open("a+b")
        locked = False
        try:
            if fcntl is not None:
                try:
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    locked = True
                except BlockingIOError as exc:
                    raise Refuse("Concurrent containment operation holds exclusive lock") from exc
            elif msvcrt is not None:
                try:
                    fh.seek(0)
                    if fh.seek(0, os.SEEK_END) == 0:
                        fh.write(b"\0")
                        fh.flush()
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                    locked = True
                except OSError as exc:
                    raise Refuse("Concurrent containment operation holds exclusive lock") from exc
            yield
        finally:
            if locked:
                if fcntl is not None:
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
                elif msvcrt is not None:
                    try:
                        fh.seek(0)
                        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                    except OSError:
                        pass
            fh.close()

    def _run_ok(self, *args: str) -> str:
        rc, out, err = self.runner.run(args)
        if rc != 0:
            raise Refuse(f"Command failed ({rc}): {' '.join(args)} :: {err or out}")
        return out

    def _ensure_safe_state_dir(self, create: bool = False) -> None:
        if create and not self.state_dir.exists() and not self.state_dir.is_symlink():
            self.state_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
            if os.name == "posix":
                os.chmod(self.state_dir, 0o700)
            _fsync_dir(self.state_dir.parent)
        require(
            self.state_dir.exists() and self.state_dir.is_dir() and not self.state_dir.is_symlink(),
            f"Unsafe or missing state directory: {self.state_dir}",
        )
        if self._posix_security_enforced:
            uid, _gid, mode = self._dir_security_provider(self.state_dir)
            require(stat.S_ISDIR(mode), f"State directory is not a plain directory: {self.state_dir}")
            require(uid == 0, f"Untrusted state directory owner uid={uid} (expected root uid 0)")
            require((mode & 0o077) == 0, f"Unsafe state directory permissions {oct(mode & 0o777)} (expected 0o700)")
            if os.name == "posix" and (mode & 0o777) != 0o700:
                os.chmod(self.state_dir, 0o700)

    def current_boot(self) -> str:
        boot = self._boot_id_provider().strip()
        require(bool(boot), "Current boot_id is empty")
        return boot

    def _links(self) -> dict[str, Any]:
        return {row["ifname"]: row for row in json.loads(self._run_ok("ip", "-j", "address", "show"))}

    def identity(self) -> tuple[str, dict[str, Any]]:
        require(self._euid_provider() == 0, "Root/sudo privilege required inside guest")
        require(self._run_ok("hostname") == "dory-pilot-gateway", "Wrong guest hostname")
        require(self._sys_vendor_provider() == "Microsoft Corporation", "Wrong virtualization platform")
        adapters = self._links()
        physical = set(adapters) - {"lo"}
        require(len(physical) == 1, f"Unexpected physical interface inventory: {sorted(physical)}")
        nic = physical.pop()
        require(nic in {"eth0", "pilot0"} and adapters[nic].get("address") == MAC, "Wrong pilot NIC or MAC")
        return nic, adapters[nic]

    def protection(self) -> None:
        for unit in ("squid.service", "nftables.service"):
            require(self._run_ok("systemctl", "show", unit, "-p", "LoadState", "--value") == "masked", f"{unit} not masked")
            require(self._run_ok("systemctl", "show", unit, "-p", "ActiveState", "--value") == "inactive", f"{unit} not inactive")
        is_sym, is_file, meta_tuple, content = self._policy_rc_provider()
        require(not is_sym and is_file and meta_tuple == (0, 0, 0o755) and content == b"#!/bin/sh\nexit 101\n",
                "Unexpected /usr/sbin/policy-rc.d")
        for setting in ("net.ipv4.ip_forward", "net.ipv6.conf.all.forwarding"):
            require(self._run_ok("sysctl", "-n", setting) == "0", f"Forwarding enabled: {setting}")
        for line in self._run_ok("ss", "-H", "-lntu").splitlines():
            if not line.strip():
                continue
            local = line.split()[4].replace("%lo", "")
            require(local in {"127.0.0.53:53", "127.0.0.54:53"}, f"Unexpected listener: {line}")

    def _transfer_unlocked(self) -> None:
        try:
            device = self._transfer_dev_provider()
        except OSError as exc:
            raise Refuse(f"Transfer device lookup failed: {exc}") from exc
        for key, value in (("LABEL", "DORYTRANSFER"), ("TYPE", "ext4")):
            require(self._run_ok("blkid", "-p", "-s", key, "-o", "value", device) == value,
                    f"Unexpected transfer {key}")
        number = self._run_ok("lsblk", "-dnro", "MAJ:MIN", device)
        require(bool(re.fullmatch(r"\d+:\d+", number)), "Unexpected transfer device number")
        for line in self._run_ok("findmnt", "-rn", "-o", "MAJ:MIN,TARGET").splitlines():
            if not line.strip():
                continue
            source, target = line.split(None, 1)
            require(source != number and target != "/mnt/transfer", f"Mounted transfer blocks operation: {line}")

    def transfer(self) -> None:
        with self._exclusive_lock():
            self._transfer_unlocked()

    def routes(self, configured: bool = False) -> None:
        connected = False
        for family in ("-4", "-6"):
            rows = json.loads(self._run_ok("ip", "-j", family, "route", "show", "table", "all"))
            for row in rows:
                dst = row.get("dst")
                require(bool(dst) and dst != "default" and not ({"gateway", "via", "nexthops"} & row.keys()),
                        f"Unexpected route: {row}")
                if row.get("dev") == "lo":
                    require(ipaddress.ip_network(dst, strict=False).is_loopback, f"Non-loopback lo route: {row}")
                    continue
                item = (dst.removesuffix("/32"), row.get("table", "main"), row.get("type", "unicast"))
                require(
                    configured
                    and family == "-4"
                    and row.get("dev") == "pilot0"
                    and item in {
                        ("172.31.253.0/30", "main", "unicast"),
                        ("172.31.253.1", "local", "local"),
                        ("172.31.253.0", "local", "broadcast"),
                        ("172.31.253.3", "local", "broadcast"),
                    },
                    f"Unexpected non-lo route: {row}",
                )
                if item == ("172.31.253.0/30", "main", "unicast"):
                    connected = True
            rules = json.loads(self._run_ok("ip", "-j", family, "rule", "show"))
            expected = {(0, "local"), (32766, "main")}
            if family == "-4":
                expected.add((32767, "default"))
            require(len(rules) == len(expected) and {(r.get("priority"), r.get("table")) for r in rules} == expected,
                    f"Unexpected routing rules: {rules}")
        require(connected == configured, "Unexpected connected route state")

    def baseline(self) -> None:
        nic, link = self.identity()
        require(nic == "eth0" and "UP" not in link["flags"] and not link.get("addr_info"),
                "Unexpected baseline link state (must be eth0 down with no addresses)")
        self.protection()
        self._transfer_unlocked()
        self.routes(configured=False)
        require(not self._run_ok("nft", "list", "tables").strip(), "Existing nftables tables block baseline")

    def preflight(self, manifest_sha256: str) -> dict[str, Any]:
        with self._exclusive_lock():
            verify_r2_payload(self.payload_dir, manifest_sha256)
            self._ensure_safe_state_dir(create=True)
            boot_id = self.current_boot()
            commands = (
                ("hostname",),
                ("ip", "-d", "link", "show"),
                ("ip", "-br", "addr"),
                ("ip", "-4", "route", "show", "table", "all"),
                ("ip", "-6", "route", "show", "table", "all"),
                ("sysctl", "net.ipv4.ip_forward", "net.ipv6.conf.all.forwarding"),
                ("systemctl", "show", "squid.service", "nftables.service", "-p", "Id", "-p", "LoadState", "-p", "ActiveState"),
                ("lsblk", "-o", "NAME,TYPE,FSTYPE,LABEL,UUID,MAJ:MIN,MOUNTPOINTS"),
                ("ss", "-lntup"),
                ("nft", "-a", "list", "ruleset"),
                ("aa-status",),
                ("systemctl", "list-timers", "--all", "--no-pager"),
            )
            results: dict[str, int] = {}
            for cmd in commands:
                rc, _, _ = self.runner.run(cmd)
                results[" ".join(cmd)] = rc
                require(rc == 0, f"Preflight command failed ({rc}): {' '.join(cmd)}")
            self.baseline()
            record = {
                "schema": "dory-c35-preflight-v1",
                "manifest_sha256": manifest_sha256.lower(),
                "boot_id": boot_id,
                "exit_code": 0,
                "recorded_at": self._clock(),
                "commands": results,
            }
            atomic_write_json(self.state_dir / "preflight.json", record)
            return record

    def _require_same_boot_preflight(self, manifest_sha256: str) -> tuple[dict[str, Any], str]:
        self._ensure_safe_state_dir(create=False)
        pf_path = self.state_dir / "preflight.json"
        pf = read_json(pf_path)
        require(pf.get("schema") == "dory-c35-preflight-v1", "Unexpected preflight.json schema")
        boot_id = self.current_boot()
        require(pf.get("exit_code") == 0, "Preflight exit_code is not 0")
        require(pf.get("boot_id") == boot_id, "Preflight boot_id does not match current boot")
        require(pf.get("manifest_sha256") == manifest_sha256.lower(), "Preflight manifest_sha256 mismatch")
        return pf, sha256_file(pf_path)

    def validate(self, manifest_sha256: str) -> dict[str, Any]:
        with self._exclusive_lock():
            verify_r2_payload(self.payload_dir, manifest_sha256)
            pf, pf_digest = self._require_same_boot_preflight(manifest_sha256)
            self.baseline()

            nft_file = self.payload_dir / "DORY-Pilot-Gateway.nft"
            squid_file = self.payload_dir / "DORY-Pilot-Gateway.squid.conf"
            netplan_file = self.payload_dir / "90-dory-c3.yaml"

            with tempfile.TemporaryDirectory() as tmpdir:
                root = Path(tmpdir)
                for base in ("lib", "etc", "run"):
                    dest = root / base / "netplan"
                    dest.mkdir(parents=True)
                    src_dir = self.netplan_dirs_root / base / "netplan"
                    if src_dir.is_dir():
                        for p in src_dir.glob("*.yaml"):
                            require(p.is_file() and not p.is_symlink() and p.name != netplan_file.name,
                                    f"Unexpected netplan file: {p}")
                            shutil.copy2(p, dest)
                staged = root / "etc" / "netplan" / netplan_file.name
                shutil.copyfile(netplan_file, staged)
                staged.chmod(0o600)
                self._run_ok("netplan", "generate", "--root-dir", tmpdir)

            parser_commands = {
                "nft": ("nft", "-c", "-f", str(nft_file)),
                "squid": ("squid", "-k", "parse", "-f", str(squid_file)),
                "apparmor": ("apparmor_parser", "-Q", "-K", "/etc/apparmor.d/usr.sbin.squid"),
            }
            parsers: dict[str, int] = {"netplan": 0}
            for key, cmd in parser_commands.items():
                self._run_ok(*cmd)
                parsers[key] = 0

            record = {
                "schema": "dory-c35-validate-v1",
                "manifest_sha256": manifest_sha256.lower(),
                "boot_id": pf["boot_id"],
                "preflight_sha256": pf_digest,
                "parsers": parsers,
                "recorded_at": self._clock(),
            }
            atomic_write_json(self.state_dir / "validate.json", record)
            return record

    def _save_journal(self, journal: dict[str, Any]) -> dict[str, Any]:
        atomic_write_json(self.state_dir / "journal.json", journal)
        return journal

    def hold_down(self, journal: dict[str, Any] | None = None) -> dict[str, Any] | None:
        link_down_confirmed = False
        try:
            nic, _ = self.identity()
            rc, _, _ = self.runner.run(("ip", "link", "set", "dev", nic, "down"))
            if rc == 0:
                _, link_after = self.identity()
                link_down_confirmed = "UP" not in link_after.get("flags", [])
        except (Refuse, OSError, subprocess.SubprocessError):
            link_down_confirmed = False
        if journal is not None:
            phase = journal.get("phase")
            if phase in {"reserved", "snapshotted", "applying_firewall"}:
                journal = {
                    **journal,
                    "phase": "stopped",
                    "policy_verified": False,
                    "link_down_confirmed": link_down_confirmed,
                }
                self._save_journal(journal)
            elif phase in {"firewall_applied", "link_up", "accepted"}:
                journal = {
                    **journal,
                    "phase": "stopped",
                    "link_down_confirmed": link_down_confirmed,
                }
                self._save_journal(journal)
            else:
                journal = {**journal, "link_down_confirmed": link_down_confirmed}
                self._save_journal(journal)
        return journal

    def pilot_policy(self) -> str:
        tables = self._run_ok("nft", "list", "tables").strip()
        require(tables == "table inet dory_pilot",
                f"Unexpected nftables table ownership (expected sole table inet dory_pilot, got {tables!r})")
        return self._run_ok("nft", "-nn", "-s", "list", "table", "inet", "dory_pilot")

    def apply(self, manifest_sha256: str) -> dict[str, Any]:
        with self._exclusive_lock():
            verify_r2_payload(self.payload_dir, manifest_sha256)
            pf, pf_digest = self._require_same_boot_preflight(manifest_sha256)
            val = read_json(self.state_dir / "validate.json")
            require(val.get("schema") == "dory-c35-validate-v1", "Unexpected validate.json schema")
            require(val.get("boot_id") == pf["boot_id"], "validate.json boot_id mismatch")
            require(val.get("manifest_sha256") == manifest_sha256.lower(), "validate.json manifest_sha256 mismatch")
            require(val.get("preflight_sha256") == pf_digest, "Stale validate.json: preflight_sha256 mismatch")
            require(val.get("parsers") == {"netplan": 0, "nft": 0, "squid": 0, "apparmor": 0},
                    "Incomplete parser validation evidence")
            journal_path = self.state_dir / "journal.json"
            require(not journal_path.exists() and not journal_path.is_symlink(), "An existing journal blocks another apply")

            self.baseline()
            self._ensure_safe_state_dir(create=True)
            original_sysctls = {key: self._run_ok("sysctl", "-n", f"net.ipv6.conf.eth0.{key}") for key in SETTINGS}
            require(all(v in {"0", "1", "2"} for v in original_sysctls.values()), "Unexpected baseline IPv6 sysctl value")
            squid_bytes = self._squid_conf_provider()

            journal: dict[str, Any] = {
                "schema": "dory-c35-journal-v1",
                "phase": "reserved",
                "boot_id": pf["boot_id"],
                "manifest_sha256": manifest_sha256.lower(),
                "sysctls": original_sysctls,
                "squid_sha256": sha256_bytes(squid_bytes),
                "policy_verified": False,
                "policy": None,
                "policy_unchanged": None,
                "link_down_confirmed": False,
            }
            # 1. Durable journal reservation BEFORE snapshot or firewall mutation
            self._save_journal(journal)

            def _on_signal(signum: int, _frame: Any) -> None:
                raise InterruptedError(f"Interrupted by signal {signum}")

            prev_handlers: dict[int, Any] = {}
            for sig in [s for s in (getattr(signal, "SIGTERM", None), getattr(signal, "SIGHUP", None), getattr(signal, "SIGINT", None)) if s is not None]:
                try:
                    prev_handlers[sig] = signal.signal(sig, _on_signal)
                except (ValueError, OSError):
                    pass

            try:
                # 2. Pre-apply durable baseline snapshots (atomic + fsynced, 0o600)
                for name, cmd in {
                    "before.nft": ("nft", "-a", "list", "ruleset"),
                    "before-addresses": ("ip", "-j", "address", "show"),
                    "before-routes4": ("ip", "-j", "-4", "route", "show", "table", "all"),
                    "before-routes6": ("ip", "-j", "-6", "route", "show", "table", "all"),
                }.items():
                    atomic_write_text(self.state_dir / name, self._run_ok(*cmd) + "\n", mode=0o600)
                atomic_write_bytes(
                    self.state_dir / "squid.conf",
                    (self.payload_dir / "DORY-Pilot-Gateway.squid.conf").read_bytes(),
                    mode=0o600,
                )
                journal = self._save_journal({**journal, "phase": "snapshotted"})

                # 3. Pre-firewall explicit transition marker + firewall-first application
                journal = self._save_journal({**journal, "phase": "applying_firewall"})
                self._run_ok("nft", "-f", str(self.payload_dir / "DORY-Pilot-Gateway.nft"))
                live_policy = self.pilot_policy()
                require(
                    self.normalize_policy(live_policy) == self.normalize_policy(self.expected_policy),
                    "Live firewall does not match expected R2 policy; refusing link activation",
                )
                journal = self._save_journal({
                    **journal,
                    "phase": "firewall_applied",
                    "policy_verified": True,
                    "policy": live_policy,
                })

                # 4. Link activation only AFTER policy_verified is durably persisted
                self._run_ok("ip", "link", "set", "dev", "eth0", "name", "pilot0")
                for key, value in SETTINGS.items():
                    self._run_ok("sysctl", "-w", f"net.ipv6.conf.pilot0.{key}={value}")
                self._run_ok("ip", "address", "add", ADDRESS, "dev", "pilot0")
                self._run_ok("ip", "link", "set", "dev", "pilot0", "up")
                self.protection()
                self._transfer_unlocked()
                self.routes(configured=True)
                journal = self._save_journal({
                    **journal,
                    "phase": "link_up",
                    "link_down_confirmed": False,
                })
                return journal
            except BaseException:
                self.hold_down(journal)
                raise
            finally:
                for sig, handler in prev_handlers.items():
                    try:
                        signal.signal(sig, handler)
                    except (ValueError, OSError):
                        pass

    def record_acceptance(self, manifest_sha256: str) -> dict[str, Any]:
        with self._exclusive_lock():
            verify_r2_payload(self.payload_dir, manifest_sha256)
            self._require_same_boot_preflight(manifest_sha256)
            journal = read_json(self.state_dir / "journal.json")
            validate_journal_structure(journal)
            require(journal.get("phase") == "link_up", "Acceptance requires phase == link_up")
            require(journal.get("policy_verified") is True, "Acceptance requires policy_verified == True")
            require(
                isinstance(journal.get("policy"), str)
                and self.normalize_policy(journal["policy"]) == self.normalize_policy(self.expected_policy),
                "Journal policy does not match expected R2 policy",
            )
            require(journal.get("manifest_sha256") == manifest_sha256.lower(), "Journal manifest mismatch")
            # Admin NIC + approved address + exact firewall policy (fail-closed).
            nic, link = self.identity()
            require(nic == "pilot0", f"Acceptance requires admin NIC pilot0, got [{nic}]")
            require("UP" in link.get("flags", []), "Acceptance requires pilot0 administratively UP")
            addrs = [
                f'{rec["local"]}/{rec["prefixlen"]}'
                for rec in link.get("addr_info", [])
                if rec.get("family") == "inet"
            ]
            require(addrs == [ADDRESS], f"Acceptance requires exact address [{ADDRESS}], got {addrs}")
            live = self.pilot_policy()
            require(self.normalize_policy(live) == self.normalize_policy(self.expected_policy),
                    "Live acceptance ruleset mismatch")
            require(
                self.normalize_policy(live) == self.normalize_policy(str(journal.get("policy") or "")),
                "Live firewall policy does not match journal policy",
            )
            tables = self._run_ok("nft", "list", "tables").strip()
            require(tables == "table inet dory_pilot", f"Acceptance requires sole dory_pilot table, got [{tables}]")
            self.routes(configured=True)
            self.protection()
            self._transfer_unlocked()
            return self._save_journal({**journal, "phase": "accepted"})

    @staticmethod
    def deletion_permitted(journal: dict[str, Any]) -> bool:
        return bool(
            journal.get("phase") == "rollback_link_down"
            and journal.get("link_down_confirmed") is True
            and journal.get("policy_verified") is True
            and journal.get("policy_unchanged") is True
        )

    @staticmethod
    def recover(journal: dict[str, Any] | None, live_firewall_present: bool, current_boot_id: str | None = None) -> str:
        if journal is None or not isinstance(journal, dict):
            return "link_down_and_retain" if live_firewall_present else "abandon_without_delete"
        try:
            validate_journal_structure(journal)
        except Refuse:
            return "link_down_and_retain" if live_firewall_present else "abandon_without_delete"
        if current_boot_id is not None and journal.get("boot_id") != current_boot_id:
            return "link_down_and_retain" if live_firewall_present else "abandon_without_delete"
        phase = journal.get("phase")
        if phase in {"reserved", "snapshotted", "applying_firewall"} or journal.get("policy_verified") is not True:
            return "link_down_and_retain" if live_firewall_present else "abandon_without_delete"
        if phase in _FIREWALL_MAY_EXIST:
            return "link_down_then_delete_only_if_unchanged"
        if phase in {"firewall_retained", "rollback_complete", "abandoned_without_delete"}:
            return "do_not_delete"
        return "link_down_and_retain" if live_firewall_present else "abandon_without_delete"

    def reconcile_after_crash(self) -> dict[str, Any]:
        """Execute post-kill recovery under exclusive lock without deleting unverified firewalls."""
        with self._exclusive_lock():
            self._ensure_safe_state_dir(create=False)
            boot_id = self.current_boot()
            tables_raw = self._run_ok("nft", "list", "tables").strip()
            live_firewall_present = bool(tables_raw)
            j_path = self.state_dir / "journal.json"
            journal: dict[str, Any] | None = None
            if j_path.exists():
                try:
                    journal = read_json(j_path)
                except Refuse:
                    journal = None
            action = self.recover(journal, live_firewall_present=live_firewall_present, current_boot_id=boot_id)
            if action == "link_down_and_retain":
                updated = self.hold_down(journal)
                if updated is not None:
                    updated = self._save_journal({**updated, "phase": "firewall_retained"})
                return {"action": action, "live_firewall_present": live_firewall_present, "journal": updated}
            if action == "abandon_without_delete":
                if journal is not None:
                    updated = self._save_journal({**journal, "phase": "abandoned_without_delete"})
                    return {"action": action, "live_firewall_present": False, "journal": updated}
                return {"action": action, "live_firewall_present": False, "journal": None}
            if action == "link_down_then_delete_only_if_unchanged":
                updated = self.hold_down(journal)
                return {"action": action, "live_firewall_present": live_firewall_present, "journal": updated}
            return {"action": action, "live_firewall_present": live_firewall_present, "journal": journal}

    def rollback(self, manifest_sha256: str) -> dict[str, Any]:
        with self._exclusive_lock():
            verify_r2_payload(self.payload_dir, manifest_sha256)
            self._ensure_safe_state_dir(create=False)
            journal = read_json(self.state_dir / "journal.json")
            validate_journal_structure(journal)
            require(journal.get("boot_id") == self.current_boot(), "Journal is not from current boot")
            require(journal.get("manifest_sha256") == manifest_sha256.lower(), "Journal manifest mismatch")
            require(journal.get("phase") in _FIREWALL_MAY_EXIST, f"Incomplete or terminal journal phase refuses firewall deletion: {journal.get('phase')}")
            require(journal.get("policy_verified") is True, "Policy was never verified; refusing firewall deletion")

            nic, _ = self.identity()
            try:
                # 1. Force link down and confirm offline BEFORE comparing/deleting firewall
                self._run_ok("ip", "link", "set", "dev", nic, "down")
                nic_after, link_after = self.identity()
                require("UP" not in link_after["flags"], "Link did not confirm down")
                journal = self._save_journal({
                    **journal,
                    "phase": "rollback_link_down",
                    "link_down_confirmed": True,
                })

                # 2. Compare live nftables policy, sole-table ownership, and expected contract
                tables = self._run_ok("nft", "list", "tables").strip()
                live_policy = (
                    self._run_ok("nft", "-nn", "-s", "list", "table", "inet", "dory_pilot")
                    if tables == "table inet dory_pilot"
                    else ""
                )
                journal_policy = journal.get("policy")
                unchanged = (
                    tables == "table inet dory_pilot"
                    and isinstance(journal_policy, str)
                    and live_policy == journal_policy
                    and self.normalize_policy(journal_policy) == self.normalize_policy(self.expected_policy)
                    and self.normalize_policy(live_policy) == self.normalize_policy(self.expected_policy)
                )
                if not unchanged:
                    journal = self._save_journal({
                        **journal,
                        "policy_unchanged": False,
                        "phase": "firewall_retained",
                    })
                    raise Refuse("Firewall changed or unexpected ownership; retained protective rules after link-down")

                journal = self._save_journal({**journal, "policy_unchanged": True})

                # 3. Remove owned address and restore interface name + saved sysctls
                records = link_after.get("addr_info", [])
                for rec in records:
                    require(rec["family"] == "inet" and f'{rec["local"]}/{rec["prefixlen"]}' == ADDRESS,
                            f"Unowned address present: {rec}")
                if records:
                    self._run_ok("ip", "address", "del", ADDRESS, "dev", nic_after)
                if nic_after == "pilot0":
                    self._run_ok("ip", "link", "set", "dev", "pilot0", "name", "eth0")
                for key in SETTINGS:
                    val = journal["sysctls"][key]
                    self._run_ok("sysctl", "-w", f"net.ipv6.conf.eth0.{key}={val}")

                _, eth0_link = self.identity()
                require("UP" not in eth0_link["flags"] and not eth0_link.get("addr_info"), "Link not offline after restore")
                self.routes(configured=False)
                self.protection()
                self._transfer_unlocked()
                require(sha256_bytes(self._squid_conf_provider()) == journal["squid_sha256"],
                        "Active /etc/squid/squid.conf bytes changed")

                # 4. Delete firewall ONLY when all guards pass
                require(self.deletion_permitted(journal), "Deletion predicate failed")
                self._run_ok("nft", "delete", "table", "inet", "dory_pilot")
                require(not self._run_ok("nft", "list", "tables").strip(), "Unexpected remaining nftables tables")

                squid_stage = self.state_dir / "squid.conf"
                if squid_stage.exists():
                    squid_stage.replace(self.state_dir / "squid.conf.before-rollback")
                    _fsync_dir(self.state_dir)
                journal = self._save_journal({**journal, "phase": "rollback_complete"})
                return journal
            except BaseException:
                self.hold_down(journal)
                raise

    def verify_persisted_evidence(
        self, required_artifacts: tuple[str, ...] = VOLATILE_EVIDENCE
    ) -> dict[str, Any]:
        self._ensure_safe_state_dir(create=False)
        _fsync_dir(self.state_dir)
        details: dict[str, Any] = {}
        all_ok = True
        for name in required_artifacts:
            path = self.state_dir / name
            exists = path.exists() and not path.is_symlink() and path.is_file()
            size = path.stat().st_size if exists else 0
            json_ok = True
            if exists and name.endswith(".json"):
                try:
                    read_json(path)
                except Refuse:
                    json_ok = False
            ok = exists and size > 0 and json_ok
            if not ok:
                all_ok = False
            details[name] = {
                "exists": exists,
                "size_bytes": size,
                "sha256": sha256_file(path) if exists else None,
                "json_valid": json_ok if name.endswith(".json") else None,
                "verified": ok,
            }
        return {"state_dir": str(self.state_dir), "verified": all_ok, "files": details}

    def export_evidence(
        self, required_artifacts: tuple[str, ...] | None = None
    ) -> dict[str, Any]:
        with self._exclusive_lock():
            artifacts = required_artifacts if required_artifacts is not None else VOLATILE_EVIDENCE
            verification = self.verify_persisted_evidence(required_artifacts=artifacts)
            present = {name: info["verified"] for name, info in verification["files"].items()}
            require(
                verification["verified"] is True,
                "Evidence verification failed (missing/malformed/empty artifacts); refusing export PASS",
            )
            return {
                "state_dir": str(self.state_dir),
                "artifacts": present,
                "verified": True,
                "files": verification["files"],
                "required_artifacts": list(artifacts),
            }
