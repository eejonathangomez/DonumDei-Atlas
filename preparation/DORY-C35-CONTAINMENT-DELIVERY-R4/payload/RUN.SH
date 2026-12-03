#!/usr/bin/env bash
# Gate C.3.5 Containment Delivery R4 wrapper (fail-closed).
# Label: DORYC35R4. Separately versioned from C35-R1 / R2 / R3 / C34-C4 / approved R2.
#
# Stages hash-verified payload OFF optical, umounts owned optical only, then runs
# one Founder-authorized guest coordinator lifecycle when DORY_C35_LIVE_APPLY=1.
# No remote connectivity / credential changes. No unrelated umount/delete.

OPTICAL_MNT="/mnt/c35r4"
OPTICAL_DEV="/dev/sr0"
OPTICAL_LABEL="DORYC35R4"
MANIFEST_PIN="5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"
# Filled by finalize_pins.py — independent fingerprints (not derived at runtime from untrusted media alone).
REVIEWED_DELIVERY_PIN="580cbc4555d8df1e2829bea7ae6c3d98ca884c544ffd2dbfcd0d123e9b19113b"
# Body pin: sha256 of this script with REVIEWED_WRAPPER_BODY_PIN value blanked (self-stable).
REVIEWED_WRAPPER_BODY_PIN="8844da1b0dd8c6773f732282c7ad412add0a20be23b0f265009e8ddf6e54a542"
# Canonical lowercase inventory (ISO9660 casing folded for compare).
EXPECTED_INVENTORY="90-dory-c3.yaml c3.py c3_accept.py containment_r2.py delivery.sha256sums dory-pilot-gateway.nft dory-pilot-gateway.squid.conf guest_coordinator.py run.sh sha256sums wrapper.sha256 "

resolve_self() {
  local p="${BASH_SOURCE[0]}"
  if command -v readlink >/dev/null 2>&1; then
    readlink -f "$p" 2>/dev/null && return 0
  fi
  if command -v realpath >/dev/null 2>&1; then
    realpath "$p" 2>/dev/null && return 0
  fi
  case "$p" in
    /*) printf '%s\n' "$p" ;;
    *) printf '%s\n' "$(pwd)/$p" ;;
  esac
}

wrapper_body_hash() {
  # Stable reviewed fingerprint of wrapper body (pin value blanked).
  sed -E 's/^(REVIEWED_WRAPPER_BODY_PIN=")[^"]*(")$/\1\2/' "$1" | sha256sum | awk '{print $1}'
}

optical_file() {
  local name="$1"
  local matches
  matches="$(find "$OPTICAL_MNT" -maxdepth 1 -iname "$name" -type f -print)"
  if [ -z "$matches" ]; then
    return 1
  fi
  if [ "$(printf '%s\n' "$matches" | sed '/^$/d' | wc -l | tr -d '[:space:]')" != "1" ]; then
    echo "optical_file: ambiguous $name: [$matches]" >&2
    return 1
  fi
  printf '%s\n' "$matches"
  return 0
}

stage_off_optical_if_needed() {
  local self_abs pin_file expected actual staged staged_hash body_actual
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
  # Independent reviewed wrapper body fingerprint (Atlas Phase 0).
  body_actual="$(wrapper_body_hash "$self_abs")"
  if [ -z "$REVIEWED_WRAPPER_BODY_PIN" ] || [ "$body_actual" != "$REVIEWED_WRAPPER_BODY_PIN" ]; then
    echo "off-optical: reviewed wrapper body pin mismatch expected=[$REVIEWED_WRAPPER_BODY_PIN] actual=[$body_actual]" >&2
    exit 1
  fi
  pin_file="$(optical_file WRAPPER.SHA256)" || {
    echo "off-optical: WRAPPER.SHA256 missing" >&2
    exit 1
  }
  expected="$(tr -d '[:space:]' <"$pin_file" | tr 'A-F' 'a-f')"
  actual="$(sha256sum "$self_abs" | awk '{print $1}')"
  if [ -z "$expected" ] || [ "$actual" != "$expected" ]; then
    echo "off-optical: wrapper fingerprint mismatch expected=[$expected] actual=[$actual]" >&2
    exit 1
  fi
  staged="$(mktemp /root/dory-c35-r4-run.XXXXXX)" || exit 1
  if ! cp -f -- "$self_abs" "$staged"; then
    rm -f -- "$staged" 2>/dev/null || true
    exit 1
  fi
  chmod 700 "$staged" || { rm -f -- "$staged"; exit 1; }
  staged_hash="$(sha256sum "$staged" | awk '{print $1}')"
  if [ "$staged_hash" != "$expected" ]; then
    echo "off-optical: staged wrapper hash mismatch" >&2
    rm -f -- "$staged"
    exit 1
  fi
  body_actual="$(wrapper_body_hash "$staged")"
  if [ "$body_actual" != "$REVIEWED_WRAPPER_BODY_PIN" ]; then
    echo "off-optical: staged wrapper body pin mismatch" >&2
    rm -f -- "$staged"
    exit 1
  fi
  echo "off-optical: verified and staged wrapper at $staged" >&2
  export DORY_C35_OFF_OPTICAL=1
  export DORY_C35_STAGED_WRAPPER="$staged"
  exec env DORY_C35_OFF_OPTICAL=1 DORY_C35_STAGED_WRAPPER="$staged" \
    DORY_C35_FORCE_MAIN="${DORY_C35_FORCE_MAIN:-1}" \
    DORY_C35_LIVE_APPLY="${DORY_C35_LIVE_APPLY:-}" \
    bash "$staged"
}

assert_mount_contract() {
  local src fstype label opts
  if ! mountpoint -q "$OPTICAL_MNT"; then
    echo "optical mount missing at $OPTICAL_MNT (Founder must mount once)" >&2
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
  if [ "$(blkid -s LABEL -o value "$OPTICAL_DEV" 2>/dev/null)" != "$OPTICAL_LABEL" ]; then
    echo "blkid LABEL mismatch" >&2
    return 1
  fi
  return 0
}

verify_staged_pins() {
  local launch="$1"
  local sums line hash name path listed critical delivery_hash
  sums="$launch/DELIVERY.SHA256SUMS"
  [ -f "$sums" ] || { echo "missing staged DELIVERY.SHA256SUMS" >&2; return 1; }
  # Independent full DELIVERY.SHA256SUMS fingerprint before any staged exec use.
  delivery_hash="$(sha256sum "$sums" | awk '{print $1}')"
  if [ -z "$REVIEWED_DELIVERY_PIN" ] || [ "$delivery_hash" != "$REVIEWED_DELIVERY_PIN" ]; then
    echo "DELIVERY.SHA256SUMS reviewed fingerprint mismatch expected=[$REVIEWED_DELIVERY_PIN] actual=[$delivery_hash]" >&2
    return 1
  fi
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    case "$line" in \#*) continue ;; esac
    hash="${line%%  *}"
    name="${line#*  }"
    path="$launch/$name"
    [ -f "$path" ] || { echo "staged pin missing file $name" >&2; return 1; }
    echo "$hash  $path" | sha256sum -c - || return 1
  done <"$sums"
  listed=$(awk '!/^#/ && NF {print $2}' "$sums" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')
  critical="90-dory-c3.yaml c3.py c3_accept.py containment_r2.py dory-pilot-gateway.nft dory-pilot-gateway.squid.conf guest_coordinator.py sha256sums "
  if [ "$listed" != "$critical" ]; then
    echo "DELIVERY.SHA256SUMS membership mismatch got=[$listed] expected=[$critical]" >&2
    return 1
  fi
  echo "$MANIFEST_PIN  $launch/SHA256SUMS" | sha256sum -c - || return 1
  ( cd "$launch" && sha256sum -c SHA256SUMS ) || return 1
  return 0
}

stage_launch_dir() {
  local launch optical inventory f src
  optical="$OPTICAL_MNT"
  inventory="$(ls -1A "$optical" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')"
  if [ "$inventory" != "$EXPECTED_INVENTORY" ]; then
    echo "unexpected optical inventory: [$inventory]" >&2
    return 1
  fi
  launch="$(mktemp -d /root/dory-c35-r4-launch.XXXXXX)" || return 1
  chmod 700 "$launch" || { rm -rf -- "$launch"; return 1; }
  for f in \
    90-dory-c3.yaml c3.py c3_accept.py containment_r2.py \
    DORY-Pilot-Gateway.nft DORY-Pilot-Gateway.squid.conf \
    guest_coordinator.py SHA256SUMS DELIVERY.SHA256SUMS
  do
    src="$(optical_file "$f")" || { rm -rf -- "$launch"; return 1; }
    cp -f -- "$src" "$launch/$f" || { rm -rf -- "$launch"; return 1; }
  done
  chmod 600 "$launch"/* || { rm -rf -- "$launch"; return 1; }
  chmod 700 "$launch/guest_coordinator.py" "$launch/containment_r2.py" || { rm -rf -- "$launch"; return 1; }
  chown root:root "$launch" "$launch"/* || { rm -rf -- "$launch"; return 1; }
  if [ "$(ls -1A "$launch" | tr 'A-Z' 'a-z' | LC_ALL=C sort | tr '\n' ' ')" != \
       "90-dory-c3.yaml c3.py c3_accept.py containment_r2.py delivery.sha256sums dory-pilot-gateway.nft dory-pilot-gateway.squid.conf guest_coordinator.py sha256sums " ]; then
    echo "launch inventory mismatch" >&2
    rm -rf -- "$launch"
    return 1
  fi
  verify_staged_pins "$launch" || { rm -rf -- "$launch"; return 1; }
  printf '%s\n' "$launch"
  return 0
}

umount_owned_optical_only() {
  local src
  if ! mountpoint -q "$OPTICAL_MNT"; then
    return 0
  fi
  src="$(findmnt -n -o SOURCE --target "$OPTICAL_MNT" 2>/dev/null)"
  if [ "$src" != "$OPTICAL_DEV" ]; then
    echo "cleanup: refusing umount of unrelated mount at $OPTICAL_MNT source=[$src]" >&2
    return 2
  fi
  cd / 2>/dev/null || true
  if umount "$OPTICAL_MNT"; then
    if mountpoint -q "$OPTICAL_MNT"; then
      echo "cleanup: still mounted after umount" >&2
      return 2
    fi
    return 0
  fi
  echo "cleanup: umount $OPTICAL_MNT failed" >&2
  return 2
}

run_main() {
  local launch=""
  local own_umount=0
  local staging_rc=0
  local coord_rc=0
  local cleanup_umount_rc=0
  local cleaning=0
  local final_rc=0

  cleanup() {
    local reason="${1:-}"
    if [ "$cleaning" -eq 1 ]; then
      return 0
    fi
    cleaning=1
    cd / 2>/dev/null || true
    if [ -n "${DORY_C35_STAGED_WRAPPER:-}" ] && [ -f "${DORY_C35_STAGED_WRAPPER}" ]; then
      case "${DORY_C35_STAGED_WRAPPER}" in
        /root/dory-c35-r4-run.*) rm -f -- "${DORY_C35_STAGED_WRAPPER}" 2>/dev/null || true ;;
        *) echo "cleanup: refusing delete of unexpected wrapper path" >&2 ;;
      esac
    fi
    if [ -n "${DORY_C35_LAUNCH_DIR:-}" ] && [ -d "${DORY_C35_LAUNCH_DIR}" ] && [ "${DORY_C35_LAUNCH_KEEP:-}" != "1" ]; then
      case "${DORY_C35_LAUNCH_DIR}" in
        /root/dory-c35-r4-launch.*)
          if [ "$reason" = "staging_fail" ] || [ "$reason" = "signal" ]; then
            rm -rf -- "${DORY_C35_LAUNCH_DIR}" 2>/dev/null || true
          fi
          ;;
        *) echo "cleanup: refusing delete of unexpected launch path" >&2 ;;
      esac
    fi
    self_now="$(resolve_self 2>/dev/null || echo "${BASH_SOURCE[0]}")"
    case "$self_now" in
      "$OPTICAL_MNT"/*)
        echo "cleanup: refusing umount while wrapper still on optical [$self_now]" >&2
        cleanup_umount_rc=2
        return "$cleanup_umount_rc"
        ;;
    esac
    if [ "$own_umount" -eq 1 ]; then
      umount_owned_optical_only
      cleanup_umount_rc=$?
    fi
    return "$cleanup_umount_rc"
  }

  on_signal() {
    echo "interrupted: fail-closed cleanup" >&2
    cleanup signal
    trap - EXIT INT TERM
    exit 130
  }

  trap 'on_signal' INT TERM
  trap 'cleanup staging_fail; trap - EXIT INT TERM; exit ${staging_rc:-1}' EXIT

  if ! assert_mount_contract; then
    staging_rc=1
    cleanup staging_fail
    trap - EXIT INT TERM
    return "$staging_rc"
  fi
  own_umount=1

  launch="$(stage_launch_dir)" || {
    staging_rc=1
    cleanup staging_fail
    trap - EXIT INT TERM
    return "$staging_rc"
  }
  export DORY_C35_LAUNCH_DIR="$launch"
  export DORY_C35_LAUNCH_KEEP=1

  cleanup stage_ok
  cleanup_umount_rc=$?
  if [ "$cleanup_umount_rc" -ne 0 ]; then
    echo "optical umount failed — refusing application readiness" >&2
    trap - EXIT INT TERM
    return 2
  fi
  own_umount=0
  echo "optical umount PASS; application readiness gate open at $launch" >&2

  trap - EXIT
  trap 'on_signal' INT TERM

  if [ "${DORY_C35_LIVE_APPLY:-}" != "1" ]; then
    echo "STAGED ONLY: set DORY_C35_LIVE_APPLY=1 in Founder one-liner for authorized lifecycle" >&2
    echo "Launch dir: $launch" >&2
    trap - INT TERM
    return 10
  fi

  python3 -IB "$launch/guest_coordinator.py" lifecycle "$MANIFEST_PIN"
  coord_rc=$?
  trap - INT TERM
  final_rc="$coord_rc"
  if [ "$final_rc" -eq 0 ]; then
    echo "coordinator lifecycle PASS final_rc=0 launch=$launch" >&2
  else
    echo "coordinator lifecycle FAIL final_rc=$final_rc launch=$launch" >&2
  fi
  return "$final_rc"
}

if [ "${BASH_SOURCE[0]}" = "$0" ] || [ -n "${DORY_C35_FORCE_MAIN:-}" ]; then
  stage_off_optical_if_needed
  run_main
  exit $?
fi
