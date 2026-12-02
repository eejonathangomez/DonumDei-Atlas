# DORY-C34 Companion ISO C3 (`DORYC34C3`)

Status: `PREPARED / NOT ATTACHED` — final engineering correction candidate for Atlas/Founder review.
Authority: `NONE`. Does **not** modify approved `DORY-C34-R2.iso` / `STAGE.PY` / `PAYLOAD.ZIP`.
Does **not** overwrite C1 (`DORYC34C1`) or C2 (`DORYC34C2`).

## Corrections vs C2

- Admin NIC **IFF_UP** check independent of carrier/operstate
- Mount contract: SOURCE=/dev/sr0, FSTYPE=iso9660, LABEL=DORYC34C3, options ro,nosuid,nodev,noexec
- Host independent full ISO fingerprint before deploy (SHA256SUMS); optional guest `DORY_C34_ISO_PIN`
- Wrapper integrity before invoke; case-insensitive optical filenames
- Trap cleanup on INT/TERM/EXIT; sync/hash failure propagation
- Duplicate validation refused (marker + exclusive lock)
- Two-file launch staging preserved (byte-identical approved launcher+archive)

## Fingerprints

See `SHA256SUMS.txt`. ISO label `DORYC34C3`.

## Founder one-liner (only after authorized attach of **this** ISO)

After guest login + `sudo -i` (optional ISO pin from host verify):

```bash
mkdir -p /mnt/c34c3 && mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34c3 && bash /mnt/c34c3/RUN.SH
```

## Qualification

`test_companion_c3_behavior.py` — **23/23 OK** (`QUALIFICATION_MODE=MOCKED_HOST_GIT_BASH`). Not actual Ubuntu guest qualification.
