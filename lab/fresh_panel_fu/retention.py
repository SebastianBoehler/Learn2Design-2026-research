"""Retain exact terminal F/U raw, including failed or incomplete arms."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.followup_wave.transport import ssh
from .protocol import RUN, assignment

TERMINAL = {'COMPLETED', 'FAILED', 'CANCELLED', 'TIMEOUT', 'PREEMPTED', 'NODE_FAIL',
            'OUT_OF_MEMORY', 'BOOT_FAIL', 'DEADLINE', 'REVOKED', 'SPECIAL_EXIT'}
PARENT = Path('/mnt/lustre/work/gehler/gfh527/learn2design')


def identity(deployment, key):
    remote = Path(deployment['remote_root'])
    if (remote.parent != PARENT or remote.name != deployment['name'] or
            not remote.name.startswith('fresh-panel-fu-') or
            deployment['source'] != json.loads((RUN / 'preparation.json').read_text())['source']):
        raise ValueError('F/U deployment identity differs')
    job = deployment['jobs'][key]
    if not isinstance(job, str) or not job.isdigit():
        raise ValueError('unregistered Slurm job')
    return remote, key, job


def accounting(job):
    output = ssh(shlex.join(['sacct', '-X', '-n', '-P', '-j', job,
        '--format=JobIDRaw,User,Account,Cluster,State,ExitCode,Elapsed,NodeList,Start,End']))
    rows = [line.split('|') for line in output.decode().splitlines() if line.strip()]
    match = [row for row in rows if len(row) == 10 and row[0] == job]
    if (len(match) != 1 or match[0][1:4] != ['gfh527', 'gehler', 'galvani'] or
            match[0][4] not in TERMINAL):
        raise ValueError(f'arm {job} has no exact terminal accounting: {rows}')
    return dict(zip(('job_id', 'user', 'account', 'cluster', 'state', 'exit_code',
                     'elapsed', 'node', 'start', 'end'), match[0], strict=True))


def hashes(directory):
    return {str(path.relative_to(directory)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(directory.rglob('*')) if path.is_file()}


def remote_dir_exists(path):
    return ssh('if test -d ' + shlex.quote(str(path)) +
               '; then printf yes; else printf no; fi').decode() == 'yes'


def retain_directory(origin, target):
    if not target.exists():
        partial = target.parent / (target.name + '.partial')
        partial.mkdir(parents=True, exist_ok=True, mode=0o700)
        command = ['rsync', '-rtz', '--timeout=60', '-e',
            'ssh -o BatchMode=yes -o ConnectTimeout=15',
            'mlcloud-galvani:' + str(origin) + '/', str(partial) + '/']
        subprocess.run(command, check=True, timeout=900)
        partial.rename(target)
    return hashes(target)


def capture_stage(deployment, key):
    remote, _, job = identity(deployment, key)
    terminal = accounting(job)
    local = Path(deployment['local_root']) / key
    row = json.loads((local / 'identity.json').read_text())
    expected = dict(job_id=job, source_sha256=deployment['source'],
                    cluster='galvani', user='gfh527', account='gehler',
                    task_id=deployment['name'] + '-' + key)
    if any(row.get(name) != value for name, value in expected.items()):
        raise ValueError('durable controller identity differs')
    origin = remote / key
    target = RUN / 'retained-20260927' / 'stages' / key
    remote_files = retain_directory(origin, target) if remote_dir_exists(origin) else {}
    remote_identity = target / 'identity.json'
    if remote_identity.exists():
        if json.loads(remote_identity.read_text()) != row:
            raise ValueError('remote allocation identity differs')
    elif terminal['state'] == 'COMPLETED':
        raise ValueError('completed stage has no remote controller identity')
    started = (terminal['start'] not in ('', 'Unknown', 'None') and
               terminal['node'] not in ('', 'Unknown', 'None', '(null)'))
    receipt = dict(key=key, job_id=job, source=deployment['source'],
        accounting=terminal, allocation_started=started,
        remote_identity_present=remote_identity.exists(),
        local_controller_files=hashes(local), remote_stage_files=remote_files,
        remote_stage_directory=str(target) if remote_files else None,
        captured_at=datetime.now(timezone.utc).isoformat())
    path = RUN / f'retention-stage-{key}.json'
    if path.exists():
        previous = json.loads(path.read_text())
        if {k: v for k, v in previous.items() if k != 'captured_at'} != {
                k: v for k, v in receipt.items() if k != 'captured_at'}:
            raise ValueError('retained stage identity or bytes changed')
        return previous
    frozen(path, receipt)
    return receipt


def raw_status(directory, source, index, complete, job):
    if complete:
        from .validate import validated
        validated(directory, source, index)
        return 'validated'
    case = assignment(index)
    result = directory / 'result.json'
    if result.is_file():
        row = json.loads(result.read_text())
        if (row.get('source') != source or row.get('assignment') != case or
                row.get('method') != case['method'] or
                row.get('allocation', {}).get('job_id') != job):
            raise ValueError('failed raw result identity differs')
        actual = {p.name for p in directory.iterdir() if p.is_file()} - {
            'result.json', 'validated.json'}
        if set(row.get('files', {})) != actual:
            raise ValueError('failed raw inventory differs')
        for name, sha in row.get('files', {}).items():
            if ((directory / name).name != name or
                    hashlib.sha256((directory / name).read_bytes()).hexdigest() != sha):
                raise ValueError('failed raw file hash differs: ' + name)
        receipt = directory / 'validated.json'
        if receipt.is_file():
            expected = dict(source=source, assignment=case,
                result_sha256=hashlib.sha256(result.read_bytes()).hexdigest())
            if json.loads(receipt.read_text()) != expected:
                raise ValueError('failed allocation validation receipt differs')
            # Scientific validation and the allocation outcome are separate facts.
            from .validate import validated
            validated(directory, source, index)
            return 'validated_raw_failed_allocation'
        return 'failed_result_retained'
    failure = directory / 'serialization-failure.json'
    if failure.is_file():
        row = json.loads(failure.read_text())
        if (row.get('source') != source or row.get('assignment') != case or
                row.get('allocation', {}).get('job_id') != job):
            raise ValueError('serialization failure identity differs')
        actual = {p.name for p in directory.iterdir() if p.is_file()} - {failure.name}
        if set(row.get('files', {})) != actual:
            raise ValueError('serialization failure raw inventory differs')
        for name, sha in row['files'].items():
            if ((directory / name).name != name or
                    hashlib.sha256((directory / name).read_bytes()).hexdigest() != sha):
                raise ValueError('serialization failure raw hash differs: ' + name)
        return 'serialization_failure_retained'
    return 'partial_raw_retained'


def capture(index):
    case = assignment(index)
    deployment = json.loads((RUN / 'deployment.json').read_text())
    capture_stage(deployment, f'arm-smoke-{index}')
    key = f'arm-{index}'
    stage = capture_stage(deployment, key)
    remote, _, job = identity(deployment, key)
    terminal = stage['accounting']
    successful = terminal['state'] == 'COMPLETED' and terminal['exit_code'] == '0:0'
    origin = remote / 'arms' / str(index)
    exists = remote_dir_exists(origin)
    target = RUN / 'retained-20260927' / 'arms' / str(index)
    status = 'no_raw_directory'
    files = {}
    if exists:
        retain_directory(origin, target)
        status = raw_status(target, deployment['source'], index, successful, job)
        files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in sorted(target.iterdir()) if p.is_file()}
    elif successful:
        raise ValueError('successful science allocation has no raw directory')
    receipt = dict(case=case, job_id=job,
        source=deployment['source'], accounting=terminal, status=status,
        files=files, directory=str(target) if exists else None,
        captured_at=datetime.now(timezone.utc).isoformat())
    path = RUN / f'retention-{key}.json'
    if path.exists():
        previous = json.loads(path.read_text())
        if {k: v for k, v in previous.items() if k != 'captured_at'} != {
                k: v for k, v in receipt.items() if k != 'captured_at'}:
            raise ValueError('retained science identity or bytes changed')
        return previous['status']
    frozen(path, receipt)
    return status


def capture_all():
    return {index: capture(index) for index in range(8)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('index', type=int)
    print(capture(**vars(parser.parse_args())))
