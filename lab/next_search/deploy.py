"""Submit three durable paired lanes through exact held-job controllers."""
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


def reserve(row):
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT/'lab/round2_usage.json'
        usage = json.loads(path.read_text())
        existing = usage.setdefault('active_allocations', [])
        same = [r for r in existing if r.get('experiment') == EXPERIMENT]
        if any(r['source'] != row['source'] or r['remote_root'] != row['remote_root'] for r in same):
            raise ValueError('different next-search reservation exists')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'],
            estimated_allocation_gpu_hours=6*(4+35/60)+.6+7*(5/60),
            science_arms=6, scored_seconds_per_arm=14400, pilots=1,
            pilot_scored_seconds=1200, maximum_new_concurrency=3,
            authorization_basis='Sep24 request for three lanes over 8-12h; frozen Q/S/U on untouched427/428',
            jobs=row['jobs'])
        usage['active_allocations'] = [r for r in existing if r.get('experiment') != EXPERIMENT]+[reservation]
        save(path, usage)


def validate_plan(target, spec, source, parent):
    spec.validate()
    if (spec.cluster, spec.user, spec.account, spec.partition, spec.qos,
            spec.nodes, spec.tasks, spec.gpus) != (
            'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal', 1, 1, 1):
        raise ValueError('allocation identity differs')
    expected = {'INFRA-SMOKE-001': ('00:05:00', 2, '8G'),
                EXPERIMENT: ('04:35:00', 4, '32G'),
                EXPERIMENT+'-PILOT': ('00:35:00', 4, '32G')}
    if (spec.time_limit, spec.cpus, spec.memory) != expected.get(spec.experiment):
        raise ValueError('resource request differs')
    batch = (target/'job.sbatch').read_bytes()
    if spec.source_sha256 != source or hashlib.sha256(batch).hexdigest() != spec.script_sha256:
        raise ValueError('source/script hash differs')
    deps = [s for s in batch.decode().splitlines() if s.startswith('#SBATCH --dependency=')]
    if parent is None:
        if deps or (target/'prerequisite.json').exists():
            raise ValueError('unexpected dependency')
    elif (deps != [f"#SBATCH --dependency=afterok:{parent['job_id']}"] or
          json.loads((target/'prerequisite.json').read_text()) != prior(parent)):
        raise ValueError('dependency differs')


def deploy():
    auth = json.loads((RUN/'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT, science_arms=6, maximum_concurrency=3,
        seconds=14400, pilot_seconds=1200, pilots=1,
        topologies=[427, 428], methods=['Q','S','U'], no_automatic_retry=True,
        no_heartbeat=True, ssh_alias='mlcloud-galvani', cluster='galvani',
        user='gfh527', account='gehler', partition='a100-galvani', qos='normal')
    if any(auth.get(k) != v for k, v in expected.items()):
        raise ValueError('frozen authorization differs')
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
        name = 'next-search-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
        row = dict(name=name, source=source, local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name, jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    if not (local/'uploaded.json').exists():
        allocations = ['pilot','pilot-smoke']+[f'{kind}-{i}' for kind in ('lane','smoke') for i in range(6)]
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

    def submit(kind, index=None, parent=None):
        key = 'pilot' if kind == 'pilot' else 'pilot-smoke' if kind == 'pilot-smoke' else f'{kind}-{index}'
        target = local/key/'control'
        if target.exists():
            spec = spec_from(target)
        elif kind in ('smoke', 'pilot-smoke'):
            spec = smoke_plan(target, task_id=name+'-'+key, submission_nonce=name+'-'+key,
                cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
                qos='normal', remote_campaign=remote/key, remote_root=remote/'repo',
                remote_python='/usr/bin/python3', source_sha256=source)
            if parent is not None:
                spec = dependent_plan(target, spec, prior(parent))
        else:
            spec = prepare(target, remote, name+'-'+key, source, python, index=index,
                           pilot=kind=='pilot')
            spec = dependent_plan(target, spec, prior(parent))
        validate_plan(target, spec, source, parent)
        ident = launch_exact(target.parent, remote, spec)
        row['jobs'][key] = ident['job_id']
        save(pointer, row)
        save(local/'dispatch-progress.json', row)
        reserve(row)
        return ident

    pilot_smoke = submit('pilot-smoke')
    pilot = submit('pilot', parent=pilot_smoke)
    parents = {lane: pilot for lane in range(3)}
    for i in range(6):
        assignment(i)
        lane = i%3
        smoke = submit('smoke', i, parents[lane])
        parents[lane] = submit('lane', i, smoke)
    if not (local/'dispatched.json').exists():
        frozen(local/'dispatched.json', row)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    deploy()
