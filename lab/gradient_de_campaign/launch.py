"""Stage a fresh frozen schedule and durably submit its one CPU manager."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import shlex
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient,SSH_OPTIONS
from lab.campaigns.remote_tasks import RemoteTaskSpec,ResourceStatus
from lab.gradient_de_campaign.contract import REMOTE,TARGET,location,read,save
WAVES=('W1',)
from lab.gradient_de_campaign.controls import controls
from lab.october3_campaign.submit import admit


def accept(root):
    root=Path(root).resolve(strict=True)
    manifest,plan,specs=controls(root)
    jobs,failures={},{}
    for wave in WAVES:
        try:
            jobs[wave]=admit(root,wave+'-manager',specs)
        except Exception as error:
            failures[wave]=f'{type(error).__name__}: {error}'
            # Do not submit successors after a missing CPU-manager admission.
            break
    row=dict(status='scheduled' if len(jobs)==1 else 'partial',jobs=jobs,failures=failures,
        source_sha256=manifest['source_sha256'],automatic_replacements=False)
    save(root/'launch-result.json',row)
    return row


def command(argv,timeout=60):
    return subprocess.run(argv,check=True,capture_output=True,text=True,timeout=timeout).stdout


def stage(root,receipt):
    root,receipt=Path(root).resolve(strict=True),Path(receipt).resolve()
    manifest,plan,specs=controls(root)
    client=MlcloudRemoteTaskClient(ssh_alias=TARGET['ssh_alias'],expected_cluster=TARGET['cluster'],
        expected_user=TARGET['user'],remote_python='/usr/bin/python3',remote_root=str(REMOTE/'repo'),
        task_root=str(REMOTE/'observer'),local_result=receipt.parent/'launch-result.json')
    if client.resource_status() is not ResourceStatus.RUNNING:
        raise RuntimeError('exact live frozen target differs')
    directories={str(REMOTE)}
    for spec in specs.values():
        directories.update(str(p) for p in (spec.campaign_dir,spec.stdout_path.parent,
                                           spec.campaign_dir/'control'))
    remote='set -euo pipefail; umask 077; test ! -e '+shlex.quote(str(REMOTE))
    remote+='; mkdir -m 700 -p '+' '.join(shlex.quote(p) for p in sorted(directories))
    command(['ssh','-n',*SSH_OPTIONS,TARGET['ssh_alias'],remote])
    command(['rsync','-rt','--exclude=__pycache__','--exclude=*.pyc','--timeout=60',
        '-e',shlex.join(('ssh',*SSH_OPTIONS)),str(root)+'/',TARGET['ssh_alias']+':'+str(REMOTE)+'/'],timeout=300)
    program='import sys; sys.path.insert(0,'+repr(str(REMOTE/'repo'))+'); '
    program+='from lab.gradient_de_campaign.controls import controls; print(controls('+repr(str(REMOTE))+')[0]["source_sha256"])'
    result=command(['ssh','-n',*SSH_OPTIONS,TARGET['ssh_alias'],
                    '/usr/bin/python3 -I -B -c '+shlex.quote(program)])
    if result.strip()!=manifest['source_sha256']:
        raise ValueError('remote source/control readback differs')
    task=RemoteTaskSpec(task_id=REMOTE.name+'-launch',command=('/usr/bin/python3','-I','-B',
        str(REMOTE/'repo/lab/gradient_de_campaign/launch.py'),'--root',str(REMOTE),'--accept'),
        cwd=str(REMOTE),env={},result_path=str(REMOTE/'launch-result.json'),deadline_seconds=600)
    save(receipt.with_name('launch-task.json'),task.as_dict())
    state=client.submit(task)
    row=dict(source_sha256=manifest['source_sha256'],remote_root=str(REMOTE),
             task=task.as_dict(),state=asdict(state),automatic_retries=False)
    save(receipt,row)
    if state.status not in ('starting','running'):
        raise RuntimeError('durable launch task did not start: '+state.status)
    return row


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--receipt',type=Path)
    parser.add_argument('--accept',action='store_true')
    args=parser.parse_args()
    print(json.dumps(accept(args.root) if args.accept else stage(args.root,args.receipt),indent=2))
