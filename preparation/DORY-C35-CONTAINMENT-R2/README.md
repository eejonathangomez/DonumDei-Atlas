# DORY Gate C.3.5 Containment R2 Candidate

Integrated current-boot containment candidate reconciling `DORY-C35-CONTAINMENT-R1` (`journal.py` preserved unchanged) with the approved `DORY-C3/C34-R2` payload contracts (`SHA256SUMS`, `DORY-Pilot-Gateway.nft`, `DORY-Pilot-Gateway.squid.conf`, `90-dory-c3.yaml`, `c3.py`, `c3_accept.py`).

LOCAL CANDIDATE ONLY. Not authorized for guest installation, ISO rebuild, or live execution.

## Covered Gate C.3.5 Invariants

1. Exact preflight-to-manifest binding (`preflight.json` bound to `manifest_sha256` and `boot_id`)
2. Same-boot validation (`validate` requires current-boot `preflight.json` with `exit_code == 0`)
3. Successful parser evidence (`validate.json` records `netplan`, `nft`, `squid`, `apparmor` exit `0`)
4. Durable journal reservation (`journal.json` reserved and fsynced before `nft -f`)
5. Crash-consistent atomic JSON transitions at every phase (`reserved` -> `snapshotted` -> `firewall_applied` -> `link_up` -> `accepted` / `stopped` / `rollback_link_down` -> `firewall_retained` | `rollback_complete`)
6. Firewall-first application (`nft -f` before `eth0` rename, IPv6 sysctls, address add, link up)
7. Policy verification before link activation (live `nft` normalized against R2 `c3_accept.EXPECTED` before `firewall_applied` and before link up)
8. Safe interruption handling (`SIGTERM`/`SIGHUP`/`SIGINT` persist `stopped` + `hold_down` without deleting firewall)
9. Incomplete journal refusal (`rollback` and `recover` refuse firewall deletion when journal is missing, wrong boot/manifest, unverified, or pre-firewall)
10. Link-down confirmation before firewall deletion (explicit `"UP" not in flags` + `link_down_confirmed=True` + policy unchanged + Squid SHA-256 unchanged before `nft delete table inet dory_pilot`)
