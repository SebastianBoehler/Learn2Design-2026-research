"""Submit the frozen three-lane chain through durable held-job controllers."""
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.probe_allocation.identity import digest_manifest
from .dependency import attach, verify as verify_dependency
from .plan import prepare as science_plan, smoke_plan
from .preparation import authorized
from .protocol import ROOT, RUN, EXPERIMENT, PILOTS, assignment
from .transport import ssh, send, dispatch, verify_identity


def validate_preparation(local, receipt):
    if json.loads((local / 'preparation.json').read_text()) != receipt:
        raise ValueError('preparation pointer differs')
    manifest = json.loads((local / 'manifest.json').read_text())
    if (digest_manifest(manifest) != receipt['source'] or
            hashlib.sha256((local / 'source.tar.gz').read_bytes()).hexdigest() != receipt['archive_sha256']):
        raise ValueError('frozen source identity differs')
    for name, digest in manifest.items():
        path = Path(name)
        if path.is_absolute() or '..' in path.parts or hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError('source drift after testing: ' + name)


def preflight(local):
    raw = ssh('set -euo pipefail; test "$(id -un)" = gfh527; '
        'scontrol show config | awk -F= \'/^ClusterName/{gsub(/ /,"",$2); print $2}\'; '
        'sacctmgr show associations user=gfh527 format=Cluster,Account,User,Partition,QOS; '
        'scontrol show partition a100-galvani; sinfo -p a100-galvani; '
        'sshare -A gehler -u gfh527 -l; squeue -u gfh527')
    lines = raw.decode().splitlines()
    if (not lines or lines[0].strip() != 'galvani' or
            not any('gehler' in line and 'gfh527' in line and 'normal' in line for line in lines) or
            not any('State=UP' in line for line in lines)):
        raise ValueError('live scheduler identity or partition differs')
    frozen(local / 'preflight.json', dict(at=datetime.now(timezone.utc).isoformat(),
        sha256=hashlib.sha256(raw).hexdigest(), text=raw.decode()))


def reserve(row):
    with (ROOT / 'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT / 'lab/round2_usage.json'
        data = json.loads(path.read_text())
        existing = data.setdefault('active_allocations', [])
        same = [item for item in existing if item.get('experiment') == EXPERIMENT]
        if any(item['source'] != row['source'] or item['remote_root'] != row['remote_root'] for item in same):
            raise ValueError('different followup-wave reservation exists')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'], jobs=row['jobs'],
            science_arms=9, pilot_arms=1, scored_seconds_per_arm=14400,
            maximum_new_concurrency=3, no_automatic_retry=True,
            estimated_allocation_gpu_hours=9 * (4 + 35 / 60) + (1 + 5 / 60) + 10 * (5 / 60))
        data['active_allocations'] = [item for item in existing if item.get('experiment') != EXPERIMENT] + [reservation]
        save(path, data)


def upload(local, remote, source):
    receipt = dict(source=source, remote_root=str(remote))
    if (local / 'uploaded.json').exists():
        if json.loads((local / 'uploaded.json').read_text()) != receipt:
            raise ValueError('uploaded source identity differs')
        return
    keys = [f'pilot-smoke-{i}' for i in PILOTS] + [f'pilot-{i}' for i in PILOTS]
    keys += [f'arm-smoke-{i}' for i in range(9)] + [f'arm-{i}' for i in range(9)]
    dirs = ['repo'] + [f'{key}/{part}' for key in keys for part in ('control', 'logs')]
    ssh('set -euo pipefail; umask 077; mkdir -p ' +
        shlex.join([str(remote / name) for name in dirs]))
    for name in ('source.tar.gz', 'manifest.json'):
        send(local / name, remote / name)
    code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path(' + repr(str(remote)) + ');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
    ssh(shlex.join(['/usr/bin/python3', '-c', code]))
    frozen(local / 'uploaded.json', receipt)


def validate_plan(target, spec, source, predecessors, stage):
    spec.validate()
    if (spec.cluster, spec.user, spec.account, spec.partition, spec.qos,
            spec.nodes, spec.tasks, spec.gpus) != (
            'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal', 1, 1, 1):
        raise ValueError('prepared allocation identity differs')
    expected = {'smoke': ('00:05:00', 2, '8G'),
                'pilot': ('01:05:00', 4, '32G'),
                'arm': ('04:35:00', 4, '32G')}[stage]
    if ((spec.time_limit, spec.cpus, spec.memory) != expected or
            spec.controller_timeout_seconds != 86400):
        raise ValueError('prepared allocation resources differ')
    batch = (target / 'job.sbatch').read_bytes()
    if (spec.source_sha256 != source or
            hashlib.sha256(batch).hexdigest() != spec.script_sha256 or
            b'#SBATCH --no-requeue' not in batch or
            b'#SBATCH --kill-on-invalid-dep=yes' not in batch):
        raise ValueError('prepared source or script differs')
    verify_dependency(target, spec, predecessors)


def submit(local, remote, spec):
    if (local / 'identity.json').exists():
        row = json.loads((local / 'identity.json').read_text())
    elif (local / 'remote-task.json').exists():
        raw = ssh('cat ' + shlex.quote(str(spec.campaign_dir / 'identity.json')))
        row = json.loads(raw)
        frozen(local / 'identity.json', row)
        frozen(local / 'identity-hash.json', dict(sha256=hashlib.sha256(raw).hexdigest()))
    else:
        row = dispatch(local, remote, spec)
    verify_identity(row, spec)
    return row


def spec_from(target):
    return SlurmJobSpec.from_dict(json.loads((target / 'spec.json').read_text()))


def bind_stage(spec, task_id, campaign):
    if (spec.task_id, spec.job_name, spec.submission_nonce, spec.campaign_dir,
            spec.stdout_path, spec.stderr_path, spec.result_path) != (
            task_id, task_id, task_id, campaign, campaign / 'logs/%j.out',
            campaign / 'logs/%j.err', campaign / 'result.json'):
        raise ValueError('prepared stage identity differs')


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
    scipy = ssh(shlex.join([python, '-c',
        'import importlib.metadata as m;print(m.version("scipy"))'])).decode().strip()
    if scipy != '1.17.1':
        raise ValueError('power solver dependency drift')
    if not (local / 'runtime-versions.json').exists():
        frozen(local / 'runtime-versions.json', dict(versions=versions, scipy=scipy))
    pointer = RUN / 'deployment.json'
    if pointer.exists():
        row = json.loads(pointer.read_text())
        if row['source'] != source or row['local_root'] != str(local):
            raise ValueError('deployment source conflict')
    else:
        name = 'followup-wave-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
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
            spec = science_plan(target, remote, task_id, source, python, index,
                                pilot=kind == 'pilot')
            spec = attach(target, spec, predecessors)
        bind_stage(spec, task_id, remote / key)
        validate_plan(target, spec, source, predecessors, kind)
        identity = submit(target.parent, remote, spec)
        row['jobs'][key] = identity['job_id']
        save(pointer, row)
        save(local / 'dispatch-progress.json', row)
        reserve(row)
        return identity

    for lane in range(3):
        previous = None
        for wave in range(3):
            index = wave * 3 + lane
            assignment(index)
            if index in PILOTS:
                smoke = stage(f'pilot-smoke-{index}', index, 'smoke',
                              (previous,) if previous else ())
                previous = stage(f'pilot-{index}', index, 'pilot', (smoke,))
            smoke = stage(f'arm-smoke-{index}', index, 'smoke',
                          (previous,) if previous else ())
            previous = stage(f'arm-{index}', index, 'arm', (smoke,))
    if not (local / 'dispatched.json').exists():
        frozen(local / 'dispatched.json', row)
    return row


if __name__ == '__main__':
    print(json.dumps(deploy(), indent=2))
