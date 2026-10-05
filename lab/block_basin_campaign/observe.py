"""Read-only observer using the verified identity/accounting checks, with new paths."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess

from lab.campaigns.mlcloud_remote_tasks import SSH_OPTIONS
from lab.october2_campaign.observe import program
from .controls import verify_source
from .contract import read


def observe(output,deployment):
    deployment=Path(deployment).resolve(strict=True)
    manifest=verify_source(deployment)
    target=read(deployment/'plan.json')['target']
    code = program(target['remote_root'],manifest['source_sha256'])
    anchor=" directory=r/('manager' if kind=='manager' else 'infra-smoke' if kind=='infra' else 'lanes/'+kind)"
    if code.count(anchor)!=1:
        raise ValueError('shared identity observer path seam differs')
    code=code.replace(anchor," directory=r/'allocations'/kind")
    # Galvani accounting retains JobName, while Comment is blank. The controller
    # requires JobName==submission_nonce and independently verifies live Comment.
    accounting='AllocTRES,Comment'
    if code.count(accounting)!=1:
        raise ValueError('shared accounting observer seam differs')
    code=code.replace(accounting,'AllocTRES,JobName%128')
    result=subprocess.run(['ssh','-n',*SSH_OPTIONS,'mlcloud-galvani',
        '/usr/bin/python3 -I -B -c '+shlex.quote(code)],capture_output=True,text=True,
        check=True,timeout=60)
    row=json.loads(result.stdout)
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    if output.exists():
        raise FileExistsError('observation receipt already exists')
    output.write_text(json.dumps(row,indent=2)+'\n')
    return row


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--deployment',type=Path,required=True)
    args=parser.parse_args()
    row=observe(args.output,args.deployment)
    print(json.dumps({k:{'job_id':v.get('job_id'),'squeue':v.get('squeue')}
                     for k,v in row['jobs'].items() if v['registered']},indent=2))
