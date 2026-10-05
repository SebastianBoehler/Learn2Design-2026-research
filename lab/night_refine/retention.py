"""Retain exact terminal allocations and raw without changing their outcomes."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_run import validate_outcome
from lab.followup_wave.deploy import spec_from
from lab.followup_wave.transport import ssh, verify_identity
from lab.fresh_panel_fu.retention import hashes, remote_dir_exists, retain_directory
from .protocol import RUN, assignment, read_decision

from .accounting import accounting

KEYS = {'infra-smoke'} | {f'mechanics-{i}' for i in range(4)} | {f'arm-{i}' for i in range(12)}


def identity(key):
    row = json.loads((RUN / 'deployment.json').read_text())
    remote, local = Path(row['remote_root']), Path(row['local_root'])
    if (key not in KEYS or key not in row['jobs'] or
            remote.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design') or
            remote.name != row['name'] or not row['name'].startswith('night-refine-') or
            row['source'] != json.loads((RUN / 'preparation.json').read_text())['source']):
        raise ValueError('unregistered Overnight allocation')
    spec = spec_from(local / key / 'control')
    ledger = json.loads((local / key / 'identity.json').read_text())
    verify_identity(ledger, spec)
    if ledger['job_id'] != row['jobs'][key] or spec.source_sha256 != row['source']:
        raise ValueError('Overnight ledger differs')
    return row, remote, local, spec, ledger


def raw_status(directory, source, case, job, complete):
    result = directory / 'result.json'
    validation = directory / 'validated.json'
    if result.exists():
        blob = result.read_bytes()
        row = json.loads(blob)
        if (row.get('source') != source or row.get('assignment') != case or
                row.get('allocation', {}).get('job_id') != job):
            raise ValueError('retained raw identity differs')
        files = hashes(directory)
        actual = {k: v for k, v in files.items() if k not in ('result.json', 'validated.json')}
        if row.get('files') != actual:
            raise ValueError('retained raw inventory or hashes differ')
        if complete or validation.exists():
            from .validate import validated
            validated(directory, source, case)
            return 'validated' if complete else 'validated_raw_failed_allocation'
        return 'failed_result_retained'
    if complete:
        raise ValueError('completed allocation has no scientific result')
    failure = directory / 'serialization-failure.json'
    if failure.exists():
        row = json.loads(failure.read_text())
        if (row['source'] != source or row['assignment'] != case or
                row['allocation']['job_id'] != job or row['files'] != {
                    k: v for k, v in hashes(directory).items() if k != failure.name}):
            raise ValueError('serialization failure evidence differs')
        return 'serialization_failure_retained'
    return 'partial_raw_retained'


def capture(key):
    row, remote, local, spec, ledger = identity(key)
    receipt_path = RUN / f'retention-{key}.json'
    if receipt_path.exists():
        receipt = json.loads(receipt_path.read_text())
        if receipt['source'] != row['source'] or receipt['job_id'] != ledger['job_id']:
            raise ValueError('existing retention identity differs')
        for field, names in (('stage_directory', 'stage_files'), ('raw_directory', 'raw_files')):
            if receipt[field] and hashes(Path(receipt[field])) != receipt[names]:
                raise ValueError('retained bytes changed')
        return receipt
    terminal = accounting(ledger['job_id'])
    # Controller outcome seals allocation artifacts after terminal accounting.
    exists = ssh('test -f ' + shlex.quote(str(remote / key / 'outcome.json')) +
                 ' && printf yes || printf no').decode()
    if exists != 'yes':
        raise ValueError('terminal controller outcome not yet durable')
    stage = RUN / 'retained' / 'stages' / key
    retain_directory(remote / key, stage)
    if json.loads((stage / 'identity.json').read_text()) != ledger:
        raise ValueError('remote allocation ledger differs')
    complete = terminal['state'] == 'COMPLETED' and terminal['exit_code'] == '0:0'
    status, raw, raw_files = 'failed_allocation_retained', None, {}
    if complete:
        outcome = json.loads((stage / 'outcome.json').read_text())
        validate_outcome(outcome, spec)
        if outcome['result_sha256'] != hashlib.sha256((stage / 'result.json').read_bytes()).hexdigest():
            raise ValueError('allocation result hash differs from controller outcome')
    if key == 'infra-smoke' and complete:
        result = json.loads((stage / 'result.json').read_text())
        if (result.get('status') != 'success' or result.get('job_id') != ledger['job_id'] or
                result.get('task_id') != spec.task_id or result['gpu']['name'] != 'NVIDIA A100-PCIE-40GB'):
            raise ValueError('zero-Objective infrastructure probe differs')
        status = 'validated_infrastructure'
    elif key != 'infra-smoke':
        mechanics = key.startswith('mechanics-')
        choice = 'coupled' if mechanics else read_decision(local, row['source'])['choice']
        case = assignment(int(key.split('-')[-1]), choice, mechanics)
        if remote_dir_exists(remote / 'raw' / key):
            raw = RUN / 'retained' / 'raw' / key
            retain_directory(remote / 'raw' / key, raw)
            status = raw_status(raw, row['source'], case, ledger['job_id'], complete)
            raw_files = hashes(raw)
        elif complete:
            raise ValueError('completed science has no raw')
    receipt = dict(key=key, job_id=ledger['job_id'], source=row['source'],
        accounting=terminal, status=status, stage_directory=str(stage), stage_files=hashes(stage),
        raw_directory=str(raw) if raw else None, raw_files=raw_files,
        captured_at=datetime.now(timezone.utc).isoformat())
    frozen(receipt_path, receipt)
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('key', choices=sorted(KEYS))
    print(json.dumps(capture(**vars(parser.parse_args())), indent=2))
