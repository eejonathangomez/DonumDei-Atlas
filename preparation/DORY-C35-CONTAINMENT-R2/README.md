# DORY Gate C.3.5 Containment R2 Candidate

Integrated current-boot containment candidate reconciling `DORY-C35-CONTAINMENT-R1` (`journal.py` preserved unchanged) with the approved `DORY-C3/C34-R2` payload contracts (`SHA256SUMS`, `DORY-Pilot-Gateway.nft`, `DORY-Pilot-Gateway.squid.conf`, `90-dory-c3.yaml`, `c3.py`, `c3_accept.py`).

LOCAL CANDIDATE ONLY. Not authorized for guest installation, ISO rebuild, or live execution.

## Implemented Safeguards (`VERIFIED` in Host Adversarial Tests)

1. **Full-lifecycle concurrency locking:** Exclusive non-blocking lock (`fcntl.flock` / `msvcrt.locking`) acquired across `preflight`, `validate`, `apply`, `record_acceptance`, `rollback`, `transfer`, `reconcile_after_crash`, and `export_evidence`.
2. **Trusted state-directory ownership & permissions:** On POSIX (`os.name == "posix"` or `posix_security_enforced=True` in tests), enforces plain non-symlink directory, `uid == 0` ownership, `(mode & 0o077) == 0`, and `0o700` dir / `0o600` file permissions. Note: on Windows hosts (`os.name != "posix"`), NTFS ACLs do not map to POSIX `0o700`/`0o600`; POSIX ownership/mode rejection is explicitly verified via injected `dir_security_provider` in `test_containment_r2.py`.
3. **Crash-consistent firewall boundary & post-kill reconciliation:** Persists durable `applying_firewall` journal phase before `nft -f`; `recover()` and `reconcile_after_crash()` deterministically force `hold_down()` and retain any live firewall (`firewall_retained`) if killed before `policy_verified=True`.
4. **Enforced link-down recovery:** `hold_down()` and `rollback()` run `ip link set dev <nic> down` AND re-read `ip -j address show` to confirm `"UP" not in flags`; failed or sticky-UP links record `link_down_confirmed=False` and refuse `nft delete table inet dory_pilot`.
5. **Command execution timeouts:** `SubprocessRunner(timeout=15.0)` passes `timeout=` to `subprocess.run`, returning `rc=124` on `TimeoutExpired` so hung binaries raise `Refuse`, retain fail-closed state, and release the lock.
6. **Expected-policy & sole-table ownership verification:** `pilot_policy()`, `apply()`, `record_acceptance()`, and `rollback()` require sole `table inet dory_pilot` ownership AND exact normalized match against `c3_accept.EXPECTED` (rejecting both tampered live rulesets and tampered `journal["policy"]`).
7. **Persistent fsynced evidence before shutdown:** `preflight.json`, `validate.json`, `journal.json`, `before.*` snapshots, and `squid.conf` are written via `mkstemp` + `os.fsync` + `os.replace` + directory `os.fsync` (`0o600` on POSIX), and verified non-empty/valid-JSON by `verify_persisted_evidence()` / `export_evidence()`.

## Proposed / Unverified Safeguards (`UNVERIFIED` on Live Ubuntu Guest)

- Live Ubuntu 24.04 kernel/AppArmor/nftables/Squid/netplan execution inside `DORY-Pilot-Gateway` remains `UNVERIFIED` until a separately authorized Gate C.3.5 execution window. All 14 tests in `test_containment_r2.py` exercise real `ContainmentR2` logic and real read-only R2 payload files paired with an explicitly `MOCKED` `FakeGatewayRunner`.
