"""Dispatch four independent smoke/U/smoke/F chains through held controllers."""
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.followup_wave.dependency import attach
from lab.followup_wave.deploy import (bind_stage, spec_from, submit,
    validate_plan, validate_preparation)
from lab.followup_wave.transport import ssh
from lab.fresh_panel.deploy import upload
from .plan import prepare as science_plan, smoke_plan
from .preparation import authorized
from .protocol import ROOT, RUN, EXPERIMENT, assignment


def preflight(local):
    original = json.loads((ROOT / 'run_data/fresh-panel/deployment.json').read_text())
    prior_h = json.loads((ROOT / 'run_data/fresh-panel-h/deployment.json').read_text())
    old = set(original['jobs'].values()) | set(prior_h['jobs'].values())
    if len(old) != 24 or any(not str(job).isdigit() for job in old):
        raise ValueError('predecessor job census differs')
    ids = ','.join(sorted(old, key=int))
    raw = ssh('set -euo pipefail; test "$(id -un)" = gfh527; '
        'scontrol show config | awk -F= \'/^ClusterName/{gsub(/ /,"",$2); print $2}\'; '
        'sacctmgr show associations user=gfh527 format=Cluster,Account,User,Partition,QOS; '
        'scontrol show partition a100-galvani; sinfo -p a100-galvani; '
        'sshare -A gehler -u gfh527 -l; squeue -u gfh527; '
        'sacct -X -n -P -j ' + ids +
        ' --format=JobIDRaw,User,Account,Cluster,State,ExitCode')
    lines = raw.decode().splitlines()
    if (not lines or lines[0].strip() != 'galvani' or
            not any('gehler' in line and 'gfh527' in line and 'normal' in line for line in lines) or
            not any('State=UP' in line for line in lines)):
        raise ValueError('live scheduler identity or partition differs')
    rows = [line.split('|') for line in lines if line.split('|')[0] in old]
    if ({row[0] for row in rows} != old or len(rows) != len(old) or
            any(len(row) != 6 or row[1:4] != ['gfh527', 'gehler', 'galvani'] or
                row[4] not in ('COMPLETED', 'FAILED', 'CANCELLED') for row in rows)):
        raise ValueError('predecessor jobs lack exact terminal accounting')
    frozen(local / 'preflight.json', dict(at=datetime.now(timezone.utc).isoformat(),
        prior_jobs=sorted(old, key=int), sha256=hashlib.sha256(raw).hexdigest(),
        text=raw.decode()))


def reserve(row):
    with (ROOT / 'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT / 'lab/round2_usage.json'
        data = json.loads(path.read_text())
        active = data.setdefault('active_allocations', [])
        same = [item for item in active if item.get('experiment') == EXPERIMENT]
        if any(item['source'] != row['source'] or item['remote_root'] != row['remote_root'] for item in same):
            raise ValueError('different F/U reservation exists')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'], jobs=row['jobs'],
            science_arms=8, scored_seconds_per_arm=14_400,
            maximum_new_concurrency=4, no_automatic_retry=True,
            estimated_allocation_gpu_hours=8 * ((4 + 35 / 60) + (5 / 60)))
        data['active_allocations'] = [item for item in active
                                      if item.get('experiment') != EXPERIMENT] + [reservation]
        save(path, data)


def runtime_check(local):
    runtime = json.loads((ROOT / 'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = ('import importlib.metadata as m,json;'
            'import jax,dfbench,optax,scipy.optimize;'
            'print(json.dumps({n:m.version(n) for n in ' +
            repr(list(runtime['versions'])) + '}))')
    versions = json.loads(ssh(shlex.join([python, '-c', code])))
    if versions != runtime['versions']:
        raise ValueError('scientific runtime version drift')
    receipt = dict(python=python, versions=versions, imports=('jax', 'dfbench',
                   'optax', 'scipy.optimize'))
    if (local / 'runtime-versions.json').exists():
        if json.loads((local / 'runtime-versions.json').read_text()) != receipt:
            raise ValueError('scientific runtime receipt differs')
    else:
        frozen(local / 'runtime-versions.json', receipt)
    return python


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
    python = runtime_check(local)
    pointer = RUN / 'deployment.json'
    if pointer.exists():
        row = json.loads(pointer.read_text())
        if row['source'] != source or row['local_root'] != str(local):
            raise ValueError('deployment source conflict')
    else:
        name = 'fresh-panel-fu-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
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

    for lane in range(4):
        previous = None
        for index in (2 * lane, 2 * lane + 1):
            assignment(index)
            smoke = stage(f'arm-smoke-{index}', index, 'smoke',
                          (previous,) if previous else ())
            previous = stage(f'arm-{index}', index, 'arm', (smoke,))
    if not (local / 'dispatched.json').exists():
        frozen(local / 'dispatched.json', row)
    return row


if __name__ == '__main__':
    print(json.dumps(deploy(), indent=2))
