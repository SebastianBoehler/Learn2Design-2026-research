"""One-shot held-controller dispatch; preserve all predecessor reservations."""
from datetime import datetime,timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.reset_age.transport import ssh,send,save,publish,dispatch,dependent_plan
from lab.public_panel.deploy import preflight
from .identity import digest_manifest
from .plan import prepare_plan
from .protocol import ROOT,RUN_DIR,PREFIX,ZIP_SHA,ZIP_PATH

PRIOR_IDS = ('2869121','2869122','2869123','2869124','2871247','2871248','2871249','2871250')


def reserve(row,experiment='EXP-121'):
    path = ROOT/'lab/round2_usage.json'
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        usage = json.loads(path.read_text())
        existing = usage.get('active_allocations',[])
        ours = [item for item in existing if item.get('experiment')==experiment]
        if any(item['source']!=row['source'] or item['remote_root']!=row['remote_root'] for item in ours):
            raise ValueError('another EXP121 reservation exists')
        retained = [item for item in existing if item.get('experiment')!=experiment]
        retained.append(dict(experiment=experiment,provider='MLCloud-Galvani',
            source=row['source'],remote_root=row['remote_root'],allocation_limit_gpu_hours=95.91666666666667,
            science_gpus=2,**row.get('jobs',{})))
        usage['active_allocations'] = retained
        save(path,usage)


def prior_gate(local,prior_ids=PRIOR_IDS):
    command = 'sacct -X -n -P -j '+','.join(prior_ids)+\
        ' --format=JobIDRaw,User,Account,Cluster,Partition,State,ExitCode,ElapsedRaw,AllocTRES'
    raw = ssh(command).decode()
    rows = {fields[0]:fields for line in raw.splitlines() if (fields:=line.split('|'))[0] in prior_ids}
    if set(rows)!=set(prior_ids) or any(fields[1:7]!=[
        'gfh527','gehler','galvani','a100-galvani','COMPLETED','0:0'] for fields in rows.values()):
        raise ValueError('exact predecessor scheduler identity/state differs')
    queue = ssh('squeue -h -j '+','.join(prior_ids)+' -o "%i|%u|%T"').decode()
    if queue.strip():
        raise ValueError('predecessor remains queued')
    frozen(local/'predecessor-terminal.json',dict(accounting=raw,queue=queue,
        local_raw_closure_complete=False,utc=datetime.now(timezone.utc).isoformat()))


def upload(local,remote,source):
    previous = json.loads((ROOT/'run_data/exp120/prepared-repo/run_data/exp120/latest.json').read_text())
    old = Path(previous['remote_root'])/'repo'/ZIP_PATH.relative_to(ROOT)
    ssh('set -euo pipefail; umask 077; mkdir '+shlex.quote(str(remote))+'; mkdir -p '+
        shlex.join([str(remote/path) for path in ('repo','smoke/control','smoke/logs',
            'science/control','science/logs')]))
    for name in ('source.tar.gz','manifest.json'):
        send(local/name,remote/name)
    command = 'set -euo pipefail; umask 077; test "$(sha256sum '+shlex.quote(str(old))+\
        " | cut -d' ' -f1)\" = "+ZIP_SHA+'; cp '+shlex.quote(str(old))+' '+shlex.quote(str(remote/'submission213.zip'))
    ssh(command)
    code = ('import tarfile,sys; from pathlib import Path; '
        f'root=Path({str(remote)!r}); '
        'tarfile.open(root/"source.tar.gz").extractall(root/"repo",filter="data"); '
        'sys.path.insert(0,str(root/"repo")); '
        'from lab.probe_allocation.identity import verify; '
        f'assert verify(root)=={source!r}')
    ssh('/usr/bin/python3 -c '+shlex.quote(code))


def deploy(*,run_dir=RUN_DIR,prefix=PREFIX,experiment='EXP-121',
           plan_builder=prepare_plan,extra_tests=(),prior_ids=PRIOR_IDS):
    if (run_dir/'latest.json').exists():
        raise FileExistsError('deployment pointer exists; reconcile exact task, never dispatch again')
    preparation = json.loads((run_dir/'preparation.json').read_text())
    local,source = Path(preparation['local_root']),preparation['source']
    manifest = json.loads((local/'manifest.json').read_text())
    if digest_manifest(manifest)!=source:
        raise ValueError('source manifest mismatch')
    for name,digest in manifest.items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('source changed since preparation: '+name)
    names = ('probe_allocation','slurm_control_store','slurm_spec','slurm_controller',
        'slurm_controller_readback','slurm_controller_hardening','slurm_cli','slurm_scheduler',
        'mlcloud_remote_tasks','mlcloud_smoke','resilient_remote_tasks','resilient_remote_tasks_unknown_failure')
    tests = subprocess.run([sys.executable,'-m','pytest','-q','--no-cov',
        *[f'lab/tests/test_{name}.py' for name in (*names,*extra_tests)]],cwd=ROOT,capture_output=True,text=True)
    frozen(local/'tests.json',dict(source=source,exit_code=tests.returncode,stdout=tests.stdout,stderr=tests.stderr))
    if tests.returncode:
        raise ValueError('current source tests failed')
    preflight(local)
    prior_gate(local,prior_ids)
    name = prefix+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
    row = dict(name=name,source=source,local_root=str(local),remote_root=str(remote),jobs={})
    frozen(local/'deployment.json',row)
    publish(run_dir/'latest.json',row,initial=True)
    reserve(row,experiment)
    upload(local,remote,source)
    smoke = prepare_smoke_plan(local/'smoke/control',task_id=name+'-smoke',
        submission_nonce=name+'-smoke',cluster='galvani',user='gfh527',account='gehler',
        partition='a100-galvani',qos='normal',remote_campaign=remote/'smoke',
        remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256=source)
    identity = dispatch(local/'smoke',remote,smoke)
    row['jobs']['smoke_job_id'] = identity['job_id']
    save(local/'deployment.json',row);publish(run_dir/'latest.json',row);reserve(row,experiment)
    prior = {key:identity[key] for key in ('job_id','cluster','user','account','job_name')}
    prior['kind'] = 'afterok'
    directory = local/'science/control'
    science = plan_builder(directory,remote,name+'-science',source)
    identity = dispatch(local/'science',remote,dependent_plan(directory,science,prior))
    row['jobs']['science_job_id'] = identity['job_id']
    save(local/'deployment.json',row);publish(run_dir/'latest.json',row);reserve(row,experiment)
    return row


if __name__=='__main__':
    print(json.dumps(deploy(),indent=2),flush=True)
