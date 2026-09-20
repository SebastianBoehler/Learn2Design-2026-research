"""Read and retain only the registered EXP116 allocation and artifact identities."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.reset_age.transport import ssh
from .protocol import ROOT, RUN_DIR, PREFIX


def registered(row):
    remote = Path(row['remote_root'])
    if (remote.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design')
            or remote.name != row['name'] or not remote.name.startswith(PREFIX)):
        raise ValueError('capture remote root differs')
    ids = [row['lanes'][lane][kind+'_job_id'] for lane in ('a','b') for kind in ('smoke','science')]
    if len(set(ids)) != 4 or any(not isinstance(x,str) or not x.isdigit() for x in ids):
        raise ValueError('capture requires four exact registered IDs')
    return ids


def capture():
    deployment = json.loads((RUN_DIR/'latest.json').read_text())
    ids = registered(deployment)
    remote = Path(deployment['remote_root'])
    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
    local = RUN_DIR/('capture-'+stamp)
    local.mkdir(parents=True,exist_ok=False,mode=0o700)
    code = '''import json,subprocess
from pathlib import Path
r=Path(%r); expected=json.loads(%r); source=%r
assert subprocess.check_output(['id','-un'],text=True).strip()=='gfh527'
for lane in ('a','b'):
 for kind in ('smoke','science'):
  row=json.loads((r/lane/kind/'identity.json').read_text())
  assert row['job_id']==expected[lane][kind+'_job_id']
  assert row['source_sha256']==source and row['cluster']=='galvani'
  assert row['user']=='gfh527' and row['account']=='gehler'
jobs=%r
commands={
 'queue':['squeue','-h','-j',','.join(jobs),'-o','%%i|%%u|%%T|%%S|%%M|%%N'],
 'accounting':['sacct','-X','-n','-P','-j',','.join(jobs),
 '--format=JobIDRaw,User,Account,Cluster,Partition,State,ExitCode,ElapsedRaw,AllocTRES,NodeList,Start,End,Comment']}
print(json.dumps({k:subprocess.check_output(v,text=True) for k,v in commands.items()}))
''' % (str(remote),json.dumps(deployment['lanes']),deployment['source'],ids)
    status = json.loads(ssh('/usr/bin/python3 -c '+shlex.quote(code)))
    frozen(local/'scheduler.json',status)
    command = ['rsync','-rtz','--timeout=60','-e','ssh -o BatchMode=yes -o ConnectTimeout=15',
        '--exclude=venv/','--exclude=repo/','--exclude=probe-package/','--exclude=scored-package/',
        '--exclude=source.tar.gz','--exclude=__pycache__/',
        'mlcloud-galvani:'+str(remote)+'/',str(local/'artifacts')+'/']
    subprocess.run(command,check=True,timeout=300)
    hashes = {str(p.relative_to(local)):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(local.rglob('*')) if p.is_file()}
    frozen(local/'capture.json',dict(deployment=deployment,files=hashes,captured_at=stamp))
    return local


if __name__ == '__main__':
    print(capture())
