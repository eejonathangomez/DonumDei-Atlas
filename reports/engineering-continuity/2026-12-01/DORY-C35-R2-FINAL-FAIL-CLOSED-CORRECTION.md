# DORY-C35-R2-FINAL-FAIL-CLOSED-CORRECTION

**Task:** `DORY-C35-R2-FINAL-FAIL-CLOSED-CORRECTION-V1`  
**When:** 2026-12-02 America/Los_Angeles  
**Baseline tip:** `00d2452` (C35-R2 qualification preserved)  
**Authority:** STOP asserted; AUTO-READY NO; no live attach/apply

## Verdict

**PASS WITH CONDITIONS — C35-R3 fail-closed correction prepared (MOCKED); STOP AT LIVE-AUTH BOUNDARY**

Atlas fail-closed findings against C35-R2 closed in separately versioned **C35-R3**. Prior C35-R1 / C35-R2 / C34-C4 / approved R2 bytes preserved. Live Ubuntu **not** run.

## Fingerprints

| Artifact | SHA-256 | Notes |
| --- | --- | --- |
| C35-R3 ISO | `f81078d5b21552935e4b4a778e852225899eeaa9b4897d66528d7325d899564a` | 159744 / `DORYC35R3` |
| RUN.SH | `589bb3fd0f61ba9a75443ad4dce873ba01737a44fc36402be609befe7446e032` | wrapper pin MATCH |
| guest_coordinator.py | `785bdbaedce456fa172d3e8dcf232aa0a061ff96b11fbb94d2ba215801c4b5e0` | R3 fail-closed |
| containment_r2.py | `65da8e76856431c4abb4141d0cb18b43e2e76997b454fca58a433c42a6a91592` | accept/export/allowlist |
| C35-R2 ISO | `202315576dff0d5b2192d56b4aa29ab3a984b4a267f71842869187277c9f37ca` | preserved |
| C35-R1 ISO | `c98f08b40af722acd14cc0baa05da22646189a7a876b772e25cc265865c324e1` | preserved |
| C4 ISO | `b85f987fe95405f7414fa96f5dcbcabcaf4215ff691be11a7309a2f400543ff7` | preserved |
| R2 ISO | `cc0260ee04856ae73210559e4b971fa6a11f12d437914f7072b7951032da2b0d` | preserved |

## Tests (all MOCKED; live NOT RUN)

| Suite | Label | Result |
| --- | --- | --- |
| `test_fail_closed_r3_behavior.py` | MOCKED_HOST | 11/11 OK |
| `test_delivery_r3_behavior.py` | MOCKED_HOST_GIT_BASH | 10/10 OK |
| `test_containment_r2.py` | MOCKED | 14/14 OK |

## Host

Preflight **PASS 11/11** at `2026-12-02T17:50:05.6140810-08:00` America/Los_Angeles; 4 VMs Off; DVD empty; STOP asserted; AUTO-READY absent.

## Exact next

Founder-authorized `DORY-C35-CONTAINMENT-R2-LIVE-APPLICATION-WINDOW-V1` using newly reviewed **C35-R3** ISO only, with separate Founder auth. No merge.
