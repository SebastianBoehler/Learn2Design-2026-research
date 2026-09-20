"""Source and public asset identity, including unchanged upstream bytes."""
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ASSETS = ROOT / 'run_data/exp092/reference'


def source_paths():
    return (sorted(HERE.glob('*.py')) + [HERE/'assets.json', HERE/'preregistration.md',
                                      HERE/'geometry_breadth_preregistration.md',
                                      HERE/'fresh_pairs_preregistration.md']
            + sorted((ROOT/'lab/campaigns').glob('*.py')) + [ROOT/'lab/parallel_context.py',
                ROOT/'lab/analysis/frozen_python.py']
            + [ASSETS/n for n in json.loads((HERE/'assets.json').read_text())]
            + sorted((ROOT/'lab/reset_age').glob('*.py'))
            + sorted((ROOT/'lab/reset_age').glob('*.json'))
            + sorted((ROOT/'lab/reset_age').glob('*.md')))


def fingerprint():
    h = hashlib.sha256()
    for p in source_paths():
        h.update(p.relative_to(ROOT).as_posix().encode() + b'\0' + p.read_bytes() + b'\0')
    return h.hexdigest()


def require_source(source):
    for name, digest in json.loads((HERE/'assets.json').read_text()).items():
        if hashlib.sha256((ASSETS/name).read_bytes()).hexdigest() != digest:
            raise ValueError('asset drift: ' + name)
    if fingerprint() != source:
        raise ValueError('source mismatch')
