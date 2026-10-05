"""Stage one approved immutable proposal and start its reconnectable manager controller."""
import argparse
from dataclasses import asdict
from types import ModuleType
import json
from pathlib import Path
import shlex
import subprocess

from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient, SSH_OPTIONS
from lab.campaigns.mlcloud_smoke_run import build_remote_task
from lab.campaigns.remote_tasks import ResourceStatus
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber


def load(root):
    path = root/'repo/lab/october2_campaign/deployment.py'
    module=ModuleType('october2_launch_contract')
    module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__)
    return module


def run(argv, timeout=60):
    return subprocess.run(argv,check=True,capture_output=True,text=True,timeout=timeout)


def execute(root, receipt, *, resume_staging=False):
    root=Path(root).resolve(strict=True)
    contract=load(root)
    manifest,plan,specs=contract.controls(root)  # denies staging without new exact approval
    remote=Path(plan['target']['remote_root'])
    client=MlcloudRemoteTaskClient(ssh_alias='mlcloud-galvani',expected_cluster='galvani',
        expected_user='gfh527',remote_python='/usr/bin/python3',remote_root=str(remote/'repo'),
        task_root=str(remote/'observer'),local_result=Path(receipt).parent/'manager-outcome.json')
    if client.resource_status() is not ResourceStatus.RUNNING:
        raise RuntimeError('frozen cluster/user identity differs')
    directories={str(remote)}
    for spec in specs.values():
        directories.update(str(p) for p in (spec.campaign_dir,spec.stdout_path.parent,
                                           spec.campaign_dir/'control'))
    if resume_staging:
        if Path(receipt).with_name('manager-task.json').exists():
            raise RuntimeError('controller already attempted; staging recovery cannot resubmit it')
        proof='from pathlib import Path; import json; r=Path('+repr(str(remote))+'); '
        proof+='assert json.loads((r/"source-manifest.json").read_text())["source_sha256"]=='+repr(manifest['source_sha256'])+'; '
        proof+='assert not any((r/n).exists() for n in ["manager/identity.json","manager/submission.json","manager/attempt.json","observer/'+specs['manager'].task_id+'"])'
        run(['ssh',*SSH_OPTIONS,'mlcloud-galvani','/usr/bin/python3 -I -B -c '+shlex.quote(proof)])
    else:
        command='set -euo pipefail; umask 077; test ! -e '+shlex.quote(str(remote))
        command+='; mkdir -m 700 -p '+' '.join(shlex.quote(p) for p in sorted(directories))
        run(['ssh',*SSH_OPTIONS,'mlcloud-galvani',command])
    donors={'N':'/mnt/lustre/work/gehler/gfh527/learn2design/final-four-20261001-0940/packages/N.zip',
            'SG':'/mnt/lustre/work/gehler/gfh527/learn2design/final-four-sgr-20261001-1515/packages/SG.zip'}
    seed='from pathlib import Path; import hashlib,shutil; r=Path('+repr(str(remote))+'); '
    seed+='donors='+repr(donors)+'; expected='+repr(plan['packages'])+'; '
    seed+='\nfor method,path in donors.items():\n p=Path(path)\n assert hashlib.file_digest(p.open("rb"),"sha256").hexdigest()==expected[method]\n destination=r/"packages"/(method+".zip")\n destination.parent.mkdir(exist_ok=True,mode=0o700)\n if not destination.exists(): shutil.copyfile(p,destination)\n'
    seed+='p=r/"packages/NP.zip"\nif not p.exists(): shutil.copyfile(donors["SG"],p)\n'
    run(['ssh',*SSH_OPTIONS,'mlcloud-galvani','umask 077; /usr/bin/python3 -I -B -c '+shlex.quote(seed)])
    run(['rsync','-rt','--exclude=__pycache__','--exclude=*.pyc','--exclude=source.zip',
         '--timeout=60','-e',shlex.join(('ssh',*SSH_OPTIONS)),str(root)+'/',
         'mlcloud-galvani:'+str(remote)+'/'],timeout=300)
    # Frozen control validation is lightweight stdlib/Slurm source work, never Objective work.
    program='import sys; sys.path.insert(0,'+repr(str(remote/'repo'))+'); '
    program+='from lab.october2_campaign.deployment import controls; '
    program+='m,p,s=controls('+repr(str(remote))+'); print(m["source_sha256"])'
    check=run(['ssh',*SSH_OPTIONS,'mlcloud-galvani',
               '/usr/bin/python3 -I -B -c '+shlex.quote(program)])
    if check.stdout.strip()!=manifest['source_sha256']:
        raise RuntimeError('remote source/control readback differs')
    task=build_remote_task(specs['manager'],remote_python='/usr/bin/python3',remote_repo=remote/'repo')
    write_json_durable_no_clobber(Path(receipt).with_name('manager-task.json'),task.as_dict())
    state=client.submit(task)
    row=dict(source_sha256=manifest['source_sha256'],remote_root=str(remote),
             task=task.as_dict(),state=asdict(state),automatic_retries=False,remote_cleanup=False)
    write_json_durable_no_clobber(Path(receipt),row)
    if state.status not in ('starting','running'):
        raise RuntimeError('manager controller did not start: '+state.status)
    return row


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--resume-staging',action='store_true')
    args=parser.parse_args()
    print(json.dumps(execute(args.root,args.receipt,resume_staging=args.resume_staging),indent=2))
