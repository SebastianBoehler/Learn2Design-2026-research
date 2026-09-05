"""Dependency-free source binding for the future four-hour comparison."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROL_SHA256 = '97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8'


def source_paths():
    return ([ROOT/'lab'/name for name in ('parallel_worker.py', 'parallel_context.py',
            'parallel_control.py', 'parallel_optimizer.py', 'scalar_trace.py', 'parallel_run.py',
            'parallel_identity.py', 'parallel_bootstrap.py', 'parallel_plan.py')]
            + [ROOT/'lab/analysis/parallel_depth.py', ROOT/'docs/research/parallel_four_hour_protocol.md']
            + sorted((ROOT/'lab/campaigns').glob('*.py')))


def fingerprint():
    h = hashlib.sha256()
    for p in source_paths():
        h.update(p.relative_to(ROOT).as_posix().encode() + b'\0' + p.read_bytes() + b'\0')
    return h.hexdigest()


def require_source(source):
    if fingerprint() != source:
        raise ValueError('full comparison source mismatch')
