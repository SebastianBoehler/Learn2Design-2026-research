"""Submit three Q development arms behind the already-running Q pilot."""
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.reset_age.transport import ssh, send, dependent_plan
from lab.public_panel.deploy import preflight
from lab.proposal_followup.deploy import spec_from, launch_exact, prior
from lab.landscape_search.deploy import validate_preparation
from .protocol import ROOT, RUN, EXPERIMENT, assignment
from .plan import prepare, smoke_plan


PILOT_JOB = '2912339'
PILOT_SOURCE = 'aa57a390a4d154ee8f3353ba8621dd6cb563699202bc4dd34d30a3be71aafe8f'


def pilot_identity():
    p = ROOT/'run_data/next-search/preparation.json'
    row = json.loads(p.read_text())
    if row['source'] != PILOT_SOURCE:
        raise ValueError('Q pilot source drift')
    ident = json.loads((Path(row['local_root'])/'pilot/identity.json').read_text())
    if (ident['job_id'] != PILOT_JOB or ident['source_sha256'] != PILOT_SOURCE or
            ident['cluster'] != 'galvani' or ident['user'] != 'gfh527' or
            ident['account'] != 'gehler'):
        raise ValueError('Q pilot identity differs')
    return ident


def reserve(row):
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT/'lab/round2_usage.json'
        data = json.loads(path.read_text())
        old = data.setdefault('active_allocations', [])
        same = [x for x in old if x.get('experiment') == EXPERIMENT]
        if any(x['source'] != row['source'] or x['remote_root'] != row['remote_root'] for x in same):
            raise ValueError('another quota development reservation exists')
        item = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'],
            estimated_allocation_gpu_hours=3*(4+35/60)+3*(5/60),
            science_arms=3, scored_seconds_per_arm=14400,
            maximum_new_concurrency=3, pilot_dependency=PILOT_JOB,
            authorization_basis='Sep24 explicit pivot to Q on measured423/425/426',
            jobs=row['jobs'])
        data['active_allocations'] = [x for x in old if x.get('experiment') != EXPERIMENT]+[item]
        save(path, data)


def validate_plan(target, spec, source, parent, smoke):
    spec.validate()
    if (spec.cluster, spec.user, spec.account, spec.partition, spec.qos,
            spec.nodes, spec.tasks, spec.gpus) != (
            'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal', 1, 1, 1):
        raise ValueError('allocation identity differs')
    expected = ('00:05:00', 2, '8G') if smoke else ('04:35:00', 4, '32G')
    if (spec.time_limit, spec.cpus, spec.memory) != expected:
        raise ValueError('resource request differs')
    batch = (target/'job.sbatch').read_bytes()
    if spec.source_sha256 != source or hashlib.sha256(batch).hexdigest() != spec.script_sha256:
        raise ValueError('source/script hash differs')
    if ([s for s in batch.decode().splitlines() if s.startswith('#SBATCH --dependency=')]
            != [f"#SBATCH --dependency=afterok:{parent['job_id']}"] or
            json.loads((target/'prerequisite.json').read_text()) != prior(parent)):
        raise ValueError('dependency differs')


def deploy():
    auth = json.loads((RUN/'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT, science_arms=3, maximum_concurrency=3,
        seconds=14400, topologies=[423, 425, 426], methods=['Q'],
        no_automatic_retry=True, no_heartbeat=True, pilot_job_id=PILOT_JOB,
        ssh_alias='mlcloud-galvani', cluster='galvani', user='gfh527',
        account='gehler', partition='a100-galvani', qos='normal')
    if any(auth.get(k) != v for k, v in expected.items()):
        raise ValueError('frozen development authorization differs')
    pilot = pilot_identity()
    cancel = json.loads((ROOT/'run_data/next-search/pivot-cancellation-20260924.json').read_text())
    if len(cancel['jobs']) != 12 or any('CANCELLED' not in x.get('terminal_accounting','')
                                     for x in cancel['jobs'].values()):
        raise ValueError('superseded jobs not terminally cancelled')
    prep = json.loads((RUN/'preparation.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if json.loads((local/'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('local tests failed')
    validate_preparation(local, prep)
    if not (local/'authorization.json').exists():
        frozen(local/'authorization.json', auth)
    elif json.loads((local/'authorization.json').read_text()) != auth:
        raise ValueError('authorization drift')
    preflight(local)
    runtime = json.loads((ROOT/'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = 'import importlib.metadata as m,json;print(json.dumps({n:m.version(n) for n in '+repr(list(runtime['versions']))+'}))'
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
        name = 'quota-dev-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
        row = dict(name=name, source=source, local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name,
            pilot_job_id=PILOT_JOB, jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    if not (local/'uploaded.json').exists():
        allocations = [f'{kind}-{i}' for kind in ('lane','smoke') for i in range(3)]
        dirs = ['repo']+[f'{a}/{b}' for a in allocations for b in ('control','logs')]
        ssh('set -euo pipefail; umask 077; mkdir -p '+shlex.join([str(remote/d) for d in dirs]))
        for file in ('source.tar.gz', 'manifest.json'):
            send(local/file, remote/file)
        code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path('+repr(str(remote))+');'
              'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
              'm=json.loads((r/"manifest.json").read_text());'
              'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
        ssh(shlex.join(['/usr/bin/python3', '-c', code]))
        frozen(local/'uploaded.json', dict(source=source, remote_root=str(remote)))

    for i in range(3):
        assignment(i)
        smoke_key, lane_key = f'smoke-{i}', f'lane-{i}'
        target = local/smoke_key/'control'
        if target.exists():
            smoke = spec_from(target)
        else:
            smoke = smoke_plan(target, task_id=name+'-'+smoke_key,
                submission_nonce=name+'-'+smoke_key, cluster='galvani', user='gfh527',
                account='gehler', partition='a100-galvani', qos='normal',
                remote_campaign=remote/smoke_key, remote_root=remote/'repo',
                remote_python='/usr/bin/python3', source_sha256=source)
            smoke = dependent_plan(target, smoke, prior(pilot))
        validate_plan(target, smoke, source, pilot, True)
        parent = launch_exact(target.parent, remote, smoke)
        row['jobs'][smoke_key] = parent['job_id']
        save(pointer, row); save(local/'dispatch-progress.json', row); reserve(row)

        target = local/lane_key/'control'
        if target.exists():
            spec = spec_from(target)
        else:
            spec = prepare(target, remote, name+'-'+lane_key, source, python, i)
            spec = dependent_plan(target, spec, prior(parent))
        validate_plan(target, spec, source, parent, False)
        ident = launch_exact(target.parent, remote, spec)
        row['jobs'][lane_key] = ident['job_id']
        save(pointer, row); save(local/'dispatch-progress.json', row); reserve(row)
    if not (local/'dispatched.json').exists():
        frozen(local/'dispatched.json', row)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    deploy()
