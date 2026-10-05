"""Allocated replacement owns its infrastructure, qualification and three cases."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import pwd
import signal
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.final_round_replacement.deployment import controls,LANE_SECONDS,save,read
from lab.final_round_campaign.driver import allocation,gate,run_stage
from lab.round3_campaign.driver import run_commands
from lab.campaigns.slurm_control_store import ensure_private_directory


def execute(root,*,runner=run_commands,wall=time.time,mono=time.monotonic,env=None,user=None):
    root=Path(root).resolve(strict=True);m,p,specs=controls(root);source=m['source_sha256']
    job,identity=allocation(root,'SG',p,specs['SG'],source,os.environ if env is None else env,
        pwd.getpwuid(os.getuid()).pw_name if user is None else user)
    state=root/'lanes/SG/driver';ensure_private_directory(state)
    if any(state.iterdir()):raise FileExistsError('replacement already started')
    start=wall();started=mono();save(state/'started.json',dict(source_sha256=source,job_id=job,started_at=start))
    dispatched=False
    try:
        finish_wall=datetime.fromisoformat(p['schedule']['cluster_validation_finish_by']).timestamp()
        latest=datetime.fromisoformat(p['schedule']['allocation_latest_start']).timestamp()
        if start>latest or finish_wall-start<LANE_SECONDS:raise TimeoutError('full replacement admission expired')
        finish_mono=started+LANE_SECONDS
        ensure_private_directory(root/'infra')
        dispatched=True
        command=['srun','--exclusive','--exact','--nodes=1','--ntasks=1','--gpus-per-task=1',
            '--gpu-bind=single:1','--cpus-per-task=4','--cpu-bind=threads','--mem=32G',
            '--time=00:04:00','--kill-on-bad-exit=1','--wait=10',sys.executable,'-I','-B',
            str(root/'repo/lab/final_round_replacement/infra.py'),'--root',str(root)]
        runner([(command,state/'infra.out',state/'infra.err')],started+240,min(finish_wall,start+240))
        infra=read(root/'infra/qualification.json')
        if infra.get('source_sha256')!=source or infra.get('job_id')!=job or infra.get('status')!='validated':
            raise ValueError('own replacement infrastructure differs')
        compatibility=infra['runtime_compatibility_sha256'];receipts=[]
        for arm in p['lanes']['SG']['sequence']:
            if controls(root)[0]!=m or read(root/'lanes/SG/identity.json')!=identity:
                raise ValueError('replacement source/control changed')
            row=p['assignments'][arm]
            receipt,elapsed=run_stage(root,state,row,finish_wall,finish_mono,runner,wall,mono)
            compatibility=gate(receipt,source,job,row,compatibility)
            save(root/f'results/{arm}/validation.json',receipt)
            save(state/(arm+'.complete.json'),dict(status='validated',source_sha256=source,
                assignment=row,validation=receipt,elapsed_seconds=elapsed))
            receipts.append(receipt)
        save(state/'complete.json',dict(status='validated',source_sha256=source,job_id=job,
            lane='SGR',arms=receipts,elapsed_seconds=mono()-started))
    except BaseException as error:
        save(state/('failed.json' if dispatched else 'not-run.json'),dict(status='failed' if dispatched else 'not_run',
            source_sha256=source,job_id=job,error=f'{type(error).__name__}: {error}'))
        raise


if __name__=='__main__':
    def interrupted(signum,frame):raise InterruptedError('replacement driver signal '+str(signum))
    signal.signal(signal.SIGTERM,interrupted);signal.signal(signal.SIGINT,interrupted)
    os.umask(0o077);parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True)
    execute(parser.parse_args().root)
