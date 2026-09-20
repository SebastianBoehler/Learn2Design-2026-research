"""Non-retrying EXP116 dispatch using the proven held-submit Slurm transport."""
from datetime import datetime
import fcntl
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shlex
import tarfile
from zoneinfo import ZoneInfo
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.reset_age.transport import ssh, send, save, publish, dependent_plan, dispatch
from .identity import source_paths, fingerprint, require_source
from .plan import prepare_plan
from .protocol import ROOT, RUN_DIR, PREFIX, admission


def reserve(row):
    path = ROOT/'lab/round2_usage.json'
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        usage = json.loads(path.read_text())
        existing = usage.get('active_allocations',[])
        if any(item.get('source') != row['source'] or item.get('remote_root') != row['remote_root']
               for item in existing):
            raise ValueError('unclosed prior allocation prevents public panel reservation')
        usage['active_allocations'] = [dict(experiment='EXP-116R-'+lane,provider='MLCloud-Galvani',
            source=row['source'],remote_root=row['remote_root'],
            allocation_limit_gpu_hours=7.5+5/60, **row['lanes'].get(lane,{})) for lane in ('a','b')]
        save(path,usage)


def require_closure():
    # Preregistered prior allocation IDs; their validated cleanup/accounting is retained locally.
    usage = json.loads((ROOT/'lab/round2_usage.json').read_text())
    if usage.get('active_allocations'):
        raise ValueError('prior allocations remain reserved')
    for job in ('2867815','2867817','2867818','2867819'):
        rows = [r for r in usage['entries'] if r.get('resource_id') == job]
        if len(rows) != 1 or rows[0]['status'] != 'completed-validated-cleaned':
            raise ValueError('prior exact allocation not closed: '+job)
        if rows[0]['source'] != '597f3c4adfacbbbe91193fd03743b8323ed20da93b29b4e42603eface22cbaf9':
            raise ValueError('prior allocation source differs')
    receipt = json.loads((ROOT/'run_data/exp116/predecessor-closure.json').read_text())
    for name,digest in receipt['files'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise ValueError('retained predecessor closure changed')
    failure = json.loads((ROOT/'run_data/exp116/failure-closure.json').read_text())
    expected = {'2868904','2868905','2868906','2868907'}
    if ({j['job_id'] for j in failure['jobs']} != expected
            or failure['source'] != '4bee8d65838513f1110551182a53f15c8554dadb2a7dc5c294c0d29442552a61'
            or not failure['queue_exclusion_verified'] or not failure['remote_failure_root_retained']):
        raise ValueError('EXP116 failed allocations not exactly closed and retained')
    for job in expected:
        rows = [r for r in usage['entries'] if r.get('resource_id') == job]
        if len(rows) != 1 or rows[0]['status'] != 'terminal-probe-failure-evidence-retained':
            raise ValueError('EXP116 failed allocation not accounted once')


def freeze(local,source):
    manifest = {}
    with tarfile.open(local/'source.tar.gz','x:gz') as archive:
        for path in source_paths():
            name = path.relative_to(ROOT).as_posix()
            blob = path.read_bytes()
            member = tarfile.TarInfo(name); member.size=len(blob); member.mode=0o600
            archive.addfile(member,BytesIO(blob))
            manifest[name] = hashlib.sha256(blob).hexdigest()
    require_source(source)
    frozen(local/'source-manifest.json',manifest)
    with tarfile.open(local/'source.tar.gz') as archive:
        archive.extractall(local/'repo',filter='data')
    return hashlib.sha256((local/'source.tar.gz').read_bytes()).hexdigest()


def preflight(local):
    raw = ssh('set -euo pipefail; test "$(id -un)" = gfh527; '
        'scontrol show config | awk -F= \'/^ClusterName/{gsub(/ /,"",$2); print $2}\'; '
        'sacctmgr show associations user=gfh527 format=Cluster,Account,User,Partition,QOS; '
        'scontrol show partition a100-galvani; sinfo -p a100-galvani; '
        'sshare -A gehler -u gfh527 -l; squeue -u gfh527')
    (local/'preflight.txt').write_bytes(raw)
    lines = raw.decode().splitlines()
    if not lines or lines[0].strip() != 'galvani' or not any('gehler' in s and 'gfh527' in s and 'normal' in s for s in lines):
        raise ValueError('live scheduler identity/association differs')
    if not any('State=UP' in s for s in lines):
        raise ValueError('frozen partition unavailable')


def upload(local,remote,source):
    dirs = ['repo']+[f'{lane}/{kind}/{part}' for lane in ('a','b')
        for kind in ('smoke','science') for part in ('control','logs')]
    ssh('set -euo pipefail; umask 077; mkdir '+shlex.quote(str(remote))+'; mkdir -p '
        +shlex.join([str(remote/name) for name in dirs]))
    for name in ('source.tar.gz','source-manifest.json'):
        send(local/name,remote/name)
    code = '''from pathlib import Path
import tarfile,json,hashlib,sys
r=Path(%r)
with tarfile.open(r/'source.tar.gz') as archive:archive.extractall(r/'repo',filter='data')
for name,digest in json.loads((r/'source-manifest.json').read_text()).items():
    assert hashlib.sha256((r/'repo'/name).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(r/'repo'))
from lab.public_panel.identity import require_source
require_source(%r)
''' % (str(remote),source)
    ssh('/usr/bin/python3 -c '+shlex.quote(code))


def deploy():
    pointer = RUN_DIR/'latest.json'
    if pointer.exists():
        raise FileExistsError('public panel deployment exists; reconcile exact jobs, never resubmit')
    require_closure(); admission(0)
    source = fingerprint()
    check = json.loads((RUN_DIR/'prelaunch-validation.json').read_text())
    if check['source'] != source or check['passed'] is not True:
        raise ValueError('current public panel source lacks successful tests')
    name = PREFIX+datetime.now(ZoneInfo('Europe/Vienna')).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
    local = RUN_DIR/name
    local.mkdir(parents=True,exist_ok=False,mode=0o700)
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
    archive = freeze(local,source)
    preflight(local)
    row = dict(name=name,source=source,local_root=str(local),remote_root=str(remote),
               archive_sha256=archive,lanes={})
    frozen(local/'deployment.json',row); publish(pointer,row,initial=True)
    reserve(row)
    upload(local,remote,source)
    for lane in ('a','b'):
        smoke = prepare_smoke_plan(local/lane/'smoke/control',task_id=name+'-'+lane+'-smoke',
            submission_nonce=name+'-'+lane+'-smoke',cluster='galvani',user='gfh527',account='gehler',
            partition='a100-galvani',qos='normal',remote_campaign=remote/lane/'smoke',
            remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256=source)
        identity = dispatch(local/lane/'smoke',remote,smoke)
        row['lanes'][lane] = dict(smoke_job_id=identity['job_id'])
        save(local/'deployment.json',row);publish(pointer,row);reserve(row)
        prior = {k:identity[k] for k in ('job_id','cluster','user','account','job_name')}
        prior['kind'] = 'afterok'
        directory = local/lane/'science/control'
        science = prepare_plan(directory,remote,name+'-'+lane+'-science',source,lane)
        identity = dispatch(local/lane/'science',remote,dependent_plan(directory,science,prior))
        row['lanes'][lane]['science_job_id'] = identity['job_id']
        save(local/'deployment.json',row);publish(pointer,row);reserve(row)
    jobs = dict(source=source,jobs={lane:row['lanes'][lane]['science_job_id'] for lane in ('a','b')})
    frozen(local/'jobs.json',jobs)
    code = ('import sys,json; from pathlib import Path; '
        f'sys.path.insert(0,{str(remote/"repo")!r}); '
        'from lab.campaigns.durable_artifacts import write_json_durable_no_clobber; '
        f'write_json_durable_no_clobber(Path({str(remote/"jobs.json")!r}),json.loads({json.dumps(jobs)!r}))')
    ssh('/usr/bin/python3 -c '+shlex.quote(code))
    return row


if __name__ == '__main__':
    print(json.dumps(deploy(),indent=2))
