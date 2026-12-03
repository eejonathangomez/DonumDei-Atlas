#!/usr/bin/env bash
# Gate C.3.4 R2 COMPANION C2 optical delivery wrapper (fail-closed).
# Label: DORYC34C2. Distinct from approved DORY-C34-R2.iso (DORYC34R2) and C1 (DORYC34C1).
#
# Mount contract (ONE owner):
#   Founder one-liner performs the SINGLE optical mount to /mnt/c34c2, then execs this script.
#   This script NEVER mounts /dev/sr0. It verifies the mount, then owns umount in cleanup.
#
# Launcher contract:
#   Approved stage.py requires exactly {stage.py, payload.zip} in its parent directory.
#   This wrapper securely copies those two files into a dedicated root-owned launch dir.
#
# Explicit RCs — never depend exclusively on errexit.

EXPECTED_MAC="00:15:5d:01:34:02"
STAGE_PIN="809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7"
ARCHIVE_PIN="cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56"
MANIFEST_PIN="5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"
# Filled after final script freeze via WRAPPER.SHA256 on media (verified before run).
OPTICAL_MNT="/mnt/c34c2"

assert_isolated() {
  local lines phys addr nft_out nft_rc ip_rc count mac routes4 routes6

  ip -br link >/dev/null
  ip_rc=$?
  if [ "$ip_rc" -ne 0 ]; then
    echo "assert_isolated: ip -br link failed (rc=$ip_rc)" >&2
    return 1
  fi

  lines="$(ip -br link)"
  ip_rc=$?
  if [ "$ip_rc" -ne 0 ]; then
    echo "assert_isolated: ip -br link capture failed (rc=$ip_rc)" >&2
    return 1
  fi

  if ! printf '%s\n' "$lines" | grep -Eq '^lo[[:space:]]'; then
    echo "assert_isolated: lo interface missing" >&2
    return 1
  fi

  phys="$(printf '%s\n' "$lines" | awk '$1!="lo" {print $1}')"
  count="$(printf '%s\n' "$phys" | sed '/^$/d' | wc -l | tr -d '[:space:]')"
  if [ "$count" != "1" ]; then
    echo "assert_isolated: unexpected physical NIC inventory: [$phys]" >&2
    return 1
  fi
  if [ "$phys" != "eth0" ]; then
    echo "assert_isolated: expected eth0, got [$phys]" >&2
    return 1
  fi

  if ! printf '%s\n' "$lines" | grep -Eq '^eth0[[:space:]]+DOWN([[:space:]]|$)'; then
    echo "assert_isolated: eth0 is not administratively DOWN" >&2
    return 1
  fi

  mac="$(cat /sys/class/net/eth0/address 2>/dev/null | tr 'A-F' 'a-f')"
  if [ "$mac" != "$EXPECTED_MAC" ]; then
    echo "assert_isolated: unexpected eth0 MAC [$mac] expected [$EXPECTED_MAC]" >&2
    return 1
  fi

  addr="$(ip -br addr show eth0)"
  ip_rc=$?
  if [ "$ip_rc" -ne 0 ]; then
    echo "assert_isolated: ip -br addr show eth0 failed (rc=$ip_rc)" >&2
    return 1
  fi
  if printf '%s\n' "$addr" | grep -Eq '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+'; then
    echo "assert_isolated: eth0 still addressed: $addr" >&2
    return 1
  fi
  if printf '%s\n' "$addr" | awk '{for (i = 3; i <= NF; i++) if ($i ~ /::/ || (gsub(/:/, "&", $i) > 5)) found=1} END {exit found ? 0 : 1}'; then
    echo "assert_isolated: eth0 still addressed: $addr" >&2
    return 1
  fi

  routes4="$(ip -4 route show)"
  ip_rc=$?
  if [ "$ip_rc" -ne 0 ]; then
    echo "assert_isolated: ip -4 route show failed (rc=$ip_rc)" >&2
    return 1
  fi
  if [ -n "$routes4" ]; then
    echo "assert_isolated: unexpected IPv4 routes: [$routes4]" >&2
    return 1
  fi

  routes6="$(ip -6 route show)"
  ip_rc=$?
  if [ "$ip_rc" -ne 0 ]; then
    echo "assert_isolated: ip -6 route show failed (rc=$ip_rc)" >&2
    return 1
  fi
  # Allow only kernel local/multicast noise that does not involve eth0 unicast routing.
  if printf '%s\n' "$routes6" | grep -Eq 'eth0|default|via'; then
    echo "assert_isolated: unexpected IPv6 routes: [$routes6]" >&2
    return 1
  fi

  nft_out="$(nft list tables 2>/dev/null)"
  nft_rc=$?
  if [ "$nft_rc" -ne 0 ]; then
    echo "assert_isolated: nft list tables failed (rc=$nft_rc)" >&2
    return 1
  fi
  if [ -n "$nft_out" ]; then
    echo "assert_isolated: unexpected nftables tables: [$nft_out]" >&2
    return 1
  fi
  return 0
}

run_companion_c2() {
  local optical=""
  local inventory=""
  local pin_file=""
  local expected_wrap=""
  local actual_wrap=""
  local launch_dir=""
  local out=""
  local rc=1
  local stage_path=""
  local stage_line=""
  local evdir=""
  local staged=""
  local f=""
  local cleanup_iso_rc=0
  local cleanup_umount_rc=0
  local cleanup_launch_rc=0
  local final_rc=0
  local sync_rc=0
  local hash_rc=0
  local own_umount=0

  cleanup() {
    assert_isolated
    cleanup_iso_rc=$?

    if [ -n "$launch_dir" ] && [ -d "$launch_dir" ]; then
      rm -rf -- "$launch_dir" || cleanup_launch_rc=4
    fi

    if [ "$own_umount" -eq 1 ]; then
      if umount "$OPTICAL_MNT"; then
        if mountpoint -q "$OPTICAL_MNT"; then
          echo "cleanup: $OPTICAL_MNT still mounted after umount" >&2
          cleanup_umount_rc=2
        else
          own_umount=0
          cleanup_umount_rc=0
        fi
      else
        echo "cleanup: umount $OPTICAL_MNT failed" >&2
        cleanup_umount_rc=2
      fi
    else
      cleanup_umount_rc=0
    fi

    if [ "$cleanup_iso_rc" -ne 0 ] || [ "$cleanup_umount_rc" -ne 0 ] || [ "$cleanup_launch_rc" -ne 0 ]; then
      if [ "$cleanup_iso_rc" -ne 0 ]; then
        final_rc=3
      elif [ "$cleanup_umount_rc" -ne 0 ]; then
        final_rc="$cleanup_umount_rc"
      else
        final_rc="$cleanup_launch_rc"
      fi
      echo "cleanup: FAIL isolation_rc=$cleanup_iso_rc umount_rc=$cleanup_umount_rc launch_rc=$cleanup_launch_rc final=$final_rc (validation_rc=$rc)" >&2
      return "$final_rc"
    fi

    final_rc="$rc"
    echo "cleanup: PASS isolation+umount; preserving validation_rc=$final_rc" >&2
    return "$final_rc"
  }

  if ! assert_isolated; then
    return 1
  fi

  # Optical must already be mounted by the Founder one-liner — never remount here.
  if ! mountpoint -q "$OPTICAL_MNT"; then
    echo "optical mount missing at $OPTICAL_MNT (Founder one-liner must mount once; RUN.SH never mounts)" >&2
    return 1
  fi
  own_umount=1
  optical="$OPTICAL_MNT"

  if [ "$(blkid -s LABEL -o value /dev/sr0)" != "DORYC34C2" ]; then
    echo "optical label mismatch (expected DORYC34C2)" >&2
    cleanup
    return $?
  fi

  # Sorted inventory (LC_ALL=C): payload.zip, run.sh, stage.py, wrapper.sha256
  inventory="$(ls -1A "$optical" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')"
  if [ "$inventory" != "payload.zip run.sh stage.py wrapper.sha256 " ]; then
    echo "unexpected optical inventory: [$inventory]" >&2
    rc=1
    cleanup
    return $?
  fi

  # Verify wrapper fingerprint before any launcher execution.
  pin_file="$(find "$optical" -maxdepth 1 -iname wrapper.sha256 -print)"
  if [ -z "$pin_file" ]; then
    echo "wrapper.sha256 missing" >&2
    rc=1
    cleanup
    return $?
  fi
  expected_wrap="$(tr -d '[:space:]' <"$pin_file" | tr 'A-F' 'a-f')"
  actual_wrap="$(sha256sum "$optical/RUN.SH" 2>/dev/null | awk '{print $1}')"
  if [ -z "$actual_wrap" ]; then
    actual_wrap="$(sha256sum "$optical/run.sh" 2>/dev/null | awk '{print $1}')"
  fi
  if [ -z "$expected_wrap" ] || [ "$actual_wrap" != "$expected_wrap" ]; then
    echo "wrapper fingerprint mismatch expected=[$expected_wrap] actual=[$actual_wrap]" >&2
    rc=1
    cleanup
    return $?
  fi

  stage_path="$(find "$optical" -maxdepth 1 -iname stage.py -print)"
  if [ -z "$stage_path" ]; then
    echo "stage.py missing on optical media" >&2
    rc=1
    cleanup
    return $?
  fi
  if ! echo "$STAGE_PIN  $stage_path" | sha256sum -c -; then
    echo "STAGE.PY SHA-256 mismatch" >&2
    rc=1
    cleanup
    return $?
  fi

  # Secure two-file launch dir for approved launcher inventory contract.
  launch_dir="$(mktemp -d /root/dory-c34-c2-launch.XXXXXX)" || return 1
  chmod 700 "$launch_dir" || { rc=1; cleanup; return $?; }
  # Byte-for-byte copies of approved optical files only.
  if ! cp -f -- "$stage_path" "$launch_dir/stage.py"; then
    echo "failed to stage stage.py" >&2
    rc=1
    cleanup
    return $?
  fi
  if ! cp -f -- "$(find "$optical" -maxdepth 1 -iname payload.zip -print)" "$launch_dir/payload.zip"; then
    echo "failed to stage payload.zip" >&2
    rc=1
    cleanup
    return $?
  fi
  chmod 600 "$launch_dir/stage.py" "$launch_dir/payload.zip" || { rc=1; cleanup; return $?; }
  chown root:root "$launch_dir" "$launch_dir/stage.py" "$launch_dir/payload.zip" || { rc=1; cleanup; return $?; }

  if [ "$(ls -1A "$launch_dir" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')" != "payload.zip stage.py " ]; then
    echo "launch dir inventory must be exactly payload.zip stage.py" >&2
    rc=1
    cleanup
    return $?
  fi
  if ! echo "$STAGE_PIN  $launch_dir/stage.py" | sha256sum -c -; then
    echo "staged stage.py hash mismatch" >&2
    rc=1
    cleanup
    return $?
  fi
  if ! echo "$ARCHIVE_PIN  $launch_dir/payload.zip" | sha256sum -c -; then
    echo "staged payload.zip hash mismatch" >&2
    rc=1
    cleanup
    return $?
  fi
  if ! cmp -s -- "$stage_path" "$launch_dir/stage.py"; then
    echo "staged stage.py is not byte-identical to optical copy" >&2
    rc=1
    cleanup
    return $?
  fi
  if ! cmp -s -- "$(find "$optical" -maxdepth 1 -iname payload.zip -print)" "$launch_dir/payload.zip"; then
    echo "staged payload.zip is not byte-identical to optical copy" >&2
    rc=1
    cleanup
    return $?
  fi

  out="$(mktemp)"
  # Run approved launcher from the two-file directory (cwd + script parent both satisfy contract).
  ( cd "$launch_dir" && python3 -IB ./stage.py ) >"$out" 2>&1
  rc=$?
  cat "$out"

  stage_line="$(grep -E '^Staged at .*evidence at ' "$out" | tail -n 1 || true)"
  if [ -z "$stage_line" ]; then
    echo "missing launcher staged/evidence line" >&2
    rc=1
    cleanup
    return $?
  fi

  evdir="${stage_line##*evidence at }"
  staged="${stage_line#Staged at }"
  staged="${staged%%; evidence at *}"
  if [ ! -d "$evdir" ] || [ ! -d "$staged" ]; then
    echo "staged/evidence directories missing" >&2
    rc=1
    cleanup
    return $?
  fi

  if ! printf '%s\n' "$staged" "$ARCHIVE_PIN" "$MANIFEST_PIN" | cmp -s - "$evdir/provenance.txt"; then
    echo "provenance.txt does not match this invocation" >&2
    rc=1
    cleanup
    return $?
  fi

  for f in provenance.txt preflight.log preflight.exit validate.log validate.exit; do
    if [ ! -f "$evdir/$f" ] || [ ! -s "$evdir/$f" ]; then
      echo "missing or empty evidence file: $f" >&2
      rc=1
      cleanup
      return $?
    fi
  done

  if [ "$(tr -d '[:space:]' <"$evdir/preflight.exit")" != "0" ]; then
    echo "preflight.exit is not 0" >&2
    rc=1
    cleanup
    return $?
  fi

  if [ "$rc" -eq 0 ]; then
    if [ "$(tr -d '[:space:]' <"$evdir/validate.exit")" != "0" ]; then
      echo "validate.exit must be 0 when launcher rc=0" >&2
      rc=1
      cleanup
      return $?
    fi
  else
    if [ "$(tr -d '[:space:]' <"$evdir/validate.exit")" = "0" ]; then
      echo "validate.exit must be nonzero when launcher rc!=0" >&2
      cleanup
      return $?
    fi
  fi

  sync
  sync_rc=$?
  if [ "$sync_rc" -ne 0 ]; then
    echo "sync failed (rc=$sync_rc)" >&2
    rc=1
    cleanup
    return $?
  fi

  ls -la "$evdir" || { rc=1; cleanup; return $?; }
  sha256sum "$evdir"/provenance.txt "$evdir"/preflight.log "$evdir"/preflight.exit "$evdir"/validate.log "$evdir"/validate.exit
  hash_rc=$?
  if [ "$hash_rc" -ne 0 ]; then
    echo "evidence sha256sum failed (rc=$hash_rc)" >&2
    rc=1
    cleanup
    return $?
  fi

  cleanup
  return $?
}

if [ "${BASH_SOURCE[0]}" = "$0" ] || [ -n "${DORY_C34_FORCE_MAIN:-}" ]; then
  run_companion_c2
  exit $?
fi
