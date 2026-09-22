"""Dispatch two separately frozen QN repairs without changing original jobs."""
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex
import re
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
        raise ValueError('original QN receipt identity differs')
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
 q=p/'control/prerequisite.json'
 control=subprocess.run(['scontrol','show','job',job,'-o'],capture_output=True,text=True)
 records[name]=dict(identity=i,prerequisite=json.loads(q.read_text()) if q.exists() else None,control=control.stdout)
raw=subprocess.check_output(['sacct','-X','-j',','.join(JOBS.values()),'-n','-P','-o','JobID,Cluster,User,Account,JobName%90,State,ExitCode,ElapsedRaw,AllocTRES'],text=True)
print(json.dumps(dict(records=records,accounting=raw)))
""".replace('ROOT', repr(root)).replace('JOBS', repr(ORIGINAL_JOBS)).replace('SOURCE', repr(ORIGINAL_SOURCE))
    value = json.loads(ssh('python3 -c ' + shlex.quote(code)))
    rows = {parts[0]: parts for parts in (line.split('|') for line in value['accounting'].splitlines() if line.strip())}
    if set(rows) != set(ORIGINAL_JOBS.values()):
        raise ValueError('original QN accounting missing or ambiguous')
    failed = {'FAILED', 'CANCELLED', 'TIMEOUT', 'OUT_OF_MEMORY', 'NODE_FAIL', 'BOOT_FAIL', 'DEADLINE'}
    for name, job in ORIGINAL_JOBS.items():
        row, record = rows[job], value['records'][name]
        identity = record['identity']
        expected = [job] + [identity[k] for k in ('cluster', 'user', 'account', 'job_name')]
        if row[:5] != expected:
            raise ValueError('original accounting owner differs')
        state = row[5].split()[0].rstrip('+')
        if name == 'lane-0':
            if state not in failed:
                raise ValueError('original QN423 is not terminal failure')
        elif state == 'PENDING':
            parent_name = 'lane-0' if name == 'smoke-1' else 'smoke-1'
            parent = value['records'][parent_name]['identity']
            if record['prerequisite'] != prior(parent):
                raise ValueError('original blocked prerequisite differs')
            matches = re.findall(r'(?:^|\s)Dependency=(\S+)', record['control'])
            expected_dependency = 'afterok:' + parent['job_id']
            if len(matches) != 1 or re.fullmatch(re.escape(expected_dependency)+r'(?:\([^)]*\))?', matches[0]) is None:
                raise ValueError('original pending job is not blocked by failed chain')
            if int(row[7]) != 0:
                raise ValueError('original pending dependent has already run')
        elif state not in failed:
            raise ValueError('original dependent QN may be active or scored')
    value['observed_at'] = datetime.now(timezone.utc).isoformat()
    value['remote_root'] = root
    if not (local/'original-qn-state.json').exists():
        frozen(local/'original-qn-state.json', value)
    return value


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
            authorization_basis='Separately frozen QN repair of the approved two-topology architecture schedule',
            science_arms=2, scored_seconds_per_arm=14400, maximum_new_concurrency=1,
            maximum_combined_concurrency=3,
            concurrency_scope="One new QN lane alongside unchanged BASIN lane and authorized temporary U420 overlap",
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
    predecessor(local)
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
        name = 'architecture-repair-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
        row = dict(name=name, source=source, local_root=str(local),
                   remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/' + name, jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    if not (local/'uploaded.json').exists():
        allocations = [f'{kind}-{i}' for kind in ('lane', 'smoke') for i in range(2)]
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
    for index in range(2):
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
