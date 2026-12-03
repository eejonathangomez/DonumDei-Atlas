from pathlib import Path

p = Path(__file__).resolve().parent / "payload" / "RUN.SH"
text = p.read_text(encoding="utf-8")
text = text.replace("/mnt/c35r2", "/mnt/c35r3")
text = text.replace("DORYC35R2", "DORYC35R3")
text = text.replace("dory-c35-r2-run", "dory-c35-r3-run")
text = text.replace("dory-c35-r2-launch", "dory-c35-r3-launch")
text = text.replace(
    "C35 delivery R2 wrapper (fail-closed).",
    "C35 delivery R3 wrapper (fail-closed).",
)
text = text.replace(
    "C35 delivery R2 wrapper (fail-closed).",
    "C35 delivery R3 wrapper (fail-closed).",
)
text = text.replace(
    "# Gate C.3.5 Containment Delivery R2 wrapper (fail-closed).",
    "# Gate C.3.5 Containment Delivery R3 wrapper (fail-closed).",
)
text = text.replace(
    "Separately versioned from C35-R1 / C34-C4 / approved R2.",
    "Separately versioned from C35-R1 / C35-R2 / C34-C4 / approved R2.",
)
# If already partially patched:
text = text.replace(
    "Separately versioned from C35-R1 / C35-R2 / C34-C4 / approved R2.",
    "Separately versioned from C35-R1 / C35-R2 / C34-C4 / approved R2.",
)

new_fn = r'''verify_staged_pins() {
  local launch="$1"
  local sums line hash name path listed listed_lc critical
  sums="$launch/DELIVERY.SHA256SUMS"
  [ -f "$sums" ] || { echo "missing staged DELIVERY.SHA256SUMS" >&2; return 1; }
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

'''

start = text.index("verify_staged_pins() {")
end = text.index("\nstage_launch_dir() {")
text = text[:start] + new_fn + text[end + 1 :]
p.write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
print("patched", p)
