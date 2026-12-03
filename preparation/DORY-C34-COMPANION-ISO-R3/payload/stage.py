"""Stage the pinned candidate ZIP on an authenticated Ubuntu console."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import zipfile

PAYLOAD = ("90-dory-c3.yaml", "DORY-Pilot-Gateway.nft", "DORY-Pilot-Gateway.squid.conf",
           "c3.py", "c3_accept.py")
MANIFEST = "SHA256SUMS"
LIMIT = 128 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect(archive, archive_pin, manifest_pin):
    if len(archive) > LIMIT or digest(archive) != archive_pin.lower():
        raise ValueError("Archive size or SHA-256 mismatch")
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        members = bundle.infolist()
        if len(members) != len(PAYLOAD) + 1 or {m.filename for m in members} != {
            *PAYLOAD, MANIFEST
        }:
            raise ValueError("Expected exact, unique flat inventory")
        for member in members:
            mode = member.external_attr >> 16
            if (member.create_system != 3 or not stat.S_ISREG(mode)
                    or member.flag_bits != 0 or member.compress_type != zipfile.ZIP_STORED
                    or member.file_size != member.compress_size or member.file_size > LIMIT):
                raise ValueError(f"Unsafe ZIP entry: {member.filename}")
        if sum(m.file_size for m in members) > LIMIT:
            raise ValueError("Unpacked size exceeds the approved bound")
        files = {member.filename: bundle.read(member) for member in members}
    if digest(files[MANIFEST]) != manifest_pin.lower():
        raise ValueError("Manifest SHA-256 mismatch")
    expected = "".join(f"{digest(files[name])}  {name}\n" for name in PAYLOAD).encode("ascii")
    if files[MANIFEST] != expected:
        raise ValueError("Manifest does not describe the exact payload bytes")
    return files


def stage(files, parent):
    target = Path(tempfile.mkdtemp(prefix="dory-c34-", dir=parent))
    try:
        for name in (*PAYLOAD, MANIFEST):
            with (target / name).open("xb") as output:
                output.write(files[name])
                output.flush()
                os.fsync(output.fileno())
    except BaseException:
        shutil.rmtree(target)
        raise
    return target



"""Validation-only entry point appended to the existing reviewed stager."""
import subprocess
import sys


def validate_text(name, data):
    if (not data or not data.endswith(b"\n")
            or any(byte != 9 and byte != 10 and not 32 <= byte <= 126 for byte in data)):
        raise ValueError(f"{name}: expected printable ASCII, LF, and a terminal newline")


def preserve_prior(path):
    for name, status in (("preflight", "0"), ("validate", "1")):
        log = path / f"{name}.log"
        code = path / f"{name}.exit"
        if (log.is_symlink() or code.is_symlink() or not log.is_file()
                or not log.stat().st_size or code.read_text().strip() != status):
            raise ValueError(f"Prior evidence missing or inconsistent: {name}")
        print(f"Prior {name}: {digest(log.read_bytes())}  {log}")


def save(path, data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def sync_directory(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def run_phases(staged, evidence, manifest_pin):
    for phase in ("preflight", "validate"):
        output = evidence / f"{phase}.log"
        result = None
        with output.open("xb") as stream:
            try:
                result = subprocess.run(
                    ["/usr/bin/python3", "-IB", str(staged / "c3.py"), phase, manifest_pin],
                    stdout=stream, stderr=subprocess.STDOUT,
                    env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C", "HOME": "/root"},
                    check=False,
                )
            finally:
                stream.flush()
                os.fsync(stream.fileno())
                status = str(result.returncode) if result is not None else "interrupted"
                save(evidence / f"{phase}.exit", (status + "\n").encode("ascii"))
                sync_directory(evidence)
        print(f"{phase}: exit {status}; evidence {output}", flush=True)
        if result.returncode:
            return 1
    return 0


def validate_only():
    if os.geteuid() != 0 or len(sys.argv) != 1:
        raise SystemExit("Use the reviewed validation launcher with sudo and no arguments")
    os.umask(0o077)
    media = Path(__file__).resolve().parent
    names = {entry.name.lower(): entry for entry in media.iterdir()}
    if len(list(media.iterdir())) != 2 or set(names) != {"stage.py", "payload.zip"}:
        raise ValueError("Unexpected optical inventory")
    archive = names["payload.zip"]
    if archive.is_symlink() or not archive.is_file():
        raise ValueError("Expected a regular optical archive")
    preserve_prior(Path("/root/dory-c34-evidence.xgET7gRq"))
    with archive.open("rb") as stream:
        files = inspect(stream.read(LIMIT + 1), ARCHIVE_PIN, MANIFEST_PIN)
    for name, data in files.items():
        validate_text(name, data)
    staged = stage(files, "/root")
    evidence = Path(tempfile.mkdtemp(prefix="dory-c34-r2-evidence-", dir="/root"))
    save(evidence / "provenance.txt",
         f"{staged}\n{ARCHIVE_PIN}\n{MANIFEST_PIN}\n".encode("ascii"))
    sync_directory(evidence)
    sync_directory(Path("/root"))
    print(f"Staged at {staged}; evidence at {evidence}", flush=True)
    return run_phases(staged, evidence, MANIFEST_PIN)

ARCHIVE_PIN = 'cc50d3991fc106e7ac7c65fa330fa8b40fab954ab1cc832f9da2046e7d735c56'
MANIFEST_PIN = '5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf'

raise SystemExit(validate_only())
