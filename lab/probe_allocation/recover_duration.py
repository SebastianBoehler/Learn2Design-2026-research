"""Explicit same-job recovery using separately hashed controller repair bytes."""
from dataclasses import replace
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shlex
import tarfile
import time
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient
from lab.campaigns.mlcloud_smoke_run import build_remote_task
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.reset_age.transport import ssh,send,publish,save
from .deploy import reserve
from .protocol import ROOT,RUN_DIR


def recover():
    row = json.loads((RUN_DIR/'latest.json').read_text())
    local,remote = Path(row['local_root']),Path(row['remote_root'])
    if row['source']!='013235894d277238da2296219f21f1d49095576d2cc7eb91aac90ea634b07319':
        raise ValueError('this repair is scoped to the original EXP121 source')
    spec = SlurmJobSpec.from_dict(json.loads((local/'science/control/spec.json').read_text()))
    failure = json.loads(ssh('cat '+shlex.quote(str(remote/'science/failure.json'))))
    if failure['job_id']!='2875932' or failure['error']!='Slurm time_limit mismatch':
        raise ValueError('not the known time-normalization failure')
    folder = local/'controller-recovery-v2'
    folder.mkdir(exist_ok=False,mode=0o700)
    frozen(folder/'original-failure.json',failure)
    paths = [ROOT/'lab/__init__.py',
        ROOT/'lab/public_reference/night_queue.py',ROOT/'lab/tests/test_slurm_duration.py',
        *sorted((ROOT/'lab/campaigns').glob('*.py'))]
    manifest = {str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    frozen(folder/'manifest.json',manifest)
    with tarfile.open(folder/'repair.tar.gz','x:gz') as archive:
        for path in paths:
            content = path.read_bytes()
            member = tarfile.TarInfo(str(path.relative_to(ROOT)))
            member.size,member.mode = len(content),0o600
            archive.addfile(member,BytesIO(content))
    repair = remote/'controller-recovery-v2'
    ssh('umask 077; mkdir '+shlex.quote(str(repair)))
    send(folder/'repair.tar.gz',repair/'repair.tar.gz')
    send(folder/'manifest.json',repair/'manifest.json')
    code = ('import tarfile,json,hashlib; from pathlib import Path; '
        f'root=Path({str(repair)!r}); '
        'tarfile.open(root/"repair.tar.gz").extractall(root,filter="data"); '
        'assert all(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest '
        'for name,digest in json.loads((root/"manifest.json").read_text()).items())')
    ssh('/usr/bin/python3 -c '+shlex.quote(code))
    task = build_remote_task(spec,remote_python='/usr/bin/python3',remote_repo=repair,
        action='recover',observer_task_id=row['name']+'-duration-recovery-v2')
    task = replace(task,command=('/usr/bin/python3','-m','lab.public_reference.night_queue',
        '--spec',str(remote/'science/control/spec.json'),'--script',str(remote/'science/control/job.sbatch'),
        '--prerequisite',str(remote/'science/control/prerequisite.json'),
        '--outcome',task.result_path,'--recover'))
    frozen(folder/'remote-task.json',task.as_dict())
    client = MlcloudRemoteTaskClient(ssh_alias='mlcloud-galvani',expected_cluster='galvani',
        expected_user='gfh527',remote_python='/usr/bin/python3',remote_root=str(repair),
        task_root=str(remote/'observer'),local_result=folder/'outcome.json')
    if client.resource_status().value!='running':
        raise ValueError('recovery cluster identity differs')
    state = client.submit(task)
    frozen(folder/'dispatch.json',dict(task_id=state.task_id,status=state.status))
    for _ in range(30):
        raw = ssh('if test -f '+shlex.quote(str(remote/'science/identity.json'))+'; then cat '+
                  shlex.quote(str(remote/'science/identity.json'))+'; fi')
        if raw.strip():
            identity = json.loads(raw)
            if identity!=spec.identity('2875932'):
                raise ValueError('recovered job identity differs')
            frozen(local/'science/identity.json',identity)
            frozen(folder/'recovered.json',dict(identity=identity,
                repair_manifest_sha256=hashlib.sha256((folder/'manifest.json').read_bytes()).hexdigest(),
                frozen_scientific_source_unchanged=True,new_sbatch_calls=0))
            row['jobs']['science_job_id']='2875932'
            save(local/'deployment.json',row);publish(RUN_DIR/'latest.json',row);reserve(row)
            return row
        state = client.inspect(task.task_id)
        if state.status=='failed':
            raise RuntimeError('same-job recovery failed: '+str(client.fetch_result(task)))
        time.sleep(1)
    raise RuntimeError('recovery identity not yet observed; never resubmit')


if __name__=='__main__':
    print(json.dumps(recover(),indent=2),flush=True)
