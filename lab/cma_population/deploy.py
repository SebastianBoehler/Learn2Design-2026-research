"""One frozen six-lane wave and two conditional lanes; reconcile, never relaunch."""
from datetime import datetime,timezone
import fcntl
import os
import signal
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.reset_age.transport import ssh,send,dispatch,dependent_plan
from lab.public_panel.deploy import preflight
from .protocol import ROOT,RUN,EXPERIMENT
from .plan import prepare as plan


def closure():
    repair=json.loads((ROOT/'run_data/cma-population/terminal-20260921/closure.json').read_text())
    if (repair['source']!='607d6909e9ff5eb1f8e54963e6a41f2963ca482eceaa080dc9d06228c3cc8de2'
            or repair['status']!='failed-wrapper-contract-verified-followups-skipped'
            or repair['allocated_gpu_hours']+45+25/60>48):
        raise ValueError('original failure unclosed or repair exceeds shared authorization')
    for folder in ('stalled-chains','stalled-chains-overnight'):
        path=ROOT/'run_data'/folder/'terminal-20260921/local-verification.json'
        row=json.loads(path.read_text())
        if not row['files_verified'] or not all(r['survivor_reset_invariants'] for r in row['arms']):
            raise ValueError('predecessor raw verification incomplete')
        for arm in row['arms']:
            # Verified receipt is bound to the exact retained arm result bytes.
            matches=[p for p in (path.parent/'arms').glob('*/result.json')
                     if hashlib.sha256(p.read_bytes()).hexdigest()==arm['result_sha256']]
            if len(matches)!=1:raise ValueError('verified predecessor result changed')


def reserve(row):
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        path=ROOT/'lab/round2_usage.json';usage=json.loads(path.read_text())
        existing=usage.setdefault('active_allocations',[])
        same=[r for r in existing if r.get('experiment')==EXPERIMENT]
        reservation=dict(experiment=EXPERIMENT,provider='MLCloud-Galvani',
            source=row['source'],remote_root=row['remote_root'],allocation_limit_gpu_hours=45+25/60,
            authorized_limit_gpu_hours=48,initial_concurrency=6,followup_concurrency=2,jobs=row['jobs'])
        if same and any(r['source']!=row['source'] or r['remote_root']!=row['remote_root'] for r in same):
            raise ValueError('different population campaign already reserved')
        usage['active_allocations']=[r for r in existing if r.get('experiment')!=EXPERIMENT]+[reservation]
        save(path,usage)


def spec_from(local):
    from lab.campaigns.slurm_spec import SlurmJobSpec
    return SlurmJobSpec.from_dict(json.loads((local/'spec.json').read_text()))


def launch_exact(local,remote,spec):
    if (local/'identity.json').exists():
        row=json.loads((local/'identity.json').read_text())
    elif (local/'remote-task.json').exists():
        # A transport reset is not evidence that submission did not happen.
        raw=ssh('cat '+shlex.quote(str(spec.campaign_dir/'identity.json')))
        row=json.loads(raw)
        frozen(local/'identity.json',row)
        frozen(local/'identity-hash.json',dict(sha256=hashlib.sha256(raw).hexdigest()))
    else:row=dispatch(local,remote,spec)
    if any(row[k]!=getattr(spec,k) for k in ('source_sha256','script_sha256','cluster','user','account','job_name')):
        raise ValueError('existing allocation identity differs')
    # Observation is centralized in the heartbeat; the remote controller is detached.
    pid=json.loads((local/'dispatch.json').read_text())['local_observer_pid']
    process=subprocess.run(['ps','-p',str(pid),'-o','command='],capture_output=True,text=True)
    if process.returncode==0 and 'lab.reset_age.observer' in process.stdout and str(local) in process.stdout:
        os.kill(pid,signal.SIGTERM)
    return row


def prior(identity):
    return dict(kind='afterok',**{k:identity[k] for k in ('job_id','cluster','user','account','job_name')})


def deploy():
    closure()
    prep=json.loads((RUN/'preparation.json').read_text());local=Path(prep['local_root']);source=prep['source']
    if json.loads((local/'tests.json').read_text())['exit_code']!=0:raise ValueError('failed prelaunch tests')
    manifest=json.loads((local/'manifest.json').read_text())
    if any(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h for n,h in manifest.items()):
        raise ValueError('source drift after validation')
    preflight(local)
    runtime=json.loads((ROOT/'lab/correlated_proposals/runtime.json').read_text());python=runtime['python']
    code='import importlib.metadata as m,json; print(json.dumps({n:m.version(n) for n in '+repr(list(runtime['versions']))+'}))'
    versions=json.loads(ssh(shlex.join([python,'-c',code])))
    if versions!=runtime['versions']:raise ValueError('runtime version drift')
    if not (local/'runtime-versions.json').exists():frozen(local/'runtime-versions.json',versions)
    pointer=RUN/'deployment.json'
    if pointer.exists():
        row=json.loads(pointer.read_text())
        if row['source']!=source or row['local_root']!=str(local):raise ValueError('another deployment reserved')
    else:
        name='cma-population-repair-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
        row=dict(name=name,source=source,local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name,jobs={})
        frozen(pointer,row)
    reserve(row);remote=Path(row['remote_root']);name=row['name']
    if not (local/'uploaded.json').exists():
        dirs=['repo']+[f'{a}/{b}' for a in ['batch-gate']+[f'lane-{i}' for i in range(8)]+[f'smoke-{i}' for i in range(8)] for b in ('control','logs')]
        ssh('set -euo pipefail; umask 077; mkdir -p '+shlex.join([str(remote/d) for d in dirs]))
        for file in ('source.tar.gz','manifest.json'):send(local/file,remote/file)
        code=('import tarfile,json,hashlib; from pathlib import Path; r=Path('+repr(str(remote))+'); '
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data"); '
            'm=json.loads((r/"manifest.json").read_text()); '
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
        ssh(shlex.join(['/usr/bin/python3','-c',code]))
        frozen(local/'uploaded.json',dict(source=source,remote_root=str(remote)))

    def record(key,identity):
        row['jobs'][key]=identity['job_id'];save(pointer,row);save(local/'dispatch-progress.json',row);reserve(row)

    gate_identity=None
    for lane in range(8):
        if lane==6:
            batch=dict(source=source,jobs=[row['jobs'][f'lane-{i}'] for i in range(6)])
            if not (local/'batch-jobs.json').exists():frozen(local/'batch-jobs.json',batch)
            send(local/'batch-jobs.json',remote/'batch-jobs.json')
            target=local/'batch-gate/control'
            spec=spec_from(target) if target.exists() else plan(target,remote,name+'-batch-gate',source,python,parents=batch['jobs'])
            gate_identity=launch_exact(target.parent,remote,spec);record('batch-gate',gate_identity)
        target=local/f'smoke-{lane}/control'
        if target.exists():smoke=spec_from(target)
        else:
            smoke=prepare_smoke_plan(target,task_id=name+f'-smoke-{lane}',submission_nonce=name+f'-smoke-{lane}',
                cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
                remote_campaign=remote/f'smoke-{lane}',remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256=source)
            if lane>=6:smoke=dependent_plan(target,smoke,prior(gate_identity))
        ident=launch_exact(target.parent,remote,smoke);record(f'smoke-{lane}',ident)
        target=local/f'lane-{lane}/control'
        if target.exists():spec=spec_from(target)
        else:
            spec=plan(target,remote,name+f'-lane-{lane}',source,python,lane=lane)
            spec=dependent_plan(target,spec,prior(ident))
        ident=launch_exact(target.parent,remote,spec);record(f'lane-{lane}',ident)
    if not (local/'dispatched.json').exists():frozen(local/'dispatched.json',row)
    print(json.dumps(row,indent=2))


if __name__=='__main__':deploy()
