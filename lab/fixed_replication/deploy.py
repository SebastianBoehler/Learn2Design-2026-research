"""Submit one bounded successor graph; preserve all predecessor jobs and results."""
from datetime import datetime,timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.reset_age.transport import ssh,send,dependent_plan
from lab.public_panel.deploy import preflight
from lab.proposal_followup.deploy import spec_from,launch_exact,prior
from .protocol import (ROOT,RUN,EXPERIMENT,RESERVATION_HOURS,PREDECESSOR_JOB,
                       PREDECESSOR_SOURCE,PREDECESSOR_ROOT,enough_time)
from .plan import prepare,smoke_plan


def predecessor(local):
    receipt=json.loads((ROOT/'run_data/proposal-followup/deployment.json').read_text())
    assert receipt['source']==PREDECESSOR_SOURCE and receipt['remote_root']==PREDECESSOR_ROOT
    assert receipt['jobs']['lane-4']==PREDECESSOR_JOB
    code='''import json,hashlib,subprocess
from pathlib import Path
r=Path(ROOT);jobs=JOBS;identities={}
for name,job in jobs.items():
 p=r/name;i=json.loads((p/'identity.json').read_text())
 assert i['job_id']==job and i['source_sha256']==SOURCE and i['cluster']=='galvani' and i['user']=='gfh527' and i['account']=='gehler'
 assert hashlib.sha256((p/'control/job.sbatch').read_bytes()).hexdigest()==i['script_sha256']
 identities[name]=i
raw=subprocess.check_output(['sacct','-X','-j',','.join(jobs.values()),'-n','-P','-o','JobID,Cluster,User,Account,JobName%90,State,ExitCode,ElapsedRaw,AllocTRES'],text=True)
print(json.dumps(dict(identities=identities,accounting=raw)))
'''.replace('ROOT',repr(PREDECESSOR_ROOT)).replace('SOURCE',repr(PREDECESSOR_SOURCE)).replace('JOBS',repr(receipt['jobs']))
    value=json.loads(ssh('python3 -c '+shlex.quote(code)))
    rows={r.split('|')[0]:r.split('|') for r in value['accounting'].splitlines() if r.strip()}
    assert set(rows)==set(receipt['jobs'].values())
    elapsed=0
    for name,job in receipt['jobs'].items():
        r=rows[job];i=value['identities'][name]
        assert r[1:5]==[i[k] for k in ('cluster','user','account','job_name')]
        tres=dict(x.split('=',1) for x in r[8].split(','))
        assert tres['gres/gpu']=='1'
        if job==PREDECESSOR_JOB:
            assert r[5] in ('RUNNING','COMPLETED')
            if r[5]=='COMPLETED':assert r[6]=='0:0'
            elapsed+=30900 if r[5]=='RUNNING' else int(r[7])
        else:
            assert r[5]=='COMPLETED' and r[6]=='0:0'
            elapsed+=int(r[7])
    value['bounded_gpu_hours']=elapsed/3600
    assert value['bounded_gpu_hours']+RESERVATION_HOURS<=44
    if not (local/'predecessor-budget.json').exists():frozen(local/'predecessor-budget.json',value)
    return value


def reserve(row,budget):
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        path=ROOT/'lab/round2_usage.json';usage=json.loads(path.read_text())
        existing=usage.setdefault('active_allocations',[])
        predecessor_rows=[r for r in existing if r.get('source')==PREDECESSOR_SOURCE]
        if len(predecessor_rows)!=1:raise ValueError('predecessor reservation differs')
        old=predecessor_rows[0]
        if old['remote_root']!=PREDECESSOR_ROOT:raise ValueError('reservation root differs')
        old.setdefault('original_allocation_limit_gpu_hours',old['allocation_limit_gpu_hours'])
        old['allocation_limit_gpu_hours']=budget['bounded_gpu_hours']
        old['authorized_limit_gpu_hours']=44
        old['shared_authorization']='September21 overnight44GPU-hours including FIXED-REPLICATION-002'
        old['reservation_revision_evidence']=str(Path(row['local_root'])/'predecessor-budget.json')
        same=[r for r in existing if r.get('experiment')==EXPERIMENT]
        if same and any(r['source']!=row['source'] or r['remote_root']!=row['remote_root'] for r in same):
            raise ValueError('another successor already reserved')
        reservation=dict(experiment=EXPERIMENT,provider='MLCloud-Galvani',source=row['source'],
            remote_root=row['remote_root'],allocation_limit_gpu_hours=RESERVATION_HOURS,
            shared_authorized_limit_gpu_hours=44,predecessor_source=PREDECESSOR_SOURCE,
            maximum_combined_concurrency=2,jobs=row['jobs'])
        usage['active_allocations']=[r for r in existing if r.get('experiment')!=EXPERIMENT]+[reservation]
        save(path,usage)


def deploy():
    if not enough_time(3):raise ValueError('too late for complete second-lane schedule')
    prep=json.loads((RUN/'preparation.json').read_text());local=Path(prep['local_root']);source=prep['source']
    if json.loads((local/'tests.json').read_text())['exit_code']!=0:raise ValueError('tests failed')
    manifest=json.loads((local/'manifest.json').read_text())
    if any(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h for n,h in manifest.items()):raise ValueError('source drift')
    preflight(local);budget=predecessor(local)
    runtime=json.loads((ROOT/'lab/correlated_proposals/runtime.json').read_text());python=runtime['python']
    code='import importlib.metadata as m,json;print(json.dumps({n:m.version(n) for n in '+repr(list(runtime['versions']))+'}))'
    versions=json.loads(ssh(shlex.join([python,'-c',code])))
    if versions!=runtime['versions']:raise ValueError('runtime version drift')
    if not (local/'runtime-versions.json').exists():frozen(local/'runtime-versions.json',versions)
    pointer=RUN/'deployment.json'
    if pointer.exists():
        row=json.loads(pointer.read_text())
        if row['source']!=source or row['local_root']!=str(local):raise ValueError('another deployment reserved')
    else:
        name='fixed-replication-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
        row=dict(name=name,source=source,local_root=str(local),remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name,jobs={})
        frozen(pointer,row)
    reserve(row,budget);remote=Path(row['remote_root']);name=row['name']
    if not (local/'uploaded.json').exists():
        dirs=['repo']+[f'{a}/{b}' for a in [f'lane-{i}' for i in range(3)]+[f'smoke-{i}' for i in range(3)] for b in ('control','logs')]
        ssh('set -euo pipefail; umask 077; mkdir -p '+shlex.join([str(remote/d) for d in dirs]))
        for file in ('source.tar.gz','manifest.json'):send(local/file,remote/file)
        code=('import tarfile,json,hashlib;from pathlib import Path;r=Path('+repr(str(remote))+');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
        ssh(shlex.join(['/usr/bin/python3','-c',code]))
        frozen(local/'uploaded.json',dict(source=source,remote_root=str(remote)))

    def record(key,identity):
        row['jobs'][key]=identity['job_id'];save(pointer,row);save(local/'dispatch-progress.json',row);reserve(row,budget)

    parents={1:budget['identities']['lane-4']}
    for lane in range(3):
        target=local/f'smoke-{lane}/control'
        if target.exists():smoke=spec_from(target)
        else:
            smoke=smoke_plan(target,task_id=name+f'-smoke-{lane}',submission_nonce=name+f'-smoke-{lane}',
                cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
                remote_campaign=remote/f'smoke-{lane}',remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256=source)
            if lane:smoke=dependent_plan(target,smoke,prior(parents[lane]))
        ident=launch_exact(target.parent,remote,smoke);record(f'smoke-{lane}',ident)
        target=local/f'lane-{lane}/control'
        if target.exists():spec=spec_from(target)
        else:
            spec=prepare(target,remote,name+f'-lane-{lane}',source,python,lane)
            spec=dependent_plan(target,spec,prior(ident))
        ident=launch_exact(target.parent,remote,spec);record(f'lane-{lane}',ident)
        if lane==0:parents[2]=ident
    if not (local/'dispatched.json').exists():frozen(local/'dispatched.json',row)
    print(json.dumps(row,indent=2))


if __name__=='__main__':deploy()
