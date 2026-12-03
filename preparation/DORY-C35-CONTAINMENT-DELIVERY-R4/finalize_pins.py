"""Finalize DELIVERY.SHA256SUMS + REVIEWED_* pins + WRAPPER.SHA256 for C35-R4."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAYLOAD = ROOT / "payload"
RUN = PAYLOAD / "RUN.SH"
DELIVERY = PAYLOAD / "DELIVERY.SHA256SUMS"
WRAPPER = PAYLOAD / "WRAPPER.SHA256"

MEMBERS = [
    "90-dory-c3.yaml",
    "c3.py",
    "c3_accept.py",
    "containment_r2.py",
    "DORY-Pilot-Gateway.nft",
    "DORY-Pilot-Gateway.squid.conf",
    "guest_coordinator.py",
    "SHA256SUMS",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def body_hash(text: str) -> str:
    blanked = re.sub(
        r'^(REVIEWED_WRAPPER_BODY_PIN=")[^"]*(")$',
        r"\1\2",
        text,
        flags=re.M,
    )
    # Match bash sed | sha256sum: use LF bytes as written on disk for guest.
    return hashlib.sha256(blanked.encode("utf-8")).hexdigest()


def main() -> None:
    lines = [f"{sha256(PAYLOAD / n)}  {n}" for n in MEMBERS]
    delivery_text = "\n".join(lines) + "\n"
    DELIVERY.write_text(delivery_text, encoding="ascii", newline="\n")
    delivery_pin = hashlib.sha256(DELIVERY.read_bytes()).hexdigest()

    run_text = RUN.read_text(encoding="utf-8")
    run_text = re.sub(
        r'^REVIEWED_DELIVERY_PIN="[0-9a-fA-F]{64}"$',
        f'REVIEWED_DELIVERY_PIN="{delivery_pin}"',
        run_text,
        count=1,
        flags=re.M,
    )
    # Blank body pin then compute stable body hash, then set.
    run_text = re.sub(
        r'^REVIEWED_WRAPPER_BODY_PIN="[0-9a-fA-F]{64}"$',
        'REVIEWED_WRAPPER_BODY_PIN=""',
        run_text,
        count=1,
        flags=re.M,
    )
    bh = body_hash(run_text)
    run_text = re.sub(
        r'^REVIEWED_WRAPPER_BODY_PIN=""$',
        f'REVIEWED_WRAPPER_BODY_PIN="{bh}"',
        run_text,
        count=1,
        flags=re.M,
    )
    RUN.write_text(run_text, encoding="utf-8", newline="\n")
    # Re-validate body hash after write
    written = RUN.read_text(encoding="utf-8")
    assert body_hash(written) == bh, "body pin unstable after write"
    wrap = sha256(RUN)
    WRAPPER.write_text(wrap + "\n", encoding="ascii", newline="\n")
    print(f"DELIVERY_PIN={delivery_pin}")
    print(f"WRAPPER_BODY_PIN={bh}")
    print(f"WRAPPER_FULL={wrap}")
    print(f"guest={sha256(PAYLOAD / 'guest_coordinator.py')}")
    print(f"containment={sha256(PAYLOAD / 'containment_r2.py')}")


if __name__ == "__main__":
    main()
