"""Bounded read-only receipts for the exact autonomous campaign."""
from datetime import datetime,timezone
import json
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.reset_age.transport import ssh
from .protocol import RUN_DIR


def observe():
    deployment = json.loads((RUN_DIR/'latest.json').read_text())
    if deployment['jobs']!={'smoke_job_id':'2875931','science_job_id':'2875932'}:
        raise ValueError('observation is scoped to exact EXP121 identities')
    code = '''import json,subprocess,hashlib
from pathlib import Path
root=Path(%r); source=%r
assert subprocess.check_output(['id','-un'],text=True).strip()=='gfh527'
for kind,job in [('smoke','2875931'),('science','2875932')]:
 row=json.loads((root/kind/'identity.json').read_text())
 assert row['job_id']==job and row['source_sha256']==source
 assert row['cluster']=='galvani' and row['user']=='gfh527' and row['account']=='gehler'
result={}
for key,args in {
 'queue':['squeue','-h','-j','2875931,2875932','-o','%%i|%%u|%%T|%%R|%%S|%%M'],
 'accounting':['sacct','-X','-n','-P','-j','2875931,2875932',
 '--format=JobIDRaw,User,Account,Cluster,Partition,State,ExitCode,ElapsedRaw,AllocTRES,NodeList,Start,End'],
}.items():result[key]=subprocess.check_output(args,text=True)
paths=['started.json','freshness.json','failure.json','science/summary.json']
paths += ['decisions/%%d.json'%%index for index in range(15)]
paths += ['blocks/%%d/%%s/%%s.json'%%(index,lane,kind) for index in range(15)
 for lane in ['a','b'] for kind in ['scored-start','validated']]
for name in paths:
 path=root/name
 if path.is_file():
  raw=path.read_bytes(); result[name]={'sha256':hashlib.sha256(raw).hexdigest(),'data':json.loads(raw)}
print(json.dumps(result))
''' % (deployment['remote_root'],deployment['source'])
    now = datetime.now(timezone.utc)
    receipt = dict(observed_at=now.isoformat(),deployment=deployment,
                   data=json.loads(ssh('/usr/bin/python3 -c '+shlex.quote(code))))
    path = RUN_DIR/('observation-'+now.strftime('%Y%m%d-%H%M%S')+'.json')
    frozen(path,receipt)
    return path,receipt


if __name__=='__main__':
    path,row = observe()
    print(path)
    print(json.dumps(row['data'],indent=2))
