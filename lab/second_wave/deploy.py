"""Dispatch three exact, serial pilot/full chains after the running Q lanes."""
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
from .dependency import attach, parent
from .plan import prepare, smoke_plan
from .protocol import ROOT, RUN, EXPERIMENT, METHODS, PARENTS, assignment


def authorized():
    row = json.loads((RUN/'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT, methods=list(METHODS), science_arms=3,
        pilot_arms=3, maximum_concurrency=3, topologies=[426]*3, seconds=14400,
        pilot_seconds=2400, parent_jobs=list(PARENTS), parent_dependency_kind='afterany',
        no_automatic_retry=True, no_heartbeat=True, ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal')
    if any(row.get(k) != value for k, value in expected.items()):
        raise ValueError('second-wave authorization differs')
    return row


def predecessor(index):
    row = json.loads((ROOT/'run_data/quota-dev/deployment.json').read_text())
    if (row['source'] != '3013e342b961d82401eaa710dec3c66dbd9521f6b03a0e26e215f127223915ee'
            or row['jobs'][f'lane-{index}'] != PARENTS[index]):
        raise ValueError('Q deployment differs')
    ident = json.loads((Path(row['local_root'])/f'lane-{index}/identity.json').read_text())
    if (ident['job_id'] != PARENTS[index] or ident['source_sha256'] != row['source'] or
            any(ident[k] != v for k, v in dict(cluster='galvani', user='gfh527',
                                               account='gehler').items())):
        raise ValueError('Q predecessor identity differs')
    return ident


def reserve(row):
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT/'lab/round2_usage.json'
        data = json.loads(path.read_text())
        existing = data.setdefault('active_allocations', [])
        same = [x for x in existing if x.get('experiment') == EXPERIMENT]
        if any(x['source'] != row['source'] or x['remote_root'] != row['remote_root']
               for x in same):
            raise ValueError('different second-wave reservation exists')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'],
            estimated_allocation_gpu_hours=3*(1+5/60+4+35/60+2*5/60),
            science_arms=3, pilot_arms=3, scored_seconds_per_arm=14400,
            maximum_new_concurrency=3,
            authorization_basis='Sep24 user requested three methods after Q on measured426',
            jobs=row['jobs'])
        data['active_allocations'] = [x for x in existing if x.get('experiment') != EXPERIMENT]+[reservation]
        save(path, data)


def validate_plan(target, spec, source, prerequisite, stage):
    spec.validate()
    if (spec.cluster, spec.user, spec.account, spec.partition, spec.qos,
            spec.nodes, spec.tasks, spec.gpus) != (
            'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal', 1, 1, 1):
        raise ValueError('allocation identity differs')
    resources = {'smoke': ('00:05:00', 2, '8G'),
                 'pilot': ('01:05:00', 4, '32G'),
                 'lane': ('04:35:00', 4, '32G')}
    if (spec.time_limit, spec.cpus, spec.memory) != resources[stage]:
        raise ValueError('allocation resources differ')
    batch = (target/'job.sbatch').read_bytes()
    if (spec.source_sha256 != source or
            hashlib.sha256(batch).hexdigest() != spec.script_sha256 or
            '#SBATCH --no-requeue' not in batch.decode()):
        raise ValueError('source/script identity differs')
    directive = f"#SBATCH --dependency={prerequisite['kind']}:{prerequisite['job_id']}"
    if ([s for s in batch.decode().splitlines() if s.startswith('#SBATCH --dependency=')]
            != [directive] or
            json.loads((target/'prerequisite.json').read_text()) != prerequisite):
        raise ValueError('predecessor differs')


def deploy():
    auth = authorized()
    prep = json.loads((RUN/'preparation.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if json.loads((local/'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('prelaunch tests failed')
    validate_preparation(local, prep)
    if not (local/'authorization.json').exists():
        frozen(local/'authorization.json', auth)
    elif json.loads((local/'authorization.json').read_text()) != auth:
        raise ValueError('authorization drift')
    parents = [predecessor(i) for i in range(3)]
    preflight(local)
    runtime = json.loads((ROOT/'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = ('import importlib.metadata as m,json;print(json.dumps({n:m.version(n) '
            'for n in '+repr(list(runtime['versions']))+'}))')
    versions = json.loads(ssh(shlex.join([python, '-c', code])))
    if versions != runtime['versions']:
        raise ValueError('runtime version drift')
    if not (local/'runtime-versions.json').exists():
        frozen(local/'runtime-versions.json', versions)
    pointer = RUN/'deployment.json'
    if pointer.exists():
        row = json.loads(pointer.read_text())
        if row['source'] != source or row['local_root'] != str(local):
            raise ValueError('deployment conflict')
    else:
        name = 'second-wave-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
        row = dict(name=name, source=source, local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name,
            parent_jobs=list(PARENTS), jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    if not (local/'uploaded.json').exists():
        keys = [f'{stage}-{i}' for stage in ('pilot-smoke', 'pilot', 'science-smoke', 'lane')
                for i in range(3)]
        dirs = ['repo']+[f'{key}/{child}' for key in keys for child in ('control', 'logs')]
        ssh('set -euo pipefail; umask 077; mkdir -p '+shlex.join([str(remote/d) for d in dirs]))
        for file in ('source.tar.gz', 'manifest.json'):
            send(local/file, remote/file)
        code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path('+repr(str(remote))+');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
        ssh(shlex.join(['/usr/bin/python3', '-c', code]))
        frozen(local/'uploaded.json', dict(source=source, remote_root=str(remote)))

    for index in range(3):
        assignment(index)
        previous = parents[index]
        for stage in ('pilot-smoke', 'pilot', 'science-smoke', 'lane'):
            key = f'{stage}-{index}'
            target = local/key/'control'
            prereq = parent(previous, 'afterany' if stage == 'pilot-smoke' else 'afterok')
            if target.exists():
                spec = spec_from(target)
            else:
                if stage.endswith('smoke'):
                    spec = smoke_plan(target, task_id=name+'-'+key,
                        submission_nonce=name+'-'+key, cluster='galvani', user='gfh527',
                        account='gehler', partition='a100-galvani', qos='normal',
                        remote_campaign=remote/key, remote_root=remote/'repo',
                        remote_python='/usr/bin/python3', source_sha256=source)
                else:
                    spec = prepare(target, remote, name+'-'+key, source, python,
                                   index, pilot=(stage == 'pilot'))
                spec = attach(target, spec, prereq)
            validate_plan(target, spec, source, prereq,
                          'smoke' if stage.endswith('smoke') else stage)
            previous = launch_exact(target.parent, remote, spec)
            row['jobs'][key] = previous['job_id']
            save(pointer, row)
            save(local/'dispatch-progress.json', row)
            reserve(row)
    if not (local/'dispatched.json').exists():
        frozen(local/'dispatched.json', row)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    deploy()
