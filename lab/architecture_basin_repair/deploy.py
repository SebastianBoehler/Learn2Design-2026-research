"""Future BASIN423 replacement; no original cancellation or mutation is performed."""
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
from .protocol import ROOT, RUN, EXPERIMENT, ORIGINAL_SOURCE, ORIGINAL_JOBS, ESTIMATED_GPU_HOURS
from lab.architecture_search.deploy import validate_plan
from .plan import prepare, smoke_plan, smoke_parent


def predecessor(local):
    receipt = json.loads((ROOT/'run_data/architecture-search/deployment.json').read_text())
    if receipt['source'] != ORIGINAL_SOURCE or any(receipt['jobs'].get(k) != v for k, v in ORIGINAL_JOBS.items()):
        raise ValueError('original BASIN receipt identity differs')
    root = receipt['remote_root']
    if not root.startswith('/mnt/lustre/work/gehler/gfh527/learn2design/') or '..' in Path(root).parts:
        raise ValueError('unexpected original storage root')
    code = """import json,hashlib,subprocess
from pathlib import Path
r=Path(ROOT);records={}
for name,job in JOBS.items():
 p=r/name;i=json.loads((p/'identity.json').read_text())
 assert i['job_id']==job and i['source_sha256']==SOURCE
 assert i['cluster']=='galvani' and i['user']=='gfh527' and i['account']=='gehler'
 assert hashlib.sha256((p/'control/job.sbatch').read_bytes()).hexdigest()==i['script_sha256']
 records[name]=dict(identity=i)
assert not (r/'arms/3/scored-start.json').exists(), 'original BASIN423 has scored'
raw=subprocess.check_output(['sacct','-X','-j',','.join(JOBS.values()),'-n','-P','-o','JobID,Cluster,User,Account,JobName%90,State,ExitCode,ElapsedRaw,AllocTRES'],text=True)
print(json.dumps(dict(records=records,accounting=raw)))
""".replace('ROOT', repr(root)).replace('JOBS', repr(ORIGINAL_JOBS)).replace('SOURCE', repr(ORIGINAL_SOURCE))
    value = json.loads(ssh('python3 -c ' + shlex.quote(code)))
    rows = [line.split('|') for line in value['accounting'].splitlines() if line.strip()]
    if len(rows) != len(ORIGINAL_JOBS) or {r[0] for r in rows} != set(ORIGINAL_JOBS.values()):
        raise ValueError('original BASIN accounting missing or ambiguous')
    by_job = {row[0]: row for row in rows}
    for name, job in ORIGINAL_JOBS.items():
        row, identity = by_job[job], value['records'][name]['identity']
        expected = [job] + [identity[k] for k in ('cluster', 'user', 'account', 'job_name')]
        if row[:5] != expected:
            raise ValueError('original accounting owner differs')
        state = row[5].split()[0].rstrip('+')
        if name == 'lane-2':
            if state not in ('RUNNING', 'COMPLETED') or (state == 'COMPLETED' and row[6] != '0:0'):
                raise ValueError('original BASIN424 is not running or completed successfully')
            tres = dict(item.split('=', 1) for item in row[8].split(','))
            if tres.get('gres/gpu') != '1':
                raise ValueError('original BASIN424 allocation differs')
        elif state != 'CANCELLED' or int(row[7]) != 0:
            raise ValueError('old pending BASIN423 jobs must first be cancelled without running')
    value['observed_at'] = datetime.now(timezone.utc).isoformat()
    value['remote_root'] = root
    if not (local/'original-basin-state.json').exists():
        frozen(local/'original-basin-state.json', value)
    return value['records']['lane-2']['identity']


def reserve(row):
    """Track only this schedule; estimates are not cumulative spending limits."""
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT/'lab/round2_usage.json'
        usage = json.loads(path.read_text())
        existing = usage.setdefault('active_allocations', [])
        same = [r for r in existing if r.get('experiment') == EXPERIMENT]
        if same and any(r['source'] != row['source'] or r['remote_root'] != row['remote_root'] for r in same):
            raise ValueError('another architecture schedule already reserved')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'],
            estimated_allocation_gpu_hours=ESTIMATED_GPU_HOURS,
            authorization_basis='User approval required for cancelling and replacing only the pending BASIN423 arm',
            science_arms=1, scored_seconds_per_arm=14400, maximum_new_concurrency=1,
            maximum_combined_concurrency=2,
            concurrency_scope="Replacement follows original BASIN424; QN repair lane remains unchanged",
            predecessor_source=ORIGINAL_SOURCE, predecessor_jobs=ORIGINAL_JOBS,
            jobs=row['jobs'])
        usage['active_allocations'] = [r for r in existing if r.get('experiment') != EXPERIMENT] + [reservation]
        save(path, usage)



def deploy():
    prep = json.loads((RUN/'preparation.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if json.loads((local/'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('prelaunch tests failed')
    manifest = json.loads((local/'manifest.json').read_text())
    if any(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest for name, digest in manifest.items()):
        raise ValueError('source drift after validation')
    preflight(local)
    previous = predecessor(local)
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
        name = 'architecture-basin-repair-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
        row = dict(name=name, source=source, local_root=str(local),
                   remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/' + name, jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    if not (local/'uploaded.json').exists():
        allocations = [f'{kind}-{i}' for kind in ('lane', 'smoke') for i in (3,)]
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

    for index in (3,):
        parent = smoke_parent(index, previous)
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
    if not (local/'dispatched.json').exists():
        frozen(local/'dispatched.json', row)
    print(json.dumps(row, indent=2))


if __name__ == '__main__':
    deploy()
