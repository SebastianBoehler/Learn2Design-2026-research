"""Exact predecessor identities, terminal spend and remaining hard allocations."""
import fcntl
import json
from pathlib import Path
import shlex
from lab.reset_age.transport import ssh
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from .protocol import ROOT,EXPERIMENT,RESERVATION_HOURS


def predecessors(local):
    receipts=[json.loads((ROOT/f'run_data/{name}/deployment.json').read_text())
              for name in ('proposal-followup','fixed-replication')]
    code='''import json,hashlib,subprocess
from pathlib import Path
out=[]
for receipt in RECEIPTS:
 r=Path(receipt['remote_root']);identities={};caps={}
 for name,job in receipt['jobs'].items():
  p=r/name;i=json.loads((p/'identity.json').read_text())
  assert i['job_id']==job and i['source_sha256']==receipt['source'] and i['cluster']=='galvani' and i['user']=='gfh527' and i['account']=='gehler'
  assert hashlib.sha256((p/'control/job.sbatch').read_bytes()).hexdigest()==i['script_sha256']
  identities[name]=i
  caps[name]=json.loads((p/'control/spec.json').read_text())['time_limit']
 raw=subprocess.check_output(['sacct','-X','-j',','.join(receipt['jobs'].values()),'-n','-P','-o','JobID,Cluster,User,Account,JobName%90,State,ExitCode,ElapsedRaw,AllocTRES'],text=True)
 out.append(dict(receipt=receipt,identities=identities,caps=caps,accounting=raw))
print(json.dumps(out))
'''.replace('RECEIPTS',repr(receipts))
    values=json.loads(ssh('python3 -c '+shlex.quote(code)))
    for value in values:
        receipt=value['receipt'];rows={r.split('|')[0]:r.split('|') for r in value['accounting'].splitlines() if r.strip()}
        if set(rows)!=set(receipt['jobs'].values()):raise ValueError('incomplete exact accounting')
        seconds=0
        for name,job in receipt['jobs'].items():
            r=rows[job];i=value['identities'][name]
            if r[1:5]!=[i[k] for k in ('cluster','user','account','job_name')]:raise ValueError('scheduler identity differs')
            tres=dict(x.split('=',1) for x in r[8].split(','))
            if tres.get('gres/gpu')!='1':raise ValueError('GPU allocation differs')
            if r[5]=='COMPLETED' and r[6]=='0:0':seconds+=int(r[7])
            elif r[5] in ('RUNNING','PENDING'):
                h,m,s=map(int,value['caps'][name].split(':'));seconds+=h*3600+m*60+s
            else:raise ValueError('unexpected predecessor state '+str(r))
        value['bounded_gpu_hours']=seconds/3600
    if sum(v['bounded_gpu_hours'] for v in values)+RESERVATION_HOURS>47:raise ValueError('authorized cap exceeded')
    frozen(local/'predecessor-budget.json',values)
    return values


def reserve(row,budget):
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        path=ROOT/'lab/round2_usage.json';usage=json.loads(path.read_text());active=usage.setdefault('active_allocations',[])
        for value in budget:
            receipt=value['receipt'];matched=[r for r in active if r.get('source')==receipt['source']]
            if len(matched)!=1 or matched[0]['remote_root']!=receipt['remote_root']:raise ValueError('predecessor reservation differs')
            old=matched[0];old.setdefault('original_allocation_limit_gpu_hours',old['allocation_limit_gpu_hours'])
            old['allocation_limit_gpu_hours']=value['bounded_gpu_hours']
            old['shared_authorized_limit_gpu_hours']=47
            old['reservation_revision_evidence']=str(Path(row['local_root'])/'predecessor-budget.json')
        same=[r for r in active if r.get('experiment')==EXPERIMENT]
        if any(r['source']!=row['source'] or r['remote_root']!=row['remote_root'] for r in same):raise ValueError('another single-arm campaign reserved')
        reservation=dict(experiment=EXPERIMENT,provider='MLCloud-Galvani',source=row['source'],remote_root=row['remote_root'],
            allocation_limit_gpu_hours=RESERVATION_HOURS,shared_authorized_limit_gpu_hours=47,
            maximum_combined_concurrency=3,jobs=row['jobs'],authorization='September22: one extra U420 four-hour run; combined cap47')
        usage['active_allocations']=[r for r in active if r.get('experiment')!=EXPERIMENT]+[reservation]
        save(path,usage)
