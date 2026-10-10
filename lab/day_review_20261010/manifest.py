"""Immutable per-worker identity and package admission, without evaluations."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

from lab.campaigns.runtime_provenance import canonical_fingerprint

SCHEMA = 'learn2design.day-review-worker.v1'
DEADLINE = '2026-10-10T14:15:00Z'
PACKAGE_VERSIONS = ('dfbench', 'differometor', 'jax', 'jaxlib', 'numpy', 'optax',
                    'h5py', 'jax-cuda13-plugin', 'jax-cuda13-pjrt')
SOURCE_FILES = (
    'lab/__init__.py', 'lab/day_review_20261010/__init__.py',
    'lab/day_review_20261010/manifest.py', 'lab/day_review_20261010/entry.py',
    'lab/day_review_20261010/history.py', 'lab/day_review_20261010/worker.py',
    'lab/day_review_20261010/runtime.py', 'lab/day_review_20261010/infra.py',
    'lab/submission_clean/__init__.py', 'lab/submission_clean/equivalence.py',
    'lab/campaigns/__init__.py', 'lab/campaigns/durable_artifacts.py',
    'lab/campaigns/runtime_provenance.py', 'lab/campaigns/runtime_provenance_v2.py',
)


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def timestamp(value: str) -> dt.datetime:
    parsed = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None or parsed.utcoffset() != dt.timedelta(0):
        raise ValueError('timestamp must have an explicit UTC offset')
    return parsed


def _sha(value: object) -> None:
    if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('expected a lowercase SHA-256')


def _absolute(value: str) -> Path:
    path = Path(value)
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError(f'expected a canonical absolute path: {value}')
    return path


def validate_manifest(value: dict) -> None:
    required = {'schema', 'task_id', 'kind', 'variant', 'topology_seed', 'optimizer_seed',
                'budget_seconds', 'task_dir', 'package_zip', 'package_sha256',
                'package_members', 'sources', 'slurm', 'runtime_compatibility'}
    expected = required | ({'latest_start_utc'} if value.get('kind') == 'science'
                           else {'qualification_protocol'})
    if set(value) != expected or value.get('schema') != SCHEMA:
        raise ValueError('worker manifest schema or fields mismatch')
    if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9_-]{0,110}', value['task_id']):
        raise ValueError('invalid task identity')
    if not isinstance(value['variant'], str) or not value['variant']:
        raise ValueError('missing variant')
    for field in ('topology_seed', 'optimizer_seed'):
        if type(value[field]) is not int or not 0 <= value[field] < 2**32:
            raise ValueError(f'invalid {field}')
    if value['kind'] == 'science':
        if value['budget_seconds'] != 14400 or value['latest_start_utc'] not in (DEADLINE, None):
            raise ValueError('science requires the fixed four-hour budget and registered start policy')
    elif value['kind'] == 'qualification':
        protocol = value['qualification_protocol']
        if (set(protocol) != {'id', 'started_not_before_utc', 'latest_start_utc', 'budget_seconds'}
                or not protocol['id'] or protocol['budget_seconds'] != 2100
                or value['budget_seconds'] != 2100
                or timestamp(protocol['started_not_before_utc']) >= timestamp(protocol['latest_start_utc'])):
            raise ValueError('qualification requires an explicit 2100-second protocol and start window')
    else:
        raise ValueError('unsupported worker kind')
    _absolute(value['task_dir'])
    _absolute(value['package_zip'])
    _sha(value['package_sha256'])
    if not isinstance(value['sources'], dict) or not value['sources']:
        raise ValueError('missing source closure')
    for path, expected_sha in value['sources'].items():
        _absolute(path)
        _sha(expected_sha)
    if not isinstance(value['package_members'], dict) or 'submission.py' not in value['package_members']:
        raise ValueError('missing packaged optimizer identity')
    for name, expected_sha in value['package_members'].items():
        parts = PurePosixPath(name)
        if (parts.is_absolute() or '..' in parts.parts or '\\' in name
                or str(parts) != name or not parts.parts):
            raise ValueError('unsafe package member')
        _sha(expected_sha)
    target = dict(cluster='galvani', user='gfh527', account='gehler',
                  partition='a100-galvani', qos='normal', gpus=1, cpus=2, memory_mib=32768)
    if value['slurm'] != target:
        raise ValueError('Slurm target or resource request mismatch')
    runtime = value['runtime_compatibility']
    if set(runtime) != {'python', 'package_versions', 'package_identities', 'evaluator_sources', 'environment',
                        'driver_version', 'cuda_major', 'os'}:
        raise ValueError('runtime compatibility fields mismatch')
    if not runtime['python'] or not set(PACKAGE_VERSIONS) <= set(runtime['package_versions']):
        raise ValueError('missing pinned Python or numerical/evaluator package versions')
    if not runtime['driver_version'] or runtime['cuda_major'] != 13 or not runtime['os']:
        raise ValueError('missing pinned driver, CUDA13, or operating-system identity')
    if set(runtime['package_identities']) != set(runtime['package_versions']):
        raise ValueError('package binary identity set differs from version inventory')
    for name, identity in runtime['package_identities'].items():
        if (set(identity) != {'version', 'normalized_record_sha256', 'metadata_sha256'}
                or identity['version'] != runtime['package_versions'][name]):
            raise ValueError('package binary identity/version mismatch')
        _sha(identity['normalized_record_sha256'])
        _sha(identity['metadata_sha256'])
    if set(runtime['evaluator_sources']) != {'dfbench', 'differometor'}:
        raise ValueError('missing evaluator source fingerprints')
    for expected_sha in runtime['evaluator_sources'].values():
        _sha(expected_sha)
    from lab.campaigns.runtime_provenance import ENVIRONMENT_KEYS
    if set(runtime['environment']) != set(ENVIRONMENT_KEYS) - {'CUDA_VISIBLE_DEVICES'}:
        raise ValueError('runtime environment policy is incomplete')
    if runtime['environment']['JAX_PLATFORMS'] != 'cuda':
        raise ValueError('CPU fallback must be disabled with JAX_PLATFORMS=cuda')


def load_manifest(path: Path, expected_sha: str) -> dict:
    _sha(expected_sha)
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha:
        raise ValueError('worker manifest SHA-256 mismatch')
    value = json.loads(raw)
    validate_manifest(value)
    return value


def verify_sources(value: dict) -> str:
    root = Path(__file__).resolve().parents[2]
    required = {str(root / path) for path in SOURCE_FILES}
    if not required <= set(value['sources']):
        raise ValueError('worker source closure omits an executed module')
    for path, expected_sha in value['sources'].items():
        if digest(Path(path)) != expected_sha:
            raise ValueError(f'source SHA-256 mismatch: {path}')
    return canonical_fingerprint(value['sources'])


def verify_package(value: dict) -> None:
    path = Path(value['package_zip'])
    if digest(path) != value['package_sha256']:
        raise ValueError('package ZIP SHA-256 mismatch')
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        if len(members) != len(value['package_members']) or set(archive.namelist()) != set(value['package_members']):
            raise ValueError('package ZIP member set mismatch')
        for member in members:
            if member.is_dir() or (member.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError('package contains a directory or symbolic link')
            value_sha = hashlib.sha256()
            with archive.open(member) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    value_sha.update(chunk)
            if value_sha.hexdigest() != value['package_members'][member.filename]:
                raise ValueError(f'package member SHA-256 mismatch: {member.filename}')


def extract_package(value: dict) -> Path:
    verify_package(value)
    target = Path(value['task_dir']) / 'package'
    target.mkdir(mode=0o700)
    with zipfile.ZipFile(value['package_zip']) as archive:
        archive.extractall(target)
    for name, expected_sha in value['package_members'].items():
        if digest(target / name) != expected_sha:
            raise ValueError(f'extracted package member SHA-256 mismatch: {name}')
    return target
