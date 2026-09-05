"""Source and immutable donor identities for EXP-084."""
import hashlib
import json
from pathlib import Path
from . import protocol

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
CONTROL = ROOT / '.weco/overnight_a100/submission_candidate_archive20_archive60/submission.py'
DONORS = ROOT / 'run_data/round2/donor_artifact.json'


def require_inputs():
    for path, expected in ((CONTROL, protocol.CONTROL_SHA256), (DONORS, protocol.DONOR_SHA256)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'frozen input mismatch: {path}')
    return json.loads(DONORS.read_text())


def source_paths():
    helpers = ['analysis/exp084.py', 'basin_optimizer.py', 'basin_selection.py', 'basin_proposals.py',
               'corpus_bounds.py', 'corpus_transfer.py', 'corpus_selection.py',
               'active_trajectory/role_prior.py', 'campaigns/durable_json.py',
               'campaigns/runtime_provenance.py']
    return sorted(HERE.glob('*.py')) + [HERE / 'preregistration.md', CONTROL, DONORS] + [ROOT / 'lab' / x for x in helpers]


def fingerprint():
    require_inputs()
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode() + b'\0' + path.read_bytes() + b'\0')
    return digest.hexdigest()


def require_source(expected):
    actual = fingerprint()
    if actual != expected:
        raise ValueError('EXP-084 scientific source mismatch')
    return actual
