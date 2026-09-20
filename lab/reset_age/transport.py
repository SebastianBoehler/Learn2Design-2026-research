"""Exact, reconnectable launch transport for a frozen reset-age deployment."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
import time
from lab.public_reference.identity import ROOT
from lab.campaigns.mlcloud_smoke_run import build_remote_task
from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from lab.campaigns.durable_json import write_json_durable

SSH = ['ssh','-o','BatchMode=yes','-o','ConnectTimeout=15','-o','ConnectionAttempts=1',
       '-o','ServerAliveInterval=15','-o','ServerAliveCountMax=3','mlcloud-galvani']


def ssh(command):
    return subprocess.check_output(SSH+[command],timeout=60)


def send(local, remote):
    subprocess.run(['rsync','-rtz','--timeout=60','-e',
                    'ssh -o BatchMode=yes -o ConnectTimeout=15',str(local),
                    'mlcloud-galvani:'+str(remote)],check=True,timeout=300)
    got = ssh('sha256sum '+shlex.quote(str(remote))).decode().split()[0]
    if got != hashlib.sha256(Path(local).read_bytes()).hexdigest():
        raise ValueError('transferred source hash mismatch')


def save(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_durable(path, row)


def publish(path, row, *, initial=False):
    if initial:
        write_json_durable_no_clobber(path,row)
        return
    prior = json.loads(path.read_text())
    if any(prior[k] != row[k] for k in ('name','source','local_root','remote_root')):
        raise ValueError('deployment pointer owner mismatch')
    write_json_durable(path,row)


def dependent_plan(local, spec, prior):
    if (prior.get('kind') != 'afterok' or not str(prior.get('job_id','')).isdigit()
            or any(prior.get(k) != getattr(spec,k) for k in ('cluster','user','account'))):
        raise ValueError('prerequisite identity mismatch')
    batch = (local/'job.sbatch').read_bytes()
    if b'#SBATCH --dependency=' in batch:
        raise ValueError('dependency already frozen')
    batch = batch.replace(b'set -euo pipefail',
        f"#SBATCH --dependency=afterok:{prior['job_id']}\nset -euo pipefail".encode(),1)
    spec = replace(spec,script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    (local/'job.sbatch').write_bytes(batch)
    save(local/'spec.json',spec.as_dict())
    write_json_durable_no_clobber(local/'prerequisite.json',prior)
    return spec


def dispatch(local, remote, spec):
    dependent = (local/'control/prerequisite.json').exists()
    for name in ['spec.json','job.sbatch']+(['prerequisite.json'] if dependent else []):
        send(local/'control'/name,spec.campaign_dir/'control'/name)
    task = build_remote_task(spec,remote_python='/usr/bin/python3',remote_repo=remote/'repo')
    if dependent:
        task = replace(task,command=('/usr/bin/python3','-m','lab.public_reference.night_queue',
            '--spec',str(spec.campaign_dir/'control/spec.json'),
            '--script',str(spec.campaign_dir/'control/job.sbatch'),
            '--prerequisite',str(spec.campaign_dir/'control/prerequisite.json'),
            '--outcome',str(spec.campaign_dir/'outcome.json')))
    write_json_durable_no_clobber(local/'remote-task.json',task.as_dict())
    client = MlcloudRemoteTaskClient(ssh_alias='mlcloud-galvani',expected_cluster='galvani',
        expected_user='gfh527',remote_python='/usr/bin/python3',remote_root=str(remote/'repo'),
        task_root=str(remote/'observer'),local_result=local/'outcome.json')
    if client.resource_status().value != 'running':
        raise ValueError('cluster mismatch')
    with (local/'observer.log').open('xb') as log:
        process = subprocess.Popen([sys.executable,'-m','lab.reset_age.observer',str(local),str(remote)],
            cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    write_json_durable_no_clobber(local/'dispatch.json',
        {'task_id':task.task_id,'local_observer_pid':process.pid})
    for _ in range(30):
        try:
            raw = ssh('cat '+shlex.quote(str(spec.campaign_dir/'identity.json')))
        except subprocess.CalledProcessError:
            time.sleep(1)
            continue
        row = json.loads(raw)
        for key in ('source_sha256','script_sha256','cluster','user','account','job_name'):
            if row[key] != getattr(spec,key):
                raise ValueError('returned identity mismatch: '+key)
        write_json_durable_no_clobber(local/'identity.json',row)
        write_json_durable_no_clobber(local/'identity-hash.json',
                                     {'sha256':hashlib.sha256(raw).hexdigest()})
        return row
    raise RuntimeError('Identity unobserved: reconcile exact task; never resubmit')
