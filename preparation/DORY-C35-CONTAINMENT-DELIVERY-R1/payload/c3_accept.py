"""Read-only acceptance of live state independently of the application journal."""
import argparse
from pathlib import Path
import re

from c3 import ADDRESS, SETTINGS, SQUID, STATE, digest, identity, protection, require
from c3 import routes, run, transfer, unmanaged, verify


EXPECTED = """
table inet dory_pilot {
  chain input {
    type filter hook input priority 0; policy drop;
    iifname "lo" accept
    iifname "pilot0" ip saddr 172.31.253.2 ip daddr 172.31.253.1 tcp dport 3128 ct state { new, established } accept
  }
  chain output {
    type filter hook output priority 0; policy drop;
    oifname "lo" accept
    oifname "pilot0" ip saddr 172.31.253.1 ip daddr 172.31.253.2 tcp sport 3128 ct state established accept
  }
  chain forward {
    type filter hook forward priority 0; policy drop;
  }
}
"""


def normalize(text):
    text = re.sub(r"\bpriority filter\b", "priority 0", text)
    states = r"(?:new\s*,\s*established|established\s*,\s*new)"
    text = re.sub(rf"\bct state (?:\{{\s*{states}\s*\}}|{states})(?=\s+accept\b)",
                  "ct state { new, established }", text)
    return " ".join(text.split())


def verify_firewall(live):
    require(normalize(live) == normalize(EXPECTED), "Unexpected firewall rules or rendering")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest_sha256")
    verify(parser.parse_args().manifest_sha256)
    nic, link = identity()
    require(nic == "pilot0" and "UP" in link["flags"], "Private interface is not up")
    addresses = [(entry["family"], f'{entry["local"]}/{entry["prefixlen"]}')
                 for entry in link.get("addr_info", [])]
    require(addresses == [("inet", ADDRESS)], f"Unexpected pilot addresses: {addresses}")
    for key, expected in SETTINGS.items():
        require(run("sysctl", "-n", f"net.ipv6.conf.pilot0.{key}") == expected,
                f"Unexpected IPv6 pilot setting: {key}")
    unmanaged(nic)
    protection()
    routes(configured=True)
    transfer()
    live = run("nft", "-nn", "-s", "list", "ruleset")
    print(live)
    verify_firewall(live)
    stage = Path(STATE, "squid.conf")
    require(stage.is_file() and not stage.is_symlink() and digest(stage) == digest(SQUID),
            "Missing or altered staged Squid candidate")
    for command in (("ip", "-br", "address"), ("ip", "-4", "route", "show", "table", "all"),
                    ("ip", "-6", "route", "show", "table", "all"), ("ss", "-lntup")):
        print(run(*command))
    print("Current-boot offline acceptance passed. Traffic, confinement and reboot remain open.")


if __name__ == "__main__":
    main()
