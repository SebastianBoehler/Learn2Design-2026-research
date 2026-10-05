"""Read only exact source-bound identities and outcome paths for this campaign."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import shlex
import subprocess

from lab.campaigns.mlcloud_remote_tasks import SSH_OPTIONS

REMOTE = '/mnt/lustre/work/gehler/gfh527/learn2design/october2-20261002-four'
SOURCE = '4ce73d8b8c8161b27876ecdf373e8fa6e1100a3a3bc391ffc3be7bd725694561'


def program(remote=REMOTE, source=SOURCE):
    return r'''from pathlib import Path
import datetime,json,re,subprocess
r=Path(%r)
manifest=json.loads((r/'source-manifest.json').read_text())
assert manifest['source_sha256']==%r
assert subprocess.check_output(['id','-un'],text=True).strip()=='gfh527'
plan=json.loads((r/'plan.json').read_text())
config=subprocess.check_output(['scontrol','show','config'],text=True)
cluster=re.search(r'^ClusterName\s*=\s*(\S+)\s*$',config,re.MULTILINE)
assert cluster and cluster.group(1)==plan['target']['cluster']=='galvani'
deployment=json.loads((r/'deployment.json').read_text())
rows={}
for kind,spec in deployment['tasks'].items():
 directory=r/('manager' if kind=='manager' else 'infra-smoke' if kind=='infra' else 'lanes/'+kind)
 row={'registered':False,'files':{}}
 for name in ('identity.json','submission.json','outcome.json','terminal.json','driver/started.json','driver/complete.json','driver/failed.json','driver/not-run.json'):
  path=directory/name
  if path.exists():row['files'][name]=json.loads(path.read_text())
 identity=row['files'].get('identity.json')
 if identity:
  job=identity['job_id']
  assert job.isdigit()
  for key in ('cluster','user','account','partition','qos','task_id','submission_nonce','source_sha256','script_sha256','experiment'):
   assert identity[key]==spec[key],(kind,key)
  assert identity['cluster']=='galvani' and identity['user']=='gfh527'
  accounting=subprocess.run(['sacct','-nP','-X','-j',job,'--user='+identity['user'],'--format','JobIDRaw,Cluster,User,Account,Partition,QOS,State,ExitCode,ElapsedRaw,Start,End,AllocTRES,Comment'],capture_output=True,text=True,check=True).stdout.strip()
  fields=[line.split('|') for line in accounting.splitlines() if line.strip()]
  assert len(fields)==1 and len(fields[0])==13,'exact accounting identity unavailable'
  assert fields[0][:6]==[job]+[identity[k] for k in ('cluster','user','account','partition','qos')]
  assert fields[0][-1]==identity['submission_nonce'],'accounting nonce differs'
  row['sacct']=accounting
  row['registered']=True;row['job_id']=job
  queue=subprocess.run(['squeue','-h','-j',job,'-o','%%i|%%T|%%M|%%l|%%S|%%R'],capture_output=True,text=True)
  row['squeue']=queue.stdout.strip()
  row['squeue_error']={'returncode':queue.returncode,'stderr':queue.stderr.strip()} if queue.returncode else None
  control=subprocess.run(['scontrol','show','job',job,'-o'],capture_output=True,text=True)
  row['scontrol']=control.stdout.strip()
  row['scontrol_error']={'returncode':control.returncode,'stderr':control.stderr.strip()} if control.returncode else None
  if control.returncode==0:
   live=dict(re.findall(r'(?:^|\s)([A-Za-z][A-Za-z0-9]*)=([^\s]*)',control.stdout))
   assert live.get('JobId')==job and live.get('UserId','').split('(',1)[0]==identity['user']
   for live_key,key in (('Account','account'),('Partition','partition'),('QOS','qos'),('Comment','submission_nonce')):
    assert live.get(live_key)==identity[key],(kind,live_key)
 rows[kind]=row
stages={}
for arm in plan['assignments']:
 d=r/'results'/arm
 item={}
 for name in ('scored-start.json','result.json','validation.json'):
  p=d/name
  if p.exists():
   v=json.loads(p.read_text())
   if name=='result.json':v={k:v[k] for k in ('source_sha256','assignment','execution','scored_seconds','wall_seconds','endpoint','returned_at_scored_seconds') if k in v}
   item[name]=v
 if item:stages[arm]=item
print(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_sha256':manifest['source_sha256'],'target':plan['target'],'jobs':rows,'stages':stages},allow_nan=False))
''' % (remote,source)


def observe(output, *, remote=REMOTE, source=SOURCE):
    completed=subprocess.run(['ssh',*SSH_OPTIONS,'mlcloud-galvani',
        '/usr/bin/python3 -I -B -c '+shlex.quote(program(remote,source))],capture_output=True,text=True,timeout=60,check=True)
    row=json.loads(completed.stdout)
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(row,indent=2)+'\n')
    return row


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    row=observe(args.output)
    print(json.dumps({k:{'job_id':v.get('job_id'),'squeue':v.get('squeue')} for k,v in row['jobs'].items()},indent=2))
