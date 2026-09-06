"""Freeze science plus deployed dependencies before submission."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def source_paths():
    return (sorted(HERE.glob('*.py')) + [HERE / 'preregistration.md']
            + sorted((ROOT / 'lab/campaigns').glob('*.py'))
            + [ROOT / 'lab/parallel_context.py', ROOT / 'lab/parallel_optimizer.py'])


def fingerprint():
    h = hashlib.sha256()
    for p in source_paths():
        h.update(p.relative_to(ROOT).as_posix().encode() + b'\0' + p.read_bytes() + b'\0')
    return h.hexdigest()


def require_source(source):
    if fingerprint() != source:
        raise ValueError('branching source mismatch')
