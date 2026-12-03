#!/usr/bin/env bash
# Gate C.3.5 Containment R2 MINIMUM DELIVERY CANDIDATE wrapper (fail-closed).
# Label: DORYC35R1. Does NOT auto-apply containment. Stages off-optical + prints phase cmds.
#
# STATUS: PREPARED FOR ATLAS REVIEW — not independently live-qualified.
# Never mutates approved R2 ISO bytes. Off-optical re-exec (C4 lesson).

OPTICAL_MNT="/mnt/c35r1"
OPTICAL_DEV="/dev/sr0"
OPTICAL_LABEL="DORYC35R1"
MANIFEST_PIN="5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"
EXPECTED_FILES="90-dory-c3.yaml c3.py c3_accept.py containment_r2.py dory-pilot-gateway.nft dory-pilot-gateway.squid.conf guest_r2_cli.py run.sh sha256sums wrapper.sha256"

resolve_self() {
  local p="${BASH_SOURCE[0]}"
  if command -v readlink >/dev/null 2>&1; then
    readlink -f "$p" 2>/dev/null && return 0
  fi
  case "$p" in
    /*) printf '%s\n' "$p" ;;
    *) printf '%s\n' "$(pwd)/$p" ;;
  esac
}

stage_off_optical_if_needed() {
  local self_abs pin_file expected actual staged staged_hash
  if [ -n "${DORY_C35_OFF_OPTICAL:-}" ]; then
    return 0
  fi
  self_abs="$(resolve_self)"
  case "$self_abs" in
    "$OPTICAL_MNT"/*) ;;
    *)
      export DORY_C35_OFF_OPTICAL=1
      return 0
      ;;
  esac
  if ! mountpoint -q "$OPTICAL_MNT"; then
    echo "off-optical: mount missing at $OPTICAL_MNT" >&2
    exit 1
  fi
  pin_file="$(find "$OPTICAL_MNT" -maxdepth 1 -iname wrapper.sha256 -type f -print)"
  if [ -z "$pin_file" ] || [ "$(printf '%s\n' "$pin_file" | sed '/^$/d' | wc -l | tr -d '[:space:]')" != "1" ]; then
    echo "off-optical: WRAPPER.SHA256 missing/ambiguous" >&2
    exit 1
  fi
  expected="$(tr -d '[:space:]' <"$pin_file" | tr 'A-F' 'a-f')"
  actual="$(sha256sum "$self_abs" | awk '{print $1}')"
  if [ -z "$expected" ] || [ "$actual" != "$expected" ]; then
    echo "off-optical: wrapper fingerprint mismatch expected=[$expected] actual=[$actual]" >&2
    exit 1
  fi
  staged="$(mktemp /root/dory-c35-r1-run.XXXXXX)" || exit 1
  cp -f -- "$self_abs" "$staged" || { rm -f -- "$staged"; exit 1; }
  chmod 700 "$staged" || { rm -f -- "$staged"; exit 1; }
  staged_hash="$(sha256sum "$staged" | awk '{print $1}')"
  if [ "$staged_hash" != "$expected" ]; then
    echo "off-optical: staged wrapper hash mismatch" >&2
    rm -f -- "$staged"
    exit 1
  fi
  echo "off-optical: verified and staged wrapper at $staged" >&2
  export DORY_C35_OFF_OPTICAL=1
  export DORY_C35_STAGED_WRAPPER="$staged"
  exec env DORY_C35_OFF_OPTICAL=1 DORY_C35_STAGED_WRAPPER="$staged" DORY_C35_FORCE_MAIN=1 bash "$staged"
}

assert_mount_contract() {
  local src fstype label opts
  if ! mountpoint -q "$OPTICAL_MNT"; then
    echo "optical mount missing at $OPTICAL_MNT" >&2
    return 1
  fi
  src="$(findmnt -n -o SOURCE --target "$OPTICAL_MNT" 2>/dev/null)"
  fstype="$(findmnt -n -o FSTYPE --target "$OPTICAL_MNT" 2>/dev/null)"
  label="$(findmnt -n -o LABEL --target "$OPTICAL_MNT" 2>/dev/null)"
  opts="$(findmnt -n -o OPTIONS --target "$OPTICAL_MNT" 2>/dev/null)"
  [ "$src" = "$OPTICAL_DEV" ] || { echo "SOURCE mismatch [$src]" >&2; return 1; }
  [ "$fstype" = "iso9660" ] || { echo "FSTYPE mismatch [$fstype]" >&2; return 1; }
  [ "$label" = "$OPTICAL_LABEL" ] || { echo "LABEL mismatch [$label]" >&2; return 1; }
  for req in ro nosuid nodev noexec; do
    printf '%s' "$opts" | grep -Eq "(^|,)${req}(,|$)" || { echo "missing $req" >&2; return 1; }
  done
  return 0
}

stage_launch_dir() {
  local launch optical inventory f
  assert_mount_contract || return 1
  optical="$OPTICAL_MNT"
  inventory="$(ls -1A "$optical" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')"
  if [ "$inventory" != "90-dory-c3.yaml c3.py c3_accept.py containment_r2.py dory-pilot-gateway.nft dory-pilot-gateway.squid.conf guest_r2_cli.py run.sh sha256sums wrapper.sha256 " ]; then
    echo "unexpected optical inventory: [$inventory]" >&2
    return 1
  fi
  # Wrapper pin already verified at off-optical stage; re-check content pin file.
  if [ "$(tr -d '[:space:]' <"$optical/WRAPPER.SHA256" | tr 'A-F' 'a-f')" != "$(sha256sum "$optical/RUN.SH" | awk '{print $1}')" ]; then
    echo "wrapper pin mismatch after inventory check" >&2
    return 1
  fi
  if ! echo "$MANIFEST_PIN  $optical/SHA256SUMS" | sha256sum -c -; then
    echo "SHA256SUMS pin mismatch" >&2
    return 1
  fi
  launch="$(mktemp -d /root/dory-c35-r1-launch.XXXXXX)" || return 1
  chmod 700 "$launch" || return 1
  for f in 90-dory-c3.yaml c3.py c3_accept.py containment_r2.py DORY-Pilot-Gateway.nft DORY-Pilot-Gateway.squid.conf guest_r2_cli.py SHA256SUMS; do
    # Case-insensitive copy from optical
    src="$(find "$optical" -maxdepth 1 -iname "$f" -type f -print)"
    if [ -z "$src" ] || [ "$(printf '%s\n' "$src" | sed '/^$/d' | wc -l | tr -d '[:space:]')" != "1" ]; then
      echo "missing/ambiguous $f" >&2
      return 1
    fi
    cp -f -- "$src" "$launch/$f" || return 1
  done
  chmod 600 "$launch"/* || return 1
  chown root:root "$launch" "$launch"/* || return 1
  printf '%s\n' "$launch"
  return 0
}

print_founder_phases() {
  local launch="$1"
  cat <<EOF
C35-R1 STAGE COMPLETE (no containment applied).
Launch dir: $launch
Manifest pin: $MANIFEST_PIN

Founder short guest commands (one at a time, after Atlas review authorization):
  python3 -IB $launch/guest_r2_cli.py preflight $MANIFEST_PIN
  python3 -IB $launch/guest_r2_cli.py validate $MANIFEST_PIN
  python3 -IB $launch/guest_r2_cli.py apply $MANIFEST_PIN
  # Independent live acceptance (separate console inspection), then:
  python3 -IB $launch/guest_r2_cli.py accept $MANIFEST_PIN
  python3 -IB $launch/guest_r2_cli.py export
  # Approved rollback before shutdown:
  python3 -IB $launch/guest_r2_cli.py rollback $MANIFEST_PIN
  python3 -IB $launch/guest_r2_cli.py export
  sync; poweroff

Umount (after cd / and off-optical already):
  umount $OPTICAL_MNT
EOF
}

run_stage_only() {
  local launch=""
  local own_umount=0
  local cleanup_umount_rc=0
  cleanup() {
    cd / 2>/dev/null || true
    self_now="$(resolve_self 2>/dev/null || echo "${BASH_SOURCE[0]}")"
    case "$self_now" in
      "$OPTICAL_MNT"/*)
        echo "cleanup: refusing umount while still on optical [$self_now]" >&2
        cleanup_umount_rc=2
        ;;
    esac
    if [ -n "${DORY_C35_STAGED_WRAPPER:-}" ] && [ -f "${DORY_C35_STAGED_WRAPPER}" ]; then
      rm -f -- "${DORY_C35_STAGED_WRAPPER}" 2>/dev/null || true
    fi
    if [ "$own_umount" -eq 1 ] && [ "$cleanup_umount_rc" -eq 0 ]; then
      if umount "$OPTICAL_MNT"; then
        mountpoint -q "$OPTICAL_MNT" && cleanup_umount_rc=2 || cleanup_umount_rc=0
      else
        cleanup_umount_rc=2
      fi
    fi
    return "$cleanup_umount_rc"
  }

  if ! assert_mount_contract; then
    return 1
  fi
  own_umount=1
  launch="$(stage_launch_dir)" || return 1
  print_founder_phases "$launch"
  # Leave optical mounted until Founder finishes phases? Prefer umount after stage
  # so media is free; launch dir holds all bytes. Proceed to umount.
  cleanup
  return $?
}

if [ "${BASH_SOURCE[0]}" = "$0" ] || [ -n "${DORY_C35_FORCE_MAIN:-}" ]; then
  stage_off_optical_if_needed
  run_stage_only
  exit $?
fi
