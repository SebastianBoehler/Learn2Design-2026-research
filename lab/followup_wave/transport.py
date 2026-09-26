"""Exact SSH transport and detached held-submit observer for this campaign."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import sys
import time
from lab.campaigns.mlcloud_smoke_run import build_remote_task
from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen

SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15',
       '-o', 'ConnectionAttempts=1', '-o', 'ServerAliveInterval=15',
       '-o', 'ServerAliveCountMax=3', 'mlcloud-galvani']


def ssh(command):
    return subprocess.check_output(SSH + [command], timeout=60)


def send(local, remote):
    subprocess.run(['rsync', '-rtz', '--timeout=60', '-e',
        'ssh -o BatchMode=yes -o ConnectTimeout=15', str(local),
        'mlcloud-galvani:' + str(remote)], check=True, timeout=300)
    got = ssh('sha256sum ' + shlex.quote(str(remote))).decode().split()[0]
    if got != hashlib.sha256(Path(local).read_bytes()).hexdigest():
        raise ValueError('remote source hash differs')


def verify_identity(row, spec):
    job_id = row.get('job_id')
    if not isinstance(job_id, str) or not job_id.isascii() or not job_id.isdigit() or row != spec.identity(job_id):
        raise ValueError('returned job identity differs')


def dispatch(local, remote, spec):
    names = ['spec.json', 'job.sbatch']
    if (local / 'control/prerequisite.json').exists():
        names.append('prerequisite.json')
    for name in names:
        send(local / 'control' / name, spec.campaign_dir / 'control' / name)
    task = build_remote_task(spec, remote_python='/usr/bin/python3',
                             remote_repo=remote / 'repo')
    frozen(local / 'remote-task.json', task.as_dict())
    client = MlcloudRemoteTaskClient(ssh_alias='mlcloud-galvani',
        expected_cluster='galvani', expected_user='gfh527',
        remote_python='/usr/bin/python3', remote_root=str(remote / 'repo'),
        task_root=str(remote / 'observer'), local_result=local / 'outcome.json')
    if client.resource_status().value != 'running':
        raise ValueError('cluster or user identity differs')
    with (local / 'observer.log').open('xb') as log:
        process = subprocess.Popen([sys.executable, '-m', 'lab.followup_wave.observer',
            str(local), str(remote)], cwd=Path(__file__).resolve().parents[2],
            stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    frozen(local / 'dispatch.json', dict(task_id=task.task_id,
        local_observer_pid=process.pid, at=datetime.now(timezone.utc).isoformat()))
    for _ in range(45):
        try:
            raw = ssh('cat ' + shlex.quote(str(spec.campaign_dir / 'identity.json')))
        except subprocess.CalledProcessError:
            time.sleep(1)
            continue
        identity = json.loads(raw)
        verify_identity(identity, spec)
        frozen(local / 'identity.json', identity)
        frozen(local / 'identity-hash.json', dict(sha256=hashlib.sha256(raw).hexdigest()))
        return identity
    raise RuntimeError('job identity not yet observed; reconcile exact task, never resubmit')
