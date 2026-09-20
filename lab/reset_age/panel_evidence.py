"""Revalidate downloaded science in its complete frozen source, without rewriting raw paths."""
import argparse
import hashlib
import json
from pathlib import Path
from lab.analysis.frozen_python import run
from .analysis import advancement


def validate_pairs(root, source, bases, retained_from):
    from .panel_barrier import validated_history
    complete = 0
    gap = False
    for index in range(5):
        markers = [(root/'blocks'/str(index)/lane/'paired-validation.json').exists() for lane in ('a','b')]
        if gap and any(markers):
            raise ValueError('retained panel has a gap in validated pairs')
        if all(markers):
            complete += 1
        else:
            gap = True
    pairs = validated_history(root,complete,source,bases,retained_from=retained_from)
    failures = {lane:json.loads((root/'failures'/f'{lane}.json').read_text())
                for lane in ('a','b') if (root/'failures'/f'{lane}.json').exists()}
    return dict(source=source,complete_pairs=complete,pairs=pairs,failures=failures,
        confirmation_gate_passed=not failures and complete==5 and advancement([r['delta'] for r in pairs],'confirmation'),
        terminal_closure_validated=False,promotion_authorized=False)


def validate_capture(index, *, terminal=False):
    record = json.loads(index.read_text())
    if terminal and record.get('terminal') is not True:
        raise ValueError('terminal validation requires a terminal capture')
    deployment = record['deployment']
    from .panel_capture import registered
    registered(deployment)
    root, local = Path(record['capture']), Path(deployment['local_root'])
    if root.resolve().parent != local.resolve() or root.is_symlink():
        raise ValueError('retained confirmation capture lies outside its deployment')
    if any(path.is_symlink() for path in root.rglob('*')):
        raise ValueError('retained confirmation evidence must not contain symlinks')
    digest = lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    if digest(root/'hashes.json') != record['hashes_sha256']:
        raise ValueError('retained confirmation inventory hash mismatch')
    hashes = json.loads((root/'hashes.json').read_text())
    if set(hashes) != {p.relative_to(root).as_posix() for p in root.rglob('*')
                      if p.is_file() and p != root/'hashes.json'}:
        raise ValueError('retained confirmation inventory coverage mismatch')
    for name, expected in hashes.items():
        path = Path(name)
        if (path.is_absolute() or '..' in path.parts or (root/path).is_symlink()
                or not (root/path).resolve().is_relative_to(root.resolve()) or digest(root/path) != expected):
            raise ValueError('retained confirmation file hash mismatch')
    manifest = json.loads((local/'source-manifest.json').read_text())
    if json.loads((root/'source-manifest.json').read_text()) != manifest:
        raise ValueError('captured and archived confirmation source manifests differ')
    code = '''import sys,json
from pathlib import Path
from lab.public_reference.identity import require_source
from lab.reset_age.panel_seal import require_seal
from lab.reset_age.panel_evidence import validate_pairs
root=Path(sys.argv[1]);d=json.loads(sys.argv[2]);require_source(d['source'])
jobs=json.loads((root/'jobs.json').read_text())
assert jobs==dict(source=d['source'],jobs={lane:d['lanes'][lane]['science_job_id'] for lane in ('a','b')})
if json.loads(sys.argv[3]):
 from lab.reset_age.panel_terminal import validate_terminal
 result=validate_terminal(root,d,require_seal())
else:
 result=validate_pairs(root,d['source'],require_seal(),Path(d['remote_root']))
print(json.dumps(result))
'''
    output = run(local/'source.tar.gz',manifest,deployment['archive_sha256'],code,
                 [str(root),json.dumps(deployment),json.dumps(terminal)])
    return dict(json.loads(output.stdout),capture=str(index.resolve()),
                capture_sha256=digest(index),capture_hashes_sha256=record['hashes_sha256'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('capture',type=Path)
    parser.add_argument('--terminal',action='store_true')
    args = parser.parse_args()
    print(json.dumps(validate_capture(args.capture,terminal=args.terminal),indent=2))
