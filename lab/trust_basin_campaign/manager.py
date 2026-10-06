"""CPU-only manager admits infrastructure and one independently supervised GPU."""
import argparse
import os
from pathlib import Path
import pwd
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.october3_campaign.manager import settle, verified_terminal, qualify
from lab.october3_campaign.submit import admit
from lab.trust_basin_campaign.contract import epoch,location,read,save,supervisor_finish,LANE_SECONDS
from lab.trust_basin_campaign.controls import controls


def release(root,kind,specs,submit):
    try:
        return submit(root,kind,specs)
    except Exception:
        if not (root/location(kind)/'attempt.json').exists():
            raise
        # An ambiguous recorded attempt is observed by exact nonce, never resubmitted.
        return None


def execute(root,*,control_loader=controls,submit=admit,observer=settle,
            qualify_gate=qualify,terminal_gate=verified_terminal,wall=time.time,env=None,user=None):
    os.umask(0o077)
    root=Path(root).resolve(strict=True)
    manifest,plan,specs=control_loader(root)
    source=manifest['source_sha256']
    kind='W1-manager'
    env=os.environ if env is None else env
    user=pwd.getpwuid(os.getuid()).pw_name if user is None else user
    job=env.get('SLURM_JOB_ID','')
    expected=dict(SLURM_CLUSTER_NAME=plan['target']['cluster'],SLURM_JOB_ACCOUNT=plan['target']['account'],
        SLURM_JOB_PARTITION=plan['target']['partition'],SLURM_NTASKS='1',
        SLURM_CPUS_PER_TASK='1',SLURM_MEM_PER_NODE='4096')
    if (not job.isdigit() or user!=plan['target']['user'] or env.get('SLURM_JOB_GPUS') not in (None,'')
            or any(env.get(k)!=v for k,v in expected.items())
            or read(root/location(kind)/'identity.json')!=specs[kind].identity(job)):
        raise ValueError('own exact CPU-only manager allocation differs')
    state=root/location(kind)/'driver'
    state.mkdir(parents=True,mode=0o700,exist_ok=True)
    if any(state.iterdir()):
        raise FileExistsError('manager already contains execution evidence')
    started=wall()
    finish=supervisor_finish(started)
    save(state/'started.json',dict(source_sha256=source,job_id=job,at=started,
                                  supervisor_finish_wall=finish))
    try:
        latest=min(epoch(plan['waves']['W1']['slots']['P0']['latest_start']),finish-LANE_SECONDS)
        if wall()+240 >= latest:
            raise TimeoutError('infrastructure and complete lane cannot fit')
        release(root,'W1-infra',specs,submit)
        infra=observer(root,'W1-infra',specs)
        if infra['status']!='success':
            raise RuntimeError('own infrastructure failed; science denied')
        qualify_gate(root,'W1',specs,source)
        control_loader(root)
        if wall() >= latest:
            raise TimeoutError('full-lane admission cutoff passed')
        release(root,'W1-P0',specs,submit)
        row=observer(root,'W1-P0',specs)
        terminal_gate(root,'W1-P0',specs['W1-P0'],row)
        result=read(root/location('W1-P0')/'driver/complete.json')
        if result.get('status')!='validated' or result.get('source_sha256')!=source:
            raise ValueError('own scientific closure differs')
        receipt=dict(status='validated',source_sha256=source,job_id=job,
            failed_lanes=[],objective_evaluations=0,at=wall())
        save(state/'complete.json',receipt)
        return receipt
    except BaseException as error:
        save(state/'failed.json',dict(status='failed',source_sha256=source,job_id=job,
            error=f'{type(error).__name__}: {error}',automatic_replacements=False))
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--wave',choices=('W1',),default='W1')
    execute(parser.parse_args().root)
