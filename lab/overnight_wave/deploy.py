"""Submit the frozen three-lane chain through the held-job Slurm controller."""
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.landscape_search.deploy import validate_preparation
from lab.proposal_followup.deploy import spec_from, launch_exact
from lab.public_panel.deploy import preflight
from lab.reset_age.transport import ssh, send
from lab.second_wave.dependency import attach, parent
from .plan import prepare, smoke_plan
from .protocol import ROOT, RUN, EXPERIMENT, METHODS, TOPOLOGIES, PILOTS, assignment


def authorized():
    row = json.loads((RUN / 'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT, methods=list(METHODS),
        topologies_by_wave=[list(wave) for wave in TOPOLOGIES],
        science_arms=9, pilot_arms=2, maximum_concurrency=3,
        scored_seconds=14400, pilot_seconds=2400, no_automatic_retry=True,
        no_requeue=True, codabench_submission_change=False,
        ssh_alias='mlcloud-galvani', cluster='galvani', user='gfh527',
        account='gehler', partition='a100-galvani', qos='normal')
    if any(row.get(k) != value for k, value in expected.items()):
        raise ValueError('overnight-wave authorization differs')
    return row


def reserve(row):
    with (ROOT / 'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT / 'lab/round2_usage.json'
        data = json.loads(path.read_text())
        existing = data.setdefault('active_allocations', [])
        same = [x for x in existing if x.get('experiment') == EXPERIMENT]
        if any(x['source'] != row['source'] or x['remote_root'] != row['remote_root']
               for x in same):
            raise ValueError('different overnight-wave reservation exists')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'],
            estimated_allocation_gpu_hours=9 * (4 + 35 / 60) + 2 * (1 + 5 / 60) + 11 * (5 / 60),
            science_arms=9, pilot_arms=2, scored_seconds_per_arm=14400,
            maximum_new_concurrency=3, no_automatic_retry=True, jobs=row['jobs'])
        data['active_allocations'] = [x for x in existing if x.get('experiment') != EXPERIMENT] + [reservation]
        save(path, data)


def validate_plan(target, spec, source, prerequisite, stage):
    spec.validate()
    if (spec.cluster, spec.user, spec.account, spec.partition, spec.qos,
            spec.nodes, spec.tasks, spec.gpus) != (
            'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal', 1, 1, 1):
        raise ValueError('allocation identity differs')
    resources = {'smoke': ('00:05:00', 2, '8G'),
                 'pilot': ('01:05:00', 4, '32G'),
                 'arm': ('04:35:00', 4, '32G')}
    if (spec.time_limit, spec.cpus, spec.memory) != resources[stage]:
        raise ValueError('allocation resources differ')
    if spec.controller_timeout_seconds != 86400:
        raise ValueError('controller lifetime differs')
    batch = (target / 'job.sbatch').read_bytes()
    if (spec.source_sha256 != source or
            hashlib.sha256(batch).hexdigest() != spec.script_sha256 or
            '#SBATCH --no-requeue' not in batch.decode()):
        raise ValueError('source/script identity differs')
    directives = [s for s in batch.decode().splitlines()
                  if s.startswith('#SBATCH --dependency=')]
    frozen_parent = target / 'prerequisite.json'
    if prerequisite is None:
        if directives or frozen_parent.exists():
            raise ValueError('unexpected first-lane dependency')
    elif (directives != [f"#SBATCH --dependency=afterok:{prerequisite['job_id']}"] or
          json.loads(frozen_parent.read_text()) != prerequisite):
        raise ValueError('predecessor differs')


def upload(local, remote, source):
    if (local / 'uploaded.json').exists():
        row = json.loads((local / 'uploaded.json').read_text())
        if row != dict(source=source, remote_root=str(remote)):
            raise ValueError('uploaded source identity differs')
        return
    keys = [f'{stage}-{i}' for i in range(9) for stage in ('arm-smoke', 'arm')]
    keys += [f'{stage}-{i}' for i in PILOTS for stage in ('pilot-smoke', 'pilot')]
    dirs = ['repo'] + [f'{key}/{child}' for key in keys for child in ('control', 'logs')]
    ssh('set -euo pipefail; umask 077; mkdir -p ' +
        shlex.join([str(remote / d) for d in dirs]))
    for filename in ('source.tar.gz', 'manifest.json'):
        send(local / filename, remote / filename)
    code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path(' + repr(str(remote)) + ');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
    ssh(shlex.join(['/usr/bin/python3', '-c', code]))
    frozen(local / 'uploaded.json', dict(source=source, remote_root=str(remote)))


def deploy():
    auth = authorized()
    prep = json.loads((RUN / 'preparation.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if json.loads((local / 'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('prelaunch tests failed')
    validate_preparation(local, prep)
    if not (local / 'authorization.json').exists():
        frozen(local / 'authorization.json', auth)
    elif json.loads((local / 'authorization.json').read_text()) != auth:
        raise ValueError('authorization drift')
    preflight(local)
    runtime = json.loads((ROOT / 'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = ('import importlib.metadata as m,json;print(json.dumps({n:m.version(n) '
            'for n in ' + repr(list(runtime['versions'])) + '}))')
    versions = json.loads(ssh(shlex.join([python, '-c', code])))
    if versions != runtime['versions']:
        raise ValueError('runtime version drift')
    if not (local / 'runtime-versions.json').exists():
        frozen(local / 'runtime-versions.json', versions)
    pointer = RUN / 'deployment.json'
    if pointer.exists():
        row = json.loads(pointer.read_text())
        if row['source'] != source or row['local_root'] != str(local):
            raise ValueError('deployment conflict')
    else:
        name = 'overnight-wave-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
        row = dict(name=name, source=source, local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/' + name,
            jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    upload(local, remote, source)

    for lane in range(3):
        previous = None
        for wave in range(3):
            index = wave * 3 + lane
            assignment(index)
            stages = [('pilot-smoke', True), ('pilot', True)] if index in PILOTS else []
            stages += [('arm-smoke', False), ('arm', False)]
            for stage, pilot in stages:
                key = f'{stage}-{index}'
                target = local / key / 'control'
                prerequisite = parent(previous, 'afterok') if previous else None
                if target.exists():
                    spec = spec_from(target)
                elif stage.endswith('smoke'):
                    spec = smoke_plan(target, task_id=name + '-' + key,
                        submission_nonce=name + '-' + key, cluster='galvani',
                        user='gfh527', account='gehler', partition='a100-galvani',
                        qos='normal', remote_campaign=remote / key,
                        remote_root=remote / 'repo', remote_python='/usr/bin/python3',
                        source_sha256=source)
                    if prerequisite:
                        spec = attach(target, spec, prerequisite)
                else:
                    spec = prepare(target, remote, name + '-' + key, source,
                                   python, index, pilot=pilot)
                    spec = attach(target, spec, prerequisite)
                validate_plan(target, spec, source, prerequisite,
                              'smoke' if stage.endswith('smoke') else stage)
                previous = launch_exact(target.parent, remote, spec)
                row['jobs'][key] = previous['job_id']
                save(pointer, row)
                save(local / 'dispatch-progress.json', row)
                reserve(row)
    if not (local / 'dispatched.json').exists():
        frozen(local / 'dispatched.json', row)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    deploy()
