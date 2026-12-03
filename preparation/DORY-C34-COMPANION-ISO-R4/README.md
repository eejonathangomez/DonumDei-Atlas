# DORY-C34 Companion ISO C4 (`DORYC34C4`)

Status: `PREPARED / NOT ATTACHED` — umount-busy correction candidate for Atlas/Founder review.
Authority: `NONE`. Does **not** modify approved `DORY-C34-R2.iso` / `STAGE.PY` / `PAYLOAD.ZIP`.
Does **not** overwrite C1 (`DORYC34C1`), C2 (`DORYC34C2`), or C3 (`DORYC34C3`).

## Correction vs C3 (live FAIL WITH CONDITIONS)

Live C3 (`2026-12-02`): preflight=0, validate=0, cleanup umount busy → `final=2`.

**CONFIRMED:** invoking `bash /mnt/c34c3/RUN.SH` left the optical mount busy at cleanup (`umount: /mnt/c34c3: target is busy`).

**INFERENCE (strong, standard Bash):** the interpreting Bash keeps an open FD on the script path under the ISO9660 mount; that holder is sufficient for umount busy. Full kernel busy-repro was not available on the Windows host (no Ubuntu WSL guest); MOCKED stubs cover the refuse/stage path.

**C4 fix:** hash-verify wrapper, copy to `/root/dory-c34-c4-run.XXXXXX`, `exec` off-optical before main work; cleanup `cd /`, refuse umount if still executing from optical; no lazy/force umount; no arbitrary kill; cleanup FAIL stays nonzero; marker only after cleanup PASS.

## Fingerprints

See `SHA256SUMS.txt`. ISO label `DORYC34C4`.

## Founder one-liner (only after authorized attach of **this** ISO)

After guest login + `sudo -i` (optional ISO pin from host verify):

```bash
mkdir -p /mnt/c34c4 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34c4 && bash /mnt/c34c4/RUN.SH
```

## Qualification

`test_companion_c4_behavior.py` — **17/17 OK** (`QUALIFICATION_MODE=MOCKED_HOST_GIT_BASH`).
Prior companions re-run: C3 **23/23**, C2 **11/11** OK (unchanged trees).
Not actual Ubuntu guest qualification.
