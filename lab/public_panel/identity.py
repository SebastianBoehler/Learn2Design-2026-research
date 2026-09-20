"""Freeze only this campaign and its reused infrastructure; verify the submitted ZIP."""
import hashlib
import json
import zipfile
from .protocol import ROOT, HERE, ZIP_PATH, ZIP_SHA


def verify_package():
    if hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest() != ZIP_SHA:
        raise ValueError('submission213 archive differs')
    with zipfile.ZipFile(ZIP_PATH) as archive:
        identity = json.loads(archive.read('SCIENTIFIC_IDENTITY.json'))
        if len(archive.namelist()) != 15:
            raise ValueError('submission213 inventory differs')
        for name, digest in identity['members'].items():
            if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError('submission213 member differs: '+name)
            if name.startswith('lab/') and name.endswith('.py') and not name.endswith('__init__.py'):
                if (ROOT/name).read_bytes() != archive.read(name):
                    raise ValueError('imported scientific module differs from ZIP: '+name)
    return identity


def source_paths():
    relatives = ['lab/__init__.py', 'lab/parallel_context.py',
        'lab/public_reference/identity.py', 'lab/public_reference/night_queue.py',
        'lab/public_reference/screen_audit.py', 'lab/reset_age/transport.py',
        'lab/reset_age/observer.py', 'lab/reset_age/state.py', 'lab/reset_age/patch.py',
        'lab/reset_age/mixed.py', 'lab/reset_age/algorithm.py',
        'lab/reset_age/benchmark.py', 'lab/reset_age/mixed_benchmark.py']
    return sorted(set([ROOT/p for p in relatives] + list((ROOT/'lab/campaigns').glob('*.py'))
        + list(HERE.glob('*.py')) + [HERE/'preregistration.md', HERE/'bases.json', ZIP_PATH,
                                   ROOT/'lab/tests/test_public_panel.py']))


def fingerprint():
    verify_package()
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode()+b'\0'+path.read_bytes()+b'\0')
    return digest.hexdigest()


def require_source(source):
    if fingerprint() != source:
        raise ValueError('public panel frozen source differs')
