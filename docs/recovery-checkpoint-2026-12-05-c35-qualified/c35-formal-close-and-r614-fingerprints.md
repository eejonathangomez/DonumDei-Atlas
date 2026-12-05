# Gate C.3.5 formal close and R6.1.4 qualified fingerprints

**Verdict:** C.3.5 **CLOSED** on candidate `v2.1-c35-r6.1.4-integrity-pin-sync`  
**LIVE auth:** `DORY-C35-R6.1.4-INTEGRITY-PIN-SYNC-LIVE-QUALIFICATION-V1`  
**Evaluated:** 2026-12-05 America/Los_Angeles  
**Evidence root (Project store):** `internal/c35-r614-integrity-pin-sync-live-containment-2026-12-05/`

## Formal closure gates (all PASS)

| Gate | Result |
| --- | --- |
| Atlas fingerprint bind | PASS |
| Offline integrity / production-path / CT | 11/11 · 7/7 · 18/18 |
| Pin triple (coord = RUN = sha256(SHA256SUMS)) | `f2978fc1cbcec00b77d66ff3db3295f6ab993b9b724e740963ea3cd0c34c1270` |
| LIVE op `\|r6.1.4-1` / `integrity_pin_sync_bounded` | PASS · EXEC_OK · verifiedLive=true · mock=false |
| Delivery / firewall accept / rollback | accepted · policy_verified · link_down_confirmed |
| NFT semantic compare | equal=true |
| Host preflight pre/post + checkpoint | PASS 11/11 |
| STOP / AUTO-READY | STOP held · AUTO-READY NO |

## Qualified artifact fingerprints

| Artifact | SHA-256 | Bytes |
| --- | --- | --- |
| ISO `DORY-C35-R6.1.4-INTEGRITY-PIN-SYNC-CONTAINMENT-DELIVERY.iso` | `a611626c5aa46837c0aaa60bef8ad46c4545d4a487b5ca9ca05e68449bf8bb6d` | 161792 |
| MANIFEST_PIN / SHA256SUMS | `f2978fc1cbcec00b77d66ff3db3295f6ab993b9b724e740963ea3cd0c34c1270` | 418 |
| Guest core | `e079a0a0a17c286d238b49d98e500d0c7fbdddb3040c127358ff889a7c9482a9` | — |
| Guest allowlist | `7f2dd78c2eae52f81d99ab651426009b33e6e2243c61dd334e144df826080354` | — |
| job.sh (job-media only; not on optical) | `ceac7fde14dbd8376fc879e784f3f7699b203733b478023788c274e845f7f19c` | 285 |

Optical label `DORYC35R61` · mount `/mnt/c35r61` · `job_sh_on_optical=false`.

## Historical candidates preserved (frozen)

| Candidate | ISO SHA-256 | Bytes |
| --- | --- | --- |
| R6 | `7dc0f175db7f5dca192c0f5b421cf648811ed6bcc7a1efe0ef57305a2a05c3c5` | 159744 |
| R6.1 | `0f3d6fa4483f203327453ff780c530e60d5ad357e3628fd4a70bbe2587e39af3` | 161792 |
| R6.1.1 | `26ac5517ff1c086820411f1f0cd32e5efd80e44d4bfbb26d4e2499a3dca68b3b` | 163840 |
| R6.1.2 | `d289d92421ab663eec0694e059028626da9e2acf948401e0c378321a864de4fd` | 163840 |
| R6.1.3 | `9ad70ec02a932e484791af0ce7f849b2045db8547926b03e0ce2d5fc0b780056` | 161792 |

R6.1.3 stale-pin RCA retained: hardcoded MANIFEST_PIN `92beb2ca…` ≠ SHA256SUMS `f2978fc1…`.

## Explicit non-claims

No C.4 live · no Worker · no STOP release · no AUTO-READY · no canonical merge · no broker / control writes.
