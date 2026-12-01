# DORY Gate C.3.4 Host Safety Preflight R1

Read-only consolidated host safety preflight for Gate C.3.4 R2 (`DORY-Pilot-Gateway`).
LOCAL CANDIDATE ONLY. Not authorized for VM start, ISO attachment, STOP release, or Git publication.

## Usage

Live host preflight (read-only):

```powershell
powershell -NoProfile -File .\Invoke-DoryC34HostPreflight.ps1
```

Optional JSON artifact output:

```powershell
powershell -NoProfile -File .\Invoke-DoryC34HostPreflight.ps1 -JsonOutputPath .\preflight-result.json
```

Fixture-driven synthetic test mode:

```powershell
powershell -NoProfile -File .\Invoke-DoryC34HostPreflight.ps1 -FixtureJsonPath .\fixture.json
```

## Exit codes (fail-closed)

- `0`: Overall verdict `PASS` (all 9 check groups `PASS`)
- `1`: Overall verdict `FAIL` (one or more check groups `FAIL`)
- `2`: Overall verdict `UNKNOWN` (no `FAIL`, one or more check groups `UNKNOWN`, e.g. privilege-denied or missing file)
