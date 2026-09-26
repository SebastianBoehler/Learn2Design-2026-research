"""Submit one serial U/N lane through durable held-job controllers."""
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.followup_wave.dependency import attach
from lab.followup_wave.deploy import (bind_stage, preflight, spec_from,
    submit, validate_plan, validate_preparation)
from lab.followup_wave.transport import ssh, send
from .plan import prepare as science_plan, smoke_plan
from .preparation import authorized
from .protocol import ROOT, RUN, EXPERIMENT, assignment


def reserve(row):
    with (ROOT / 'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT / 'lab/round2_usage.json'
        data = json.loads(path.read_text())
        existing = data.setdefault('active_allocations', [])
        same = [item for item in existing if item.get('experiment') == EXPERIMENT]
        if any(item['source'] != row['source'] or item['remote_root'] != row['remote_root'] for item in same):
            raise ValueError('different fresh-pair reservation exists')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'], jobs=row['jobs'],
            science_arms=2, scored_seconds_per_arm=14400,
            maximum_new_concurrency=1, no_automatic_retry=True,
            estimated_allocation_gpu_hours=2 * (4 + 35 / 60) + 2 * (5 / 60))
        data['active_allocations'] = [item for item in existing
                                      if item.get('experiment') != EXPERIMENT] + [reservation]
        save(path, data)


def upload(local, remote, source):
    receipt = dict(source=source, remote_root=str(remote))
    if (local / 'uploaded.json').exists():
        if json.loads((local / 'uploaded.json').read_text()) != receipt:
            raise ValueError('uploaded source identity differs')
        return
    keys = [f'{kind}-{i}' for i in range(2) for kind in ('arm-smoke', 'arm')]
    dirs = ['repo', 'arms'] + [f'{key}/{part}' for key in keys
                              for part in ('control', 'logs')]
    ssh('set -euo pipefail; umask 077; mkdir -p ' +
        shlex.join([str(remote / name) for name in dirs]))
    for name in ('source.tar.gz', 'manifest.json'):
        send(local / name, remote / name)
    code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path(' +
            repr(str(remote)) + ');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
    ssh(shlex.join(['/usr/bin/python3', '-c', code]))
    frozen(local / 'uploaded.json', receipt)


def deploy():
    authorization = authorized()
    prep = json.loads((RUN / 'preparation.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if json.loads((local / 'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('prelaunch tests failed')
    validate_preparation(local, prep)
    if not (local / 'authorization.json').exists():
        frozen(local / 'authorization.json', authorization)
    elif json.loads((local / 'authorization.json').read_text()) != authorization:
        raise ValueError('authorization drift')
    if not (local / 'preflight.json').exists():
        preflight(local)
    runtime = json.loads((ROOT / 'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = ('import importlib.metadata as m,json;print(json.dumps({n:m.version(n) '
            'for n in ' + repr(list(runtime['versions'])) + '}))')
    versions = json.loads(ssh(shlex.join([python, '-c', code])))
    if versions != runtime['versions']:
        raise ValueError('runtime version drift')
    if not (local / 'runtime-versions.json').exists():
        frozen(local / 'runtime-versions.json', dict(versions=versions))
    pointer = RUN / 'deployment.json'
    if pointer.exists():
        row = json.loads(pointer.read_text())
        if row['source'] != source or row['local_root'] != str(local):
            raise ValueError('deployment source conflict')
    else:
        name = 'fresh-pair-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
        row = dict(name=name, source=source, local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/' + name,
            jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    upload(local, remote, source)

    def stage(key, index, kind, predecessors=()):
        target = local / key / 'control'
        task_id = name + '-' + key
        if target.exists():
            spec = spec_from(target)
        elif kind == 'smoke':
            spec = smoke_plan(target, task_id=task_id, submission_nonce=task_id,
                cluster='galvani', user='gfh527', account='gehler',
                partition='a100-galvani', qos='normal',
                remote_campaign=remote / key, remote_root=remote / 'repo',
                remote_python='/usr/bin/python3', source_sha256=source)
            if predecessors:
                spec = attach(target, spec, predecessors)
        else:
            spec = science_plan(target, remote, task_id, source, python, index)
            spec = attach(target, spec, predecessors)
        bind_stage(spec, task_id, remote / key)
        validate_plan(target, spec, source, predecessors, kind)
        identity = submit(target.parent, remote, spec)
        row['jobs'][key] = identity['job_id']
        save(pointer, row)
        save(local / 'dispatch-progress.json', row)
        reserve(row)
        return identity

    previous = None
    for index in range(2):
        assignment(index)
        smoke = stage(f'arm-smoke-{index}', index, 'smoke',
                      (previous,) if previous else ())
        previous = stage(f'arm-{index}', index, 'arm', (smoke,))
    if not (local / 'dispatched.json').exists():
        frozen(local / 'dispatched.json', row)
    return row


if __name__ == '__main__':
    print(json.dumps(deploy(), indent=2))
