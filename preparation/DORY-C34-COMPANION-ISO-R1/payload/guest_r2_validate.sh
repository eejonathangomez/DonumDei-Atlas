#!/usr/bin/env bash
# Gate C.3.4 R2 COMPANION optical delivery wrapper (fail-closed). Distinct from approved DORY-C34-R2.iso.
# COMPANION CANDIDATE ONLY. Approved R2 ISO/STAGE.PY/PAYLOAD.ZIP bytes remain unmodified; this media is separately labeled DORYC34C1.
#
# Explicit RC handling: never relies exclusively on `set -e`.
# Cleanup always attempts safe unmount, propagates isolation/unmount
# failures as nonzero, and preserves the original validation RC only when
# cleanup succeeds.

assert_isolated() {
  local lines phys addr nft_out nft_rc ip_rc count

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

  addr="$(ip -br addr show eth0)"
  ip_rc=$?
  if [ "$ip_rc" -ne 0 ]; then
    echo "assert_isolated: ip -br addr show eth0 failed (rc=$ip_rc)" >&2
    return 1
  fi
  # `ip -br addr` shows: IFACE STATE [MAC] [ADDR...]. Detect IPv4/IPv6 without mistaking MAC colons.
  if printf '%s\n' "$addr" | grep -Eq '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+'; then
    echo "assert_isolated: eth0 still addressed: $addr" >&2
    return 1
  fi
  if printf '%s\n' "$addr" | awk '{for (i = 3; i <= NF; i++) if ($i ~ /::/ || (gsub(/:/, "&", $i) > 5)) found=1} END {exit found ? 0 : 1}'; then
    echo "assert_isolated: eth0 still addressed: $addr" >&2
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

run_guest_r2_validate() {
  local mounted=0
  local out=""
  local rc=1
  local stage_path=""
  local stage_line=""
  local evdir=""
  local staged=""
  local f=""
  local cleanup_iso_rc=0
  local cleanup_umount_rc=0
  local final_rc=0

  cleanup() {
    # Explicit RCs — do not depend on errexit; attempt unmount even if isolation fails.
    assert_isolated
    cleanup_iso_rc=$?

    if [ "$mounted" -eq 1 ]; then
      if umount /mnt/c34r2; then
        if mountpoint -q /mnt/c34r2; then
          echo "cleanup: /mnt/c34r2 still mounted after umount" >&2
          cleanup_umount_rc=2
        else
          mounted=0
          cleanup_umount_rc=0
        fi
      else
        echo "cleanup: umount /mnt/c34r2 failed" >&2
        cleanup_umount_rc=2
      fi
    else
      cleanup_umount_rc=0
    fi

    if [ "$cleanup_iso_rc" -ne 0 ] || [ "$cleanup_umount_rc" -ne 0 ]; then
      if [ "$cleanup_iso_rc" -ne 0 ]; then
        final_rc=3
      else
        final_rc="$cleanup_umount_rc"
      fi
      echo "cleanup: FAIL isolation_rc=$cleanup_iso_rc umount_rc=$cleanup_umount_rc final=$final_rc (validation_rc=$rc)" >&2
      return "$final_rc"
    fi

    final_rc="$rc"
    echo "cleanup: PASS isolation+umount; preserving validation_rc=$final_rc" >&2
    return "$final_rc"
  }

  if ! assert_isolated; then
    return 1
  fi

  if [ "$(blkid -s LABEL -o value /dev/sr0)" != "DORYC34C1" ]; then
    echo "optical label mismatch" >&2
    return 1
  fi

  if ! mkdir -p /mnt/c34r2; then
    return 1
  fi
  if ! mount -o ro,nosuid,nodev,noexec /dev/sr0 /mnt/c34r2; then
    return 1
  fi
  mounted=1

  if [ "$(ls -1A /mnt/c34r2 | tr 'A-Z' 'a-z' | sort | tr '\n' ' ')" != "run.sh payload.zip stage.py " ]; then
    echo "unexpected optical inventory" >&2
    rc=1
    cleanup
    return $?
  fi

  stage_path="$(find /mnt/c34r2 -maxdepth 1 -iname stage.py -print)"
  if [ -z "$stage_path" ]; then
    echo "stage.py missing on optical media" >&2
    rc=1
    cleanup
    return $?
  fi

  if ! echo "809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7  $stage_path" | sha256sum -c -; then
    echo "STAGE.PY SHA-256 mismatch" >&2
    rc=1
    cleanup
    return $?
  fi

  out="$(mktemp)"
  python3 -IB "$stage_path" >"$out" 2>&1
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

  if ! printf '%s\n' "$staged" "cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56" "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf" | cmp -s - "$evdir/provenance.txt"; then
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
      # keep original launcher rc (nonzero)
      cleanup
      return $?
    fi
  fi

  sync
  ls -la "$evdir"
  sha256sum "$evdir"/provenance.txt "$evdir"/preflight.log "$evdir"/preflight.exit "$evdir"/validate.log "$evdir"/validate.exit

  cleanup
  return $?
}

if [ "${BASH_SOURCE[0]}" = "$0" ] || [ -n "${DORY_C34_FORCE_MAIN:-}" ]; then
  run_guest_r2_validate
  exit $?
fi
