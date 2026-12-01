# DORY C.3.5 containment preparation R1

CANDIDATE. NOT QUALIFIED. NOT A GUEST PAYLOAD.

This directory is the bounded host-side correction for Gate C.3.5. It does not modify `artifacts/DORY-C3/C34-R2`, and it does not apply firewall, address, Squid, or AppArmor configuration.

The reviewed R2 file `payload/c3.py` already has the right safety instincts: default-deny firewall before the link is brought up, link-down before firewall removal, and refusal to delete a firewall whose live policy differs from the saved policy. The crash window is the part that needs a smaller journal, not a new architecture.

## Smallest correction

1. Persist a root-owned journal on the current boot, with an `fsync`, before `nft -f`. Record the boot id, preflight exit 0, and the exact manifest pin.
2. After `nft -f`, compare the live ruleset with the expected policy. Only then record `firewall_applied` and fsync again.
3. Bring the link up only from `firewall_applied`.
4. On interrupt, hard kill, or a missing journal while a firewall exists: bring the link down and retain the firewall. Delete it only when the journal reached a verified policy, the link-down is confirmed, and the live policy is unchanged.
5. Keep acceptance observational. The gate also requires the same-boot preflight record. Acceptance does not authorize firewall deletion.
6. Copy the volatile `/run` evidence to a root-owned directory on the guest disk before shutdown. `/run` does not survive power-off.
7. Do not start Squid, unmask services, write `/etc/netplan`, or install a persistent nftables ruleset in this gate.

`journal.py` encodes those transitions. `test_journal.py` exercises them on the host. Guest integration remains unauthorized until Gate C.3.4 R2 validation passes and the Founder authorizes a separate application window.

## Watchdog

- **Scope:** OK — journal transitions only. R2 bytes were not edited.
- **Architecture:** OK — pure logic, no guest command layer.
- **Tests:** OK — host `unittest` covers preflight binding, firewall-first order, partial failure, hard kill, changed policy, and link-down before deletion.
- **Docs:** OK — this note states what is not authorized.
- **Expandability:** NOTE — a later guest patch should call these functions. It should not grow a second containment design.
