"""Bind the diagnostic and its unchanged native dependencies to exact bytes."""
import hashlib
import json
from pathlib import Path
from lab.public_reference.identity import ROOT, ASSETS, source_paths as reference_paths

HERE = Path(__file__).resolve().parent


def source_paths():
    return sorted(set(reference_paths() + list(HERE.glob('*.py')) + [HERE/'preregistration.md']))


def fingerprint():
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode() + b'\0' + path.read_bytes() + b'\0')
    return digest.hexdigest()


def require_source(source):
    expected = json.loads((ROOT/'lab/public_reference/assets.json').read_text())
    for name, digest in expected.items():
        if hashlib.sha256((ASSETS/name).read_bytes()).hexdigest() != digest:
            raise ValueError('native asset drift: ' + name)
    if fingerprint() != source:
        raise ValueError('source mismatch')
