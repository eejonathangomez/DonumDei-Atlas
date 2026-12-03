"""Unqualified current-boot Gateway containment candidate."""
import argparse
import fcntl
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

ROOT = Path(__file__).resolve().parent
STATE = Path("/run/dory-c3")
MAC = "00:15:5d:01:34:02"
ADDRESS = "172.31.253.1/30"
UUID = "700355b3-dcd7-4f2b-90d8-2d602c49ed98"
NFT = ROOT / "DORY-Pilot-Gateway.nft"
SQUID = ROOT / "DORY-Pilot-Gateway.squid.conf"
NETPLAN = ROOT / "90-dory-c3.yaml"
BOOT = Path("/proc/sys/kernel/random/boot_id")
SETTINGS = {"accept_ra": "0", "autoconf": "0", "disable_ipv6": "1"}
ENV = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"}


def run(*args):
    return subprocess.check_output(args, env=ENV, text=True).strip()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(pin):
    manifest = ROOT / "SHA256SUMS"
    names = {"c3.py", "c3_accept.py", NFT.name, SQUID.name, NETPLAN.name}
    require({path.name for path in ROOT.iterdir()} == names | {manifest.name},
            "Unexpected or missing payload files")
    for path in ROOT.iterdir():
        require(stat.S_ISREG(path.lstat().st_mode), f"Payload entry must be a regular file: {path}")
    require(digest(manifest) == pin.lower(), "Manifest pin mismatch")
    seen = set()
    for line in manifest.read_text(encoding="ascii").splitlines():
        value, separator, name = line.partition("  ")
        require(separator and name in names - seen and digest(ROOT / name) == value,
                f"Invalid manifest entry: {name}")
        seen.add(name)
    require(seen == names, "Incomplete manifest")


def links():
    return {row["ifname"]: row for row in json.loads(run("ip", "-j", "address", "show"))}


def identity():
    require(os.geteuid() == 0, "Use the authenticated guest console and sudo")
    require(run("hostname") == "dory-pilot-gateway", "Wrong hostname")
    require(Path("/sys/class/dmi/id/sys_vendor").read_text().strip() == "Microsoft Corporation",
            "Wrong platform")
    adapters = links()
    physical = set(adapters) - {"lo"}
    require(len(physical) == 1, "Unexpected interface inventory")
    nic = physical.pop()
    require(nic in {"eth0", "pilot0"} and adapters[nic]["address"] == MAC, "Wrong pilot NIC")
    return nic, adapters[nic]


def protection():
    for unit in ("squid.service", "nftables.service"):
        require(run("systemctl", "show", unit, "-p", "LoadState", "--value") == "masked",
                f"{unit} is not masked")
        require(run("systemctl", "show", unit, "-p", "ActiveState", "--value") == "inactive",
                f"{unit} is not inactive")
    policy = Path("/usr/sbin/policy-rc.d")
    require(not policy.is_symlink() and policy.is_file(), "Unexpected policy-rc.d type")
    meta = policy.stat()
    require((meta.st_uid, meta.st_gid, meta.st_mode & 0o7777) == (0, 0, 0o755)
            and policy.read_bytes() == b"#!/bin/sh\nexit 101\n", "Unexpected policy-rc.d")
    for setting in ("net.ipv4.ip_forward", "net.ipv6.conf.all.forwarding"):
        require(run("sysctl", "-n", setting) == "0", f"Forwarding enabled: {setting}")
    for line in run("ss", "-H", "-lntu").splitlines():
        local = line.split()[4].replace("%lo", "")
        require(local in {"127.0.0.53:53", "127.0.0.54:53"}, f"Unexpected listener: {line}")


def transfer():
    device = str(Path("/dev/disk/by-uuid", UUID).resolve(strict=True))
    for key, value in (("LABEL", "DORYTRANSFER"), ("TYPE", "ext4")):
        require(run("blkid", "-p", "-s", key, "-o", "value", device) == value,
                f"Unexpected transfer {key}")
    number = run("lsblk", "-dnro", "MAJ:MIN", device)
    require(re.fullmatch(r"\d+:\d+", number), "Unexpected transfer device number")
    for line in run("findmnt", "-rn", "-o", "MAJ:MIN,TARGET").splitlines():
        source, target = line.split(None, 1)
        require(source != number and target != "/mnt/transfer", f"Mounted transfer: {line}")
    print(f"Transfer unmounted in current namespace: {device}")


def routes(configured=False):
    connected = False
    for family in ("-4", "-6"):
        rows = json.loads(run("ip", "-j", family, "route", "show", "table", "all"))
        for row in rows:
            dst = row.get("dst")
            require(dst and dst != "default" and not {"gateway", "via", "nexthops"} & row.keys(),
                    f"Unexpected route: {row}")
            if row.get("dev") == "lo":
                require(ipaddress.ip_network(dst, strict=False).is_loopback, str(row))
                continue
            item = (dst.removesuffix("/32"), row.get("table", "main"), row.get("type", "unicast"))
            require(configured and family == "-4" and row.get("dev") == "pilot0" and item in {
                ("172.31.253.0/30", "main", "unicast"), ("172.31.253.1", "local", "local"),
                ("172.31.253.0", "local", "broadcast"), ("172.31.253.3", "local", "broadcast"),
            }, f"Unexpected route: {row}")
            connected |= item == ("172.31.253.0/30", "main", "unicast")
        rules = json.loads(run("ip", "-j", family, "rule", "show"))
        expected = {(0, "local"), (32766, "main")}
        if family == "-4":
            expected.add((32767, "default"))
        require(len(rules) == len(expected) and
                {(rule.get("priority"), rule.get("table")) for rule in rules} == expected,
                f"Unexpected routing rules: {rules}")
        require(all(r.get("src") == "all" and set(r) <= {"priority", "src", "table", "protocol"}
                    for r in rules), f"Unexpected routing selectors: {rules}")
    require(connected == configured, "Unexpected connected route state")


def unmanaged(nic):
    import yaml

    merged = yaml.safe_load(run("netplan", "get")) or {}
    network = merged.get("network", merged)
    require(network.get("version", 2) == 2 and network.get("renderer", "networkd") == "networkd"
            and all(key in {"version", "renderer"} or value == {}
                    for key, value in network.items()), "Review existing Netplan ownership")
    require(run("systemctl", "show", "NetworkManager.service", "-p", "ActiveState", "--value")
            == "inactive", "NetworkManager state requires review")
    if run("systemctl", "show", "systemd-networkd.service", "-p", "ActiveState", "--value") == "active":
        fields = run("networkctl", "--no-legend", "--no-pager", "list", nic).split()
        require(len(fields) == 5 and fields[1] == nic and fields[4] == "unmanaged",
                "networkd does not report the NIC unmanaged")


def baseline():
    nic, link = identity()
    require(nic == "eth0" and "UP" not in link["flags"] and not link.get("addr_info"),
            "Unexpected baseline link state")
    protection()
    transfer()
    routes()
    unmanaged(nic)
    require(not run("nft", "list", "tables") and not STATE.exists() and not STATE.is_symlink(),
            "Existing rules or current-boot evidence require manual review")


def package_evidence():
    inventory = subprocess.check_output(["dpkg-query", "-W"], env=ENV)
    lines = inventory.splitlines(keepends=True)
    print(f"Installed package count: {len(lines)}")
    print("Canonical inventory SHA-256:", run(
        "bash", "-o", "pipefail", "-c", "dpkg-query -W | sort | sha256sum"))
    audit = run("dpkg", "--audit")
    print("dpkg --audit:", audit)
    output = subprocess.run(["dpkg", "--verify"], env=ENV, capture_output=True, text=True)
    print(f"dpkg --verify exit={output.returncode}\nstdout:\n{output.stdout}stderr:\n{output.stderr}")
    rules = []
    paths = [Path("/etc/dpkg/dpkg.cfg"), *sorted(Path("/etc/dpkg/dpkg.cfg.d").glob("*"))]
    for path in paths:
        if not path.is_file() or not re.fullmatch(r"[A-Za-z0-9_-]+|dpkg\.cfg", path.name):
            continue
        for entry in path.read_text().splitlines():
            if entry.lstrip().startswith(("path-include", "path-exclude")):
                rule = re.fullmatch(r"\s*(path-(?:include|exclude))(?:\s*=\s*|\s+)(\S+)\s*", entry)
                require(rule, f"Unrecognized dpkg path rule: {path}: {entry}")
                rules.append(rule.groups())
                print(f"{path}: {entry}")
    expected = {
        "/usr/share/man/*": r"/usr/share/man/.+",
        "/usr/share/doc/*": r"/usr/share/doc/.+",
        "/usr/share/locale/*/LC_MESSAGES/*.mo": r"/usr/share/locale/[^/]+/LC_MESSAGES/[^/]+\.mo",
    }
    from fnmatch import fnmatchcase
    pending = []
    for line in output.stdout.splitlines():
        match = re.fullmatch(r"missing\s+(?:[a-z]\s+)?(/\S+)", line)
        target = match.group(1) if match else ""
        matches = [(kind, pattern) for kind, pattern in rules if fnmatchcase(target, pattern)]
        accepted = bool(matches and all(kind == "path-exclude" and pattern in expected
                                       and re.fullmatch(expected[pattern], target)
                                       for kind, pattern in matches))
        print(f"{'EXCLUSION MATCH' if accepted else 'REVIEW'}: {line}")
        if not accepted:
            pending.append(line)
    require(not audit and not output.returncode and not output.stderr and not pending,
            "Package evidence requires review")


def preflight():
    failed = []
    for args in (("hostname",), ("ip", "-d", "link", "show"), ("ip", "-br", "addr"),
                 ("ip", "-4", "route", "show", "table", "all"),
                 ("ip", "-6", "route", "show", "table", "all"),
                 ("sysctl", "net.ipv4.ip_forward", "net.ipv6.conf.all.forwarding"),
                 ("systemctl", "show", "squid.service", "nftables.service",
                  "-p", "Id", "-p", "LoadState", "-p", "ActiveState"),
                 ("lsblk", "-o", "NAME,TYPE,FSTYPE,LABEL,UUID,MAJ:MIN,MOUNTPOINTS"),
                 ("ss", "-lntup"), ("nft", "-a", "list", "ruleset"),
                 ("aa-status",), ("cat", "/sys/kernel/security/apparmor/profiles"),
                 ("systemctl", "list-timers", "--all", "--no-pager")):
        result = subprocess.run(args, env=ENV)
        print(f"{' '.join(args)} => {result.returncode}", flush=True)
        if result.returncode:
            failed.append(args[0])
    package_evidence()
    baseline()
    require(not failed, f"Evidence commands failed: {failed}")


def validate():
    baseline()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for base in ("lib", "etc", "run"):
            dest = root / base / "netplan"
            dest.mkdir(parents=True)
            for path in Path(f"/{base}/netplan").glob("*.yaml"):
                require(path.is_file() and not path.is_symlink() and path.name != NETPLAN.name,
                        f"Review Netplan file: {path}")
                shutil.copy2(path, dest)
        staged = root / "etc/netplan" / NETPLAN.name
        shutil.copyfile(NETPLAN, staged)
        staged.chmod(0o600)
        print(run("netplan", "generate", "--root-dir", directory))
    for command in (("nft", "-c", "-f", NFT), ("squid", "-k", "parse", "-f", SQUID),
                    ("apparmor_parser", "-Q", "-K", "/etc/apparmor.d/usr.sbin.squid")):
        print(run(*command))
        print(f"{command[0]} validation: exit 0")


def pilot_policy():
    return run("nft", "-nn", "-s", "list", "table", "inet", "dory_pilot")


def hold_down():
    try:
        nic, _ = identity()
        run("ip", "link", "set", "dev", nic, "down")
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(f"Unable to verify a safe link operation: {error}")
    print("STOP: inspect the link and firewall from the console. Keep protective rules.")


def apply():
    validate()
    baseline()
    STATE.mkdir(mode=0o700)
    original = {key: run("sysctl", "-n", f"net.ipv6.conf.eth0.{key}") for key in SETTINGS}
    state = {"boot": BOOT.read_text().strip(), "sysctls": original,
             "squid": digest(Path("/etc/squid/squid.conf"))}
    for name, command in {
        "before.nft": ("nft", "-a", "list", "ruleset"),
        "before-addresses": ("ip", "-j", "address", "show"),
        "before-routes4": ("ip", "-j", "-4", "route", "show", "table", "all"),
        "before-routes6": ("ip", "-j", "-6", "route", "show", "table", "all"),
    }.items():
        (STATE / name).write_text(run(*command) + "\n")
    shutil.copyfile(SQUID, STATE / "squid.conf")
    (STATE / "squid.conf").chmod(0o600)
    try:
        run("nft", "-f", NFT)
        state["policy"] = pilot_policy()
        (STATE / "state.json").write_text(json.dumps(state))
        run("ip", "link", "set", "dev", "eth0", "name", "pilot0")
        for key, value in SETTINGS.items():
            run("sysctl", "-w", f"net.ipv6.conf.pilot0.{key}={value}")
        run("ip", "address", "add", ADDRESS, "dev", "pilot0")
        run("ip", "link", "set", "dev", "pilot0", "up")
        protection()
        transfer()
    except BaseException:
        hold_down()
        raise
    print("Applied for this boot. Run independent acceptance.")


def rollback():
    nic, _ = identity()
    require(STATE.is_dir() and not STATE.is_symlink(), "Missing owned rollback journal")
    state = json.loads((STATE / "state.json").read_text())
    require(not (STATE / "rolled-back").exists() and state["boot"] == BOOT.read_text().strip(),
            "Missing current-boot rollback state")
    try:
        run("ip", "link", "set", "dev", nic, "down")
        require(run("nft", "list", "tables") == "table inet dory_pilot"
                and pilot_policy() == state["policy"], "Firewall changed. Retain protective rules.")
        records = identity()[1].get("addr_info", [])
        for record in records:
            require(record["family"] == "inet" and f'{record["local"]}/{record["prefixlen"]}' == ADDRESS,
                    f"Unowned address: {record}")
        if records:
            run("ip", "address", "del", ADDRESS, "dev", nic)
        if nic == "pilot0":
            run("ip", "link", "set", "dev", "pilot0", "name", "eth0")
        for key in SETTINGS:
            value = state["sysctls"][key]
            require(value in {"0", "1", "2"}, "Invalid saved IPv6 setting")
            run("sysctl", "-w", f"net.ipv6.conf.eth0.{key}={value}")
        link = identity()[1]
        require("UP" not in link["flags"] and not link.get("addr_info"), "Link is not offline")
        unmanaged("eth0")
        routes()
        protection()
        transfer()
        require(digest(Path("/etc/squid/squid.conf")) == state["squid"], "Active Squid bytes changed")
        run("nft", "delete", "table", "inet", "dory_pilot")
        require(not run("nft", "list", "tables"), "Unexpected remaining nftables tables")
        (STATE / "squid.conf").rename(STATE / "squid.conf.before-rollback")
        (STATE / "rolled-back").touch()
    except BaseException:
        hold_down()
        raise
    print("Rollback verified. Collect the current-boot evidence before shutdown.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("preflight", "validate", "apply", "rollback"))
    parser.add_argument("manifest_sha256")
    args = parser.parse_args()
    verify(args.manifest_sha256)
    identity()
    operation = {"preflight": preflight, "validate": validate, "apply": apply, "rollback": rollback}
    if args.phase in {"apply", "rollback"}:
        def interrupted(signum, _frame):
            raise InterruptedError(f"Interrupted by signal {signum}")

        for event in (signal.SIGTERM, signal.SIGHUP):
            signal.signal(event, interrupted)
        os.umask(0o077)
        with Path("/run/lock/dory-c3.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            operation[args.phase]()
    else:
        operation[args.phase]()


if __name__ == "__main__":
    main()
