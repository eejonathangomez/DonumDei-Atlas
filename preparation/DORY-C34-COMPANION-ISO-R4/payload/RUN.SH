#!/usr/bin/env bash
# Gate C.3.4 R2 COMPANION C4 optical delivery wrapper (fail-closed).
# Label: DORYC34C4. Distinct from R2/C1/C2/C3. Never overwrite prior companions.
#
# Mount contract (ONE owner):
#   Founder one-liner performs the SINGLE optical mount to /mnt/c34c4, then execs this script.
#   This script NEVER mounts /dev/sr0. It verifies device/fs/label/ro options, then owns umount.
#
# Launcher contract:
#   Approved stage.py requires exactly {stage.py, payload.zip} in its parent directory.
#   This wrapper securely copies those two files into a dedicated root-owned launch dir.
#
# Off-optical contract (C4 — fixes live C3 umount busy):
#   Bash keeps the script file open when invoked as bash /mnt/.../RUN.SH, which holds
#   the ISO9660 mount busy. This wrapper hash-verifies then re-execs from a root-owned
#   copy OFF the optical FS before any umount. No lazy/force umount; no arbitrary kill.
#
# Explicit RCs — never depend exclusively on errexit.

EXPECTED_MAC="00:15:5d:01:34:02"
STAGE_PIN="809c9098afcaf6a29a0a3f9b725d507f3444a4e251c95155da5833fa5ee4eac7"
ARCHIVE_PIN="cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56"
MANIFEST_PIN="5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"
# Full ISO fingerprint is verified on the HOST before deploy (see SHA256SUMS.txt / runbook).
# Optional guest cross-check: export DORY_C34_ISO_PIN=<iso-sha256> in the Founder one-liner env.
OPTICAL_MNT="/mnt/c34c4"
OPTICAL_DEV="/dev/sr0"
OPTICAL_LABEL="DORYC34C4"
DUP_MARKER="/root/.dory-c34-c4-validation-complete"
DUP_LOCK="/root/.dory-c34-c4-validation.lock"

assert_isolated() {
  local lines phys addr nft_out nft_rc ip_rc count mac routes4 routes6 flags_hex flags_dec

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

  # Administrative DOWN via IFF_UP bit — independent of carrier/operstate/link.
  flags_hex="$(tr -d '[:space:]' </sys/class/net/eth0/flags 2>/dev/null)"
  if [ -z "$flags_hex" ]; then
    echo "assert_isolated: cannot read eth0 flags" >&2
    return 1
  fi
  flags_dec=$((flags_hex))
  if [ $((flags_dec & 1)) -ne 0 ]; then
    echo "assert_isolated: eth0 administratively UP (flags=$flags_hex); require IFF_UP clear" >&2
    return 1
  fi

  mac="$(tr -d '[:space:]' </sys/class/net/eth0/address 2>/dev/null | tr 'A-F' 'a-f')"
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

optical_file() {
  # Case-insensitive single match under optical root (Linux ISO9660 casing).
  local name="$1"
  local matches
  matches="$(find "$OPTICAL_MNT" -maxdepth 1 -iname "$name" -type f -print)"
  if [ -z "$matches" ]; then
    return 1
  fi
  if [ "$(printf '%s\n' "$matches" | sed '/^$/d' | wc -l | tr -d '[:space:]')" != "1" ]; then
    echo "optical_file: ambiguous matches for $name: [$matches]" >&2
    return 1
  fi
  printf '%s\n' "$matches"
  return 0
}

assert_mount_contract() {
  local src fstype label opts
  if ! mountpoint -q "$OPTICAL_MNT"; then
    echo "optical mount missing at $OPTICAL_MNT (Founder one-liner must mount once; RUN.SH never mounts)" >&2
    return 1
  fi
  src="$(findmnt -n -o SOURCE --target "$OPTICAL_MNT" 2>/dev/null)"
  fstype="$(findmnt -n -o FSTYPE --target "$OPTICAL_MNT" 2>/dev/null)"
  label="$(findmnt -n -o LABEL --target "$OPTICAL_MNT" 2>/dev/null)"
  opts="$(findmnt -n -o OPTIONS --target "$OPTICAL_MNT" 2>/dev/null)"
  if [ "$src" != "$OPTICAL_DEV" ]; then
    echo "optical SOURCE mismatch got=[$src] expected=[$OPTICAL_DEV]" >&2
    return 1
  fi
  if [ "$fstype" != "iso9660" ]; then
    echo "optical FSTYPE mismatch got=[$fstype] expected=[iso9660]" >&2
    return 1
  fi
  if [ "$label" != "$OPTICAL_LABEL" ]; then
    echo "optical LABEL mismatch got=[$label] expected=[$OPTICAL_LABEL]" >&2
    return 1
  fi
  for req in ro nosuid nodev noexec; do
    if ! printf '%s' "$opts" | grep -Eq "(^|,)${req}(,|$)"; then
      echo "optical OPTIONS missing $req (opts=[$opts])" >&2
      return 1
    fi
  done
  if [ "$(blkid -s LABEL -o value "$OPTICAL_DEV")" != "$OPTICAL_LABEL" ]; then
    echo "blkid LABEL mismatch on $OPTICAL_DEV" >&2
    return 1
  fi
  return 0
}


resolve_self() {
  local p="${BASH_SOURCE[0]}"
  if command -v readlink >/dev/null 2>&1; then
    readlink -f "$p" 2>/dev/null && return 0
  fi
  if command -v realpath >/dev/null 2>&1; then
    realpath "$p" 2>/dev/null && return 0
  fi
  # Fallback: absolute-ish path
  case "$p" in
    /*) printf '%s\n' "$p" ;;
    *) printf '%s\n' "$(pwd)/$p" ;;
  esac
}

stage_off_optical_if_needed() {
  local self_abs pin_file expected actual staged staged_hash

  if [ -n "${DORY_C34_OFF_OPTICAL:-}" ]; then
    return 0
  fi

  self_abs="$(resolve_self)"
  case "$self_abs" in
    "$OPTICAL_MNT"/*) ;;
    *)
      # Already not executing from the optical mount path.
      export DORY_C34_OFF_OPTICAL=1
      return 0
      ;;
  esac

  if ! mountpoint -q "$OPTICAL_MNT"; then
    echo "off-optical: mount missing at $OPTICAL_MNT (Founder must mount once before RUN.SH)" >&2
    exit 1
  fi

  pin_file="$(find "$OPTICAL_MNT" -maxdepth 1 -iname wrapper.sha256 -type f -print)"
  if [ -z "$pin_file" ] || [ "$(printf '%s\n' "$pin_file" | sed '/^$/d' | wc -l | tr -d '[:space:]')" != "1" ]; then
    echo "off-optical: WRAPPER.SHA256 missing/ambiguous before staging" >&2
    exit 1
  fi
  expected="$(tr -d '[:space:]' <"$pin_file" | tr 'A-F' 'a-f')"
  actual="$(sha256sum "$self_abs" | awk '{print $1}')"
  if [ -z "$expected" ] || [ "$actual" != "$expected" ]; then
    echo "off-optical: optical wrapper fingerprint mismatch expected=[$expected] actual=[$actual]" >&2
    exit 1
  fi

  staged="$(mktemp /root/dory-c34-c4-run.XXXXXX)" || exit 1
  if ! cp -f -- "$self_abs" "$staged"; then
    echo "off-optical: failed to copy wrapper off optical FS" >&2
    rm -f -- "$staged" 2>/dev/null || true
    exit 1
  fi
  chmod 700 "$staged" || { rm -f -- "$staged"; exit 1; }
  staged_hash="$(sha256sum "$staged" | awk '{print $1}')"
  if [ "$staged_hash" != "$expected" ]; then
    echo "off-optical: staged wrapper hash mismatch expected=[$expected] actual=[$staged_hash]" >&2
    rm -f -- "$staged"
    exit 1
  fi
  echo "off-optical: verified and staged wrapper at $staged" >&2
  export DORY_C34_OFF_OPTICAL=1
  export DORY_C34_STAGED_WRAPPER="$staged"
  # Re-exec OFF optical so Bash releases the ISO9660 script FD before later umount.
  exec env DORY_C34_OFF_OPTICAL=1 DORY_C34_STAGED_WRAPPER="$staged" DORY_C34_FORCE_MAIN="${DORY_C34_FORCE_MAIN:-1}" bash "$staged"
}

run_companion_c4() {
  local optical=""
  local inventory=""
  local pin_file=""
  local expected_wrap=""
  local actual_wrap=""
  local launch_dir=""
  local out=""
  local rc=1
  local stage_path=""
  local payload_path=""
  local wrap_path=""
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
  local cleaning=0
  local iso_actual=""

  cleanup() {
    local trap_rc="${1:-}"
    if [ "$cleaning" -eq 1 ]; then
      return 0
    fi
    cleaning=1

    assert_isolated
    cleanup_iso_rc=$?

    if [ -n "$launch_dir" ] && [ -d "$launch_dir" ]; then
      rm -rf -- "$launch_dir" || cleanup_launch_rc=4
    fi

    # Never umount while this Bash still executes a script file on the optical FS.
    cd / 2>/dev/null || true
    self_now="$(resolve_self 2>/dev/null || echo "${BASH_SOURCE[0]}")"
    case "$self_now" in
      "$OPTICAL_MNT"/*)
        echo "cleanup: refusing umount while wrapper still executes from optical [$self_now]" >&2
        cleanup_umount_rc=2
        ;;
    esac

    if [ -n "${DORY_C34_STAGED_WRAPPER:-}" ] && [ -f "${DORY_C34_STAGED_WRAPPER}" ]; then
      rm -f -- "${DORY_C34_STAGED_WRAPPER}" 2>/dev/null || true
    fi

    if [ "$own_umount" -eq 1 ] && [ "$cleanup_umount_rc" -eq 0 ]; then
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
    elif [ "$own_umount" -ne 1 ]; then
      cleanup_umount_rc=0
    fi
    # If own_umount=1 but cleanup_umount_rc already nonzero (still-on-optical), preserve it.

    # Release exclusive lock if held.
    if [ -e "$DUP_LOCK" ]; then
      rm -f -- "$DUP_LOCK" 2>/dev/null || true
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

  finish() {
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    exit "$_cr"
  }

  on_signal() {
    echo "interrupted: running fail-closed cleanup" >&2
    rc=130
    finish
  }

  trap 'on_signal' INT TERM
  trap 'finish' EXIT

  if [ -e "$DUP_MARKER" ]; then
    echo "duplicate validation refused: marker $DUP_MARKER exists" >&2
    rc=1
    trap - EXIT INT TERM
    return 1
  fi

  # Exclusive lock prevents concurrent/duplicate invoke while a run is in progress.
  if ! ( set -o noclobber; echo "$$" >"$DUP_LOCK" ) 2>/dev/null; then
    echo "duplicate validation refused: lock $DUP_LOCK held" >&2
    rc=1
    trap - EXIT INT TERM
    return 1
  fi

  if ! assert_isolated; then
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  if ! assert_mount_contract; then
    rc=1
    # own_umount only after mount verified as ours to clean; if mount exists but wrong opts, still attempt umount if mountpoint.
    if mountpoint -q "$OPTICAL_MNT"; then
      own_umount=1
    fi
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  own_umount=1
  optical="$OPTICAL_MNT"

  # Optional guest cross-check of independent host ISO fingerprint (env from Founder/host).
  if [ -n "${DORY_C34_ISO_PIN:-}" ]; then
    # HOST_ISO_FINGERPRINT_CHECK
    iso_actual="$(sha256sum "$OPTICAL_DEV" 2>/dev/null | awk '{print $1}' | tr 'A-F' 'a-f')"
    expected_iso="$(printf '%s' "$DORY_C34_ISO_PIN" | tr 'A-F' 'a-f' | tr -d '[:space:]')"
    if [ -z "$iso_actual" ] || [ "$iso_actual" != "$expected_iso" ]; then
      echo "full ISO fingerprint mismatch expected=[$expected_iso] actual=[$iso_actual]" >&2
      rc=1
      cleanup
      _cr=$?
      trap - EXIT INT TERM
      return "$_cr"
    fi
  fi

  # Sorted inventory (LC_ALL=C, lowercased for ISO9660 casing).
  inventory="$(ls -1A "$optical" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')"
  if [ "$inventory" != "payload.zip run.sh stage.py wrapper.sha256 " ]; then
    echo "unexpected optical inventory: [$inventory]" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  # Verify wrapper fingerprint before any launcher execution (case-insensitive path).
  pin_file="$(optical_file WRAPPER.SHA256)" || {
    echo "wrapper.sha256 missing" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  wrap_path="$(optical_file RUN.SH)" || {
    echo "run.sh missing" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  expected_wrap="$(tr -d '[:space:]' <"$pin_file" | tr 'A-F' 'a-f')"
  actual_wrap="$(sha256sum "$wrap_path" | awk '{print $1}')"
  if [ -z "$expected_wrap" ] || [ "$actual_wrap" != "$expected_wrap" ]; then
    echo "wrapper fingerprint mismatch expected=[$expected_wrap] actual=[$actual_wrap]" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  stage_path="$(optical_file STAGE.PY)" || {
    echo "stage.py missing on optical media" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  payload_path="$(optical_file PAYLOAD.ZIP)" || {
    echo "payload.zip missing on optical media" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  if ! echo "$STAGE_PIN  $stage_path" | sha256sum -c -; then
    echo "STAGE.PY SHA-256 mismatch" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  if ! echo "$ARCHIVE_PIN  $payload_path" | sha256sum -c -; then
    echo "PAYLOAD.ZIP SHA-256 mismatch" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  launch_dir="$(mktemp -d /root/dory-c34-c4-launch.XXXXXX)" || {
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  chmod 700 "$launch_dir" || {
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  if ! cp -f -- "$stage_path" "$launch_dir/stage.py"; then
    echo "failed to stage stage.py" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  if ! cp -f -- "$payload_path" "$launch_dir/payload.zip"; then
    echo "failed to stage payload.zip" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  chmod 600 "$launch_dir/stage.py" "$launch_dir/payload.zip" || {
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  chown root:root "$launch_dir" "$launch_dir/stage.py" "$launch_dir/payload.zip" || {
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }

  if [ "$(ls -1A "$launch_dir" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')" != "payload.zip stage.py " ]; then
    echo "launch dir inventory must be exactly payload.zip stage.py" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  if ! echo "$STAGE_PIN  $launch_dir/stage.py" | sha256sum -c -; then
    echo "staged stage.py hash mismatch" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  if ! echo "$ARCHIVE_PIN  $launch_dir/payload.zip" | sha256sum -c -; then
    echo "staged payload.zip hash mismatch" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  if ! cmp -s -- "$stage_path" "$launch_dir/stage.py"; then
    echo "staged stage.py is not byte-identical to optical copy" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi
  if ! cmp -s -- "$payload_path" "$launch_dir/payload.zip"; then
    echo "staged payload.zip is not byte-identical to optical copy" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  out="$(mktemp)"
  ( cd "$launch_dir" && python3 -IB ./stage.py ) >"$out" 2>&1
  rc=$?
  cat "$out"

  stage_line="$(grep -E '^Staged at .*evidence at ' "$out" | tail -n 1 || true)"
  if [ -z "$stage_line" ]; then
    echo "missing launcher staged/evidence line" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  evdir="${stage_line##*evidence at }"
  staged="${stage_line#Staged at }"
  staged="${staged%%; evidence at *}"
  if [ ! -d "$evdir" ] || [ ! -d "$staged" ]; then
    echo "staged/evidence directories missing" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  if ! printf '%s\n' "$staged" "$ARCHIVE_PIN" "$MANIFEST_PIN" | cmp -s - "$evdir/provenance.txt"; then
    echo "provenance.txt does not match this invocation" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  for f in provenance.txt preflight.log preflight.exit validate.log validate.exit; do
    if [ ! -f "$evdir/$f" ] || [ ! -s "$evdir/$f" ]; then
      echo "missing or empty evidence file: $f" >&2
      rc=1
      cleanup
      _cr=$?
      trap - EXIT INT TERM
      return "$_cr"
    fi
  done

  if [ "$(tr -d '[:space:]' <"$evdir/preflight.exit")" != "0" ]; then
    echo "preflight.exit is not 0" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  if [ "$rc" -eq 0 ]; then
    if [ "$(tr -d '[:space:]' <"$evdir/validate.exit")" != "0" ]; then
      echo "validate.exit must be 0 when launcher rc=0" >&2
      rc=1
      cleanup
      _cr=$?
      trap - EXIT INT TERM
      return "$_cr"
    fi
  else
    if [ "$(tr -d '[:space:]' <"$evdir/validate.exit")" = "0" ]; then
      echo "validate.exit must be nonzero when launcher rc!=0" >&2
      cleanup
      _cr=$?
      trap - EXIT INT TERM
      return "$_cr"
    fi
  fi

  sync
  sync_rc=$?
  if [ "$sync_rc" -ne 0 ]; then
    echo "sync failed (rc=$sync_rc)" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  ls -la "$evdir" || {
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  }
  sha256sum "$evdir"/provenance.txt "$evdir"/preflight.log "$evdir"/preflight.exit "$evdir"/validate.log "$evdir"/validate.exit
  hash_rc=$?
  if [ "$hash_rc" -ne 0 ]; then
    echo "evidence sha256sum failed (rc=$hash_rc)" >&2
    rc=1
    cleanup
    _cr=$?
    trap - EXIT INT TERM
    return "$_cr"
  fi

  cleanup
  _cr=$?
  trap - EXIT INT TERM
  # Marker only after cleanup PASS with validation_rc=0 (never stick after umount FAIL).
  if [ "$_cr" -eq 0 ] && [ "$rc" -eq 0 ]; then
    if ! printf 'ok\n' >"$DUP_MARKER"; then
      echo "failed to write duplicate-prevention marker" >&2
      return 1
    fi
  fi
  return "$_cr"
}

if [ "${BASH_SOURCE[0]}" = "$0" ] || [ -n "${DORY_C34_FORCE_MAIN:-}" ]; then
  stage_off_optical_if_needed
  run_companion_c4
  exit $?
fi
