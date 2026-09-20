"""Read the final local evidence seal; never infer eligibility from reserved seeds."""
import hashlib
import json
import math
from pathlib import Path
import re
from .analysis import advancement
from .panel_schedule import timestamp
from .protocol import METHODS

RESERVATION = Path(__file__).with_name('confirmation-reservation.json')
SEAL = Path(__file__).with_name('confirmation-seal.json')


def require_hash(value):
    if not isinstance(value,str) or not re.fullmatch('[0-9a-f]{64}',value):
        raise ValueError('confirmation seal lacks an evidence SHA256')


def validate_seal(seal):
    reserved = json.loads(RESERVATION.read_text())
    if (seal['schema'] != 'reset-age-confirmation-seal-v1'
            or seal['reservation_sha256'] != reserved['reservation_sha256']
            or seal['scientific_files'] != reserved['scientific_files']):
        raise ValueError('confirmation seal scientific identity mismatch')
    for name,digest in reserved['scientific_files'].items():
        if hashlib.sha256(RESERVATION.with_name(name).read_bytes()).hexdigest() != digest:
            raise ValueError('candidate scientific source differs from development')
    development, audit = seal['development'], seal['panel_audit']
    if (development['source'] != reserved['development_source'] or audit['untouched'] is not True
            or audit['objective_evaluations'] != 0):
        raise ValueError('confirmation requires eligible development and untouched panel')
    sealed, validated, audited = map(timestamp,[seal['sealed_at'],development['validated_at'],audit['completed_at']])
    earliest = timestamp('2026-09-10T00:00:00+02:00')
    if not (earliest <= validated <= sealed <= timestamp('2026-09-10T09:00:00+02:00')
            and earliest <= audited <= sealed and (sealed-audited).total_seconds() <= 1800):
        raise ValueError('confirmation freeze or audit timing violates approved window')
    for digest in [development['validation_sha256'],development['capture_sha256'],audit['sha256']]:
        require_hash(digest)
    results = development['results']
    if len(results) != 2 or {row['topology'] for row in results} != {385,386}:
        raise ValueError('confirmation needs both development groups')
    deltas = []
    for result in sorted(results,key=lambda x:x['topology']):
        require_hash(result['capture_hashes_sha256'])
        require_hash(result['accounting_sha256'])
        for kind,job in reserved['development_jobs'][str(result['topology'])].items():
            terminal = result.get('lifecycle',{}).get(kind,{})
            if (terminal.get('job_id') != job or terminal.get('state') != 'COMPLETED'
                    or terminal.get('observer_success') is not True):
                raise ValueError('development allocations have not closed successfully')
        rows = result['rows']
        if (result['passed'] is not True or len(rows) != 2
                or {row['method'] for row in rows} != set(METHODS)
                or set(result['raw_hashes']) != set(METHODS)):
            raise ValueError('confirmation needs four validated development endpoints')
        for row in rows:
            require_hash(result['raw_hashes'][row['method']])
            if (row['topology'] != result['topology'] or row['age_stage'] != 'development'
                    or not 14280 <= row['scored_seconds'] <= 14520 or not math.isfinite(row['loss'])
                    or row.get('correction_age',{}).get('passed') is not True
                    or row.get('screen_audit',{}).get('passed') is not True):
                raise ValueError('development endpoint validation incomplete')
        losses = {row['method']:row['loss'] for row in rows}
        deltas.append(losses['rank4_reset_age']-losses['rank4'])
    if not advancement(deltas,'development'):
        raise ValueError('development advancement gate failed')
    return {int(k):v for k,v in reserved['bases'].items()}


def require_seal():
    return validate_seal(json.loads(SEAL.read_text()))
