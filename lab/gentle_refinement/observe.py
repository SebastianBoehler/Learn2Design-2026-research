"""Local-only observer, added after freeze; never sync into the deployed root."""
from datetime import datetime,timezone
import json
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.reset_age.transport import ssh
from .protocol import RUN_DIR


def observe():
    deployment = json.loads((RUN_DIR/'latest.json').read_text())
    if deployment['jobs']!={'smoke_job_id':'2889067','science_job_id':'2889068'}:
        raise ValueError('observer requires exact EXP123 jobs')
    code = '''import json,subprocess,hashlib
from pathlib import Path
root=Path(%r);source=%r
assert subprocess.check_output(['id','-un'],text=True).strip()=='gfh527'
for kind,job in [('smoke','2889067'),('science','2889068')]:
 row=json.loads((root/kind/'identity.json').read_text())
 assert row['job_id']==job and row['source_sha256']==source
 assert row['cluster']=='galvani' and row['user']=='gfh527' and row['account']=='gehler'
result={}
result['queue']=subprocess.check_output(['squeue','-h','-j','2889067,2889068','-o','%%i|%%u|%%T|%%R|%%S|%%M'],text=True)
result['accounting']=subprocess.check_output(['sacct','-X','-n','-P','-j','2889067,2889068','--format=JobIDRaw,User,Account,Cluster,Partition,State,ExitCode,ElapsedRaw,AllocTRES,NodeList,Start,End'],text=True)
paths=['started.json','freshness.json','failure.json','science/summary.json']
paths+=['decisions/%%d.json'%%index for index in range(12)]
paths+=['blocks/%%d/%%s/%%s.json'%%(index,lane,kind) for index in range(12) for lane in ['a','b'] for kind in ['scored-start','validated']]
for name in paths:
 path=root/name
 if path.is_file():
  raw=path.read_bytes();row=json.loads(raw)
  if 'source' in row: assert row['source']==source
  if name.endswith('/validated.json'):
   assert hashlib.sha256(path.with_name('result.json').read_bytes()).hexdigest()==row['result_sha256']
  result[name]={'sha256':hashlib.sha256(raw).hexdigest(),'data':row}
print(json.dumps(result))
''' % (deployment['remote_root'],deployment['source'])
    now = datetime.now(timezone.utc)
    row = dict(observed_at=now.isoformat(),deployment=deployment,
        data=json.loads(ssh('/usr/bin/python3 -c '+shlex.quote(code))))
    path = RUN_DIR/('observation-'+now.strftime('%Y%m%d-%H%M%S')+'.json')
    frozen(path,row)
    return path,row


if __name__=='__main__':
    path,row = observe()
    print(path)
    for name,item in row['data'].items():
        if name in ('queue','accounting') or name in ('failure.json','science/summary.json'):
            print(name,item)
        elif name.startswith('decisions/'):
            print(name,item['data'])
        else:
            print(name,'retained')
