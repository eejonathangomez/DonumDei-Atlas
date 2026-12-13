"""Read-only manifest integrity checker for the institutional milestone archive."""
import argparse, hashlib, pathlib, re, sys

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',type=pathlib.Path,default=pathlib.Path('.'));args=parser.parse_args()
    root=(args.repo/'docs/institutional-milestones').resolve(); manifest=root/'FINGERPRINTS.sha256'; failures=[]; count=0; seen=set()
    for n,line in enumerate(manifest.read_text(encoding='utf-8').splitlines(),1):
        if not line.strip():continue
        match=re.fullmatch(r'([a-fA-F0-9]{64})  (.+)',line)
        if not match:failures.append(f'line {n}: malformed');continue
        digest,rel=match.groups(); path=(root/rel).resolve()
        if not path.is_relative_to(root) or rel in seen:failures.append(f'line {n}: escaped/duplicate path {rel}');continue
        seen.add(rel);count+=1
        if not path.is_file():failures.append(f'missing: {rel}');continue
        actual=hashlib.sha256(path.read_bytes()).hexdigest()
        if actual!=digest.lower():failures.append(f'mismatch: {rel}')
    for failure in failures:print(failure,file=sys.stderr)
    print(f'{count}/{count} fingerprint entries verified' if not failures else f'FAIL: {len(failures)} issues in {count} entries')
    return int(bool(failures))
if __name__=='__main__':raise SystemExit(main())
