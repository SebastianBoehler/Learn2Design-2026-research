"""Bounded read-only observation of this deployment's recorded exact IDs."""
from pathlib import Path
from datetime import datetime,timezone
import json,shlex,subprocess,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.reset_age.transport import SSH
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
root=Path(__file__).resolve().parent
receipt=json.loads((root/'deployment.json').read_text())
local=Path(receipt['local_root'])
expected={}
for name,job in receipt['jobs'].items():
 identity=json.loads((local/name/'identity.json').read_text())
 assert identity['job_id']==job and identity['source_sha256']==receipt['source']
 expected[name]=identity
code='''import hashlib,json,subprocess
from pathlib import Path
root=Path(REMOTE);expected=EXPECTED
out={'jobs':{},'arms':{}}
for name,want in expected.items():
 p=root/name;actual=json.loads((p/'identity.json').read_text());assert actual==want
 assert hashlib.sha256((p/'control/job.sbatch').read_bytes()).hexdigest()==want['script_sha256']
 job=want['job_id']
 row={'identity':actual,'accounting':subprocess.check_output(['sacct','-X','-j',job,'-n','-P','-o','JobID,Cluster,User,Account,JobName%90,State,ExitCode,Start,End,ElapsedRaw,AllocTRES'],text=True)}
 control=subprocess.run(['scontrol','show','job','-o',job],text=True,capture_output=True)
 row['scheduler']=control.stdout;row['scheduler_error']=control.stderr
 for file in ('result.json','outcome.json'):
  if (p/file).exists():row[file]=json.loads((p/file).read_text())
 for suffix in ('out','err'):
  log=p/'logs'/f'{job}.{suffix}'
  if log.exists():
   with log.open('rb') as f:f.seek(max(0,log.stat().st_size-4000));row['log_'+suffix]=f.read().decode(errors='replace')
 out['jobs'][name]=row
for index in range(4):
 p=root/'arms'/str(index);arm={}
 for name in ('scored-start.json','pre-evaluation.json','initialization-validated.json','result.json'):
  if (p/name).exists():
   value=json.loads((p/name).read_text())
   if name=='pre-evaluation.json':value={k:value[k] for k in ('source','assignment','identity','entry_eval_count','initialization_source')}
   if name=='result.json':value={k:value[k] for k in ('source','assignment','status','error','loss','entry_eval_count') if k in value}
   arm[name]=value
 events=p/'events.jsonl'
 if events.exists():
  with events.open('rb') as f:f.seek(max(0,events.stat().st_size-5000));arm['events_tail']=f.read().decode(errors='replace')
 if arm:out['arms'][str(index)]=arm
print(json.dumps(out))
'''.replace('REMOTE',repr(receipt['remote_root'])).replace('EXPECTED',repr(expected))
raw=subprocess.check_output(SSH+['python3 -c '+shlex.quote(code)],timeout=60)
value=json.loads(raw)
for name,item in value['jobs'].items():
 identity=expected[name]
 rows=[line.split('|') for line in item['accounting'].splitlines() if line.strip()]
 assert len(rows)==1
 assert rows[0][:5]==[identity[k] for k in ('job_id','cluster','user','account','job_name')]
value['observed_at']=datetime.now(timezone.utc).isoformat();value['source']=receipt['source']
p=root/('observation-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'.json');frozen(p,value)
print(p)
for name,item in value['jobs'].items():print(name,item['accounting'].strip())
for index,arm in value['arms'].items():print('arm',index,{name:arm[name].get('at',arm[name].get('seconds',arm[name].get('status'))) for name in ('scored-start.json','initialization-validated.json','result.json') if name in arm})
