"""Dispatch the approved four-arm schedule once through held-job controllers."""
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
from .protocol import ROOT, RUN, EXPERIMENT
from .plan import prepare, smoke_plan, smoke_parent


DISPATCH_ORDER = (0, 2, 1, 3)
ESTIMATED_GPU_HOURS = 4 * (4 + 35 / 60) + 4 * 5 / 60


def reserve(row):
    """Track only this schedule; estimates are not cumulative spending limits."""
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT/'lab/round2_usage.json'
        usage = json.loads(path.read_text())
        existing = usage.setdefault('active_allocations', [])
        same = [r for r in existing if r.get('experiment') == EXPERIMENT]
        if same and any(r['source'] != row['source'] or r['remote_root'] != row['remote_root'] for r in same):
            raise ValueError('another landscape schedule already reserved')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'],
            estimated_allocation_gpu_hours=ESTIMATED_GPU_HOURS,
            authorization_basis='User approved this experiment: two algorithms, two topologies each, four 4h arms on two lanes',
            science_arms=4, scored_seconds_per_arm=14400, maximum_new_concurrency=2,
            maximum_combined_concurrency=2,
            concurrency_scope='Two independent lanes, each with two serial full arms',
            jobs=row['jobs'])
        usage['active_allocations'] = [r for r in existing if r.get('experiment') != EXPERIMENT] + [reservation]
        save(path, usage)



def validate_plan(target, spec, source, parent):
    """Reject partially prepared or altered local plans before held submission."""
    spec.validate()
    actual = (spec.cluster, spec.user, spec.account, spec.partition, spec.qos,
              spec.nodes, spec.tasks, spec.gpus)
    if actual != ('galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal', 1, 1, 1):
        raise ValueError('prepared allocation identity differs')
    resource = (spec.time_limit, spec.cpus, spec.memory)
    expected = {'INFRA-SMOKE-001': ('00:05:00', 2, '8G'),
                EXPERIMENT: ('04:35:00', 4, '32G')}
    if resource != expected.get(spec.experiment):
        raise ValueError('prepared allocation resources differ')
    script = (target/'job.sbatch').read_bytes()
    if spec.source_sha256 != source or hashlib.sha256(script).hexdigest() != spec.script_sha256:
        raise ValueError('prepared source or script identity differs')
    directives = [line for line in script.decode().splitlines() if line.startswith('#SBATCH --dependency=')]
    prerequisite = target/'prerequisite.json'
    if parent is None:
        if prerequisite.exists() or directives:
            raise ValueError('unexpected prepared dependency')
    else:
        expected = prior(parent)
        if not prerequisite.exists() or json.loads(prerequisite.read_text()) != expected:
            raise ValueError('missing or altered prepared prerequisite')
        if directives != [f"#SBATCH --dependency=afterok:{parent['job_id']}"]:
            raise ValueError('prepared script dependency differs')


def authorized():
    row = json.loads((RUN/'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT, science_arms=4, topologies=[423, 424],
        seconds=14400, maximum_concurrency=2, ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
        qos='normal', no_automatic_expansion=True, no_heartbeat=True)
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('exact landscape authorization differs')
    return row


def validate_preparation(local, prep):
    from lab.probe_allocation.identity import digest_manifest
    if json.loads((local/'preparation.json').read_text()) != prep:
        raise ValueError('preparation pointer differs from frozen receipt')
    manifest = json.loads((local/'manifest.json').read_text())
    if digest_manifest(manifest) != prep['source']:
        raise ValueError('source manifest fingerprint differs')
    if hashlib.sha256((local/'source.tar.gz').read_bytes()).hexdigest() != prep['archive_sha256']:
        raise ValueError('source archive fingerprint differs')
    for name, digest in manifest.items():
        path = Path(name)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError('manifest path outside source tree')
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError('source drift after validation')


def deploy():
    authorization = authorized()
    prep = json.loads((RUN/'preparation.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if json.loads((local/'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('prelaunch tests failed')
    validate_preparation(local, prep)
    if not (local/'authorization.json').exists():
        frozen(local/'authorization.json', authorization)
    elif json.loads((local/'authorization.json').read_text()) != authorization:
        raise ValueError('authorization changed after preparation')
    preflight(local)
    runtime = json.loads((ROOT/'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = 'import importlib.metadata as m,json;print(json.dumps({n:m.version(n) for n in ' + repr(list(runtime['versions'])) + '}))'
    versions = json.loads(ssh(shlex.join([python, '-c', code])))
    if versions != runtime['versions']:
        raise ValueError('runtime version drift')
    if not (local/'runtime-versions.json').exists():
        frozen(local/'runtime-versions.json', versions)
    pointer = RUN/'deployment.json'
    if pointer.exists():
        row = json.loads(pointer.read_text())
        if row['source'] != source or row['local_root'] != str(local):
            raise ValueError('another deployment reserved')
    else:
        name = 'landscape-search-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
        row = dict(name=name, source=source, local_root=str(local),
                   remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/' + name, jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    if not (local/'uploaded.json').exists():
        allocations = [f'{kind}-{i}' for kind in ('lane', 'smoke') for i in range(4)]
        dirs = ['repo'] + [f'{a}/{b}' for a in allocations for b in ('control', 'logs')]
        ssh('set -euo pipefail; umask 077; mkdir -p ' + shlex.join([str(remote/d) for d in dirs]))
        for file in ('source.tar.gz', 'manifest.json'):
            send(local/file, remote/file)
        code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path(' + repr(str(remote)) + ');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
        ssh(shlex.join(['/usr/bin/python3', '-c', code]))
        frozen(local/'uploaded.json', dict(source=source, remote_root=str(remote)))

    def record(key, identity):
        row['jobs'][key] = identity['job_id']
        save(pointer, row)
        save(local/'dispatch-progress.json', row)
        reserve(row)

    dispatched = {}
    for index in DISPATCH_ORDER:
        parent = smoke_parent(index, dispatched)
        target = local/f'smoke-{index}/control'
        if target.exists():
            smoke = spec_from(target)
        else:
            smoke = smoke_plan(target, task_id=name+f'-smoke-{index}', submission_nonce=name+f'-smoke-{index}',
                cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
                remote_campaign=remote/f'smoke-{index}', remote_root=remote/'repo',
                remote_python='/usr/bin/python3', source_sha256=source)
            if parent is not None:
                smoke = dependent_plan(target, smoke, prior(parent))
        validate_plan(target, smoke, source, parent)
        identity = launch_exact(target.parent, remote, smoke)
        record(f'smoke-{index}', identity)
        target = local/f'lane-{index}/control'
        if target.exists():
            spec = spec_from(target)
        else:
            spec = prepare(target, remote, name+f'-lane-{index}', source, python, index)
            spec = dependent_plan(target, spec, prior(identity))
        validate_plan(target, spec, source, identity)
        identity = launch_exact(target.parent, remote, spec)
        record(f'lane-{index}', identity)
        dispatched[index] = identity
    if not (local/'dispatched.json').exists():
        frozen(local/'dispatched.json', row)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    deploy()
