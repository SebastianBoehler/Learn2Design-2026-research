"""One allocated GPU owns qualification and nine full scientific stages."""
import argparse
import os
from pathlib import Path
import pwd
import signal
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.campaigns.slurm_control_store import ensure_private_directory
from lab.round3_campaign.driver import run_commands
from lab.final_round_campaign.driver import gate
from lab.gradient_de_campaign.contract import epoch,location,read,save,digest,supervisor_finish
from lab.gradient_de_campaign.controls import controls


def run_stage(root,state,row,finish_wall,finish_mono,runner,wall,mono):
    start = mono()
    worker_cap,validation_cap = row['participant_runtime_cap_seconds'],row['validation_runtime_cap_seconds']
    end = start+worker_cap+validation_cap
    if end > finish_mono or wall()+worker_cap+validation_cap > finish_wall:
        raise TimeoutError('complete registered stage cannot fit')
    args = ['--root',str(root),'--assignment',str(root/f"assignments/{row['arm']}.json"),
            '--output',str(root/f"results/{row['arm']}")]
    scripts = root/'repo/lab/final_round_campaign'
    clock = f'{worker_cap//3600:02}:{worker_cap%3600//60:02}:{worker_cap%60:02}'
    command = ['srun','--exclusive','--exact','--nodes=1','--ntasks=1','--cpus-per-task=4',
        '--cpu-bind=threads','--gpus-per-task=1','--gpu-bind=none','--mem=32G',
        '--kill-on-bad-exit=1','--wait=10','--time='+clock,sys.executable,'-I','-B',
        str(scripts/'worker.py'),*args]
    prefix = state/row['arm']
    worker_end = start+worker_cap
    runner([(command,prefix.with_suffix('.out'),prefix.with_suffix('.err'))],worker_end,
        min(finish_wall,wall()+worker_end-mono()),(end,min(finish_wall,wall()+end-mono())))
    if mono() >= end or wall() >= finish_wall:
        raise TimeoutError('own validation deadline passed')
    output = prefix.with_suffix('.validation.json')
    validation_end = min(end,mono()+validation_cap)
    runner([([sys.executable,'-I','-B',str(root/'repo/lab/gradient_de_validation.py'),*args],output,
             prefix.with_suffix('.validation.err'))],validation_end,
           min(finish_wall,wall()+validation_end-mono()))
    return read(output),mono()-start


def allocation(root,kind,plan,spec,source,env,user):
    expected = dict(SLURM_CLUSTER_NAME=plan['target']['cluster'],
        SLURM_JOB_ACCOUNT=plan['target']['account'],SLURM_JOB_PARTITION=plan['target']['partition'],
        SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='4',SLURM_MEM_PER_NODE='32768')
    job = env.get('SLURM_JOB_ID','')
    gpus = env.get('SLURM_JOB_GPUS','').split(',')
    identity = read(root/location(kind)/'identity.json')
    if (not job.isdigit() or user != plan['target']['user'] or len(gpus)!=1 or not gpus[0]
            or any(env.get(k)!=v for k,v in expected.items())
            or identity != spec.identity(job) or identity['source_sha256'] != source):
        raise ValueError('own exact GPU allocation differs')
    return job,identity


def execute(root,wave,slot,*,control_loader=controls,runner=run_commands,
            wall=time.time,mono=time.monotonic,env=None,user=None):
    os.umask(0o077)
    root = Path(root).resolve(strict=True)
    manifest,plan,specs = control_loader(root)
    source,kind = manifest['source_sha256'],wave+'-'+slot
    item,lane = plan['waves'][wave],plan['waves'][wave]['slots'][slot]
    job,identity = allocation(root,kind,plan,specs[kind],source,
        os.environ if env is None else env,pwd.getpwuid(os.getuid()).pw_name if user is None else user)
    state = root/location(kind)/'driver'
    ensure_private_directory(state)
    if any(state.iterdir()):
        raise FileExistsError('own driver evidence already exists')
    started,start_mono = wall(),mono()
    save(state/'started.json',dict(source_sha256=source,job_id=job,kind=kind,at=started))
    dispatched = False
    try:
        if started > epoch(lane['latest_start']):
            raise TimeoutError('own complete-lane admission cutoff passed')
        manager = read(root/location(wave+'-manager')/'driver/started.json')
        if (manager.get('source_sha256') != source
                or manager.get('supervisor_finish_wall') != supervisor_finish(manager['at'])
                or manager.get('job_id') != read(root/location(wave+'-manager')/'identity.json')['job_id']):
            raise ValueError('own actual CPU supervisor lifetime proof differs')
        finish_wall = min(epoch(item['finish_by']),manager['supervisor_finish_wall'])
        if started+lane['allocation_seconds'] > finish_wall:
            raise TimeoutError('complete lane cannot fit actual CPU supervisor lifetime')
        finish_mono = start_mono+lane['allocation_seconds']
        infra = root/location(wave+'-infra')/'qualification.json'
        proof = read(infra)
        if proof.get('status')!='validated' or proof.get('source_sha256')!=source:
            raise ValueError('own infrastructure gate differs')
        infrastructure_sha = digest(infra)
        receipts,compatibility = [],None
        for name in lane['sequence']:
            row = read(root/f'assignments/{name}.json')
            if (row != plan['assignments'][name] or control_loader(root)[0] != manifest
                    or read(root/location(kind)/'identity.json') != identity
                    or digest(infra) != infrastructure_sha):
                raise ValueError('own frozen input/identity changed')
            dispatched = True
            receipt,elapsed = run_stage(root,state,row,finish_wall,finish_mono,runner,wall,mono)
            compatibility = gate(receipt,source,job,row,compatibility)
            save(root/f"results/{name}/validation.json",receipt)
            save(state/(name+'.complete.json'),dict(status='validated',source_sha256=source,
                assignment=row,validation=receipt,elapsed_seconds=elapsed))
            receipts.append(receipt)
        save(state/'complete.json',dict(status='validated',source_sha256=source,job_id=job,
            kind=kind,arms=receipts,elapsed_seconds=mono()-start_mono,
            files={p.name:digest(p) for p in state.iterdir() if p.is_file()}))
    except BaseException as error:
        save(state/('failed.json' if dispatched else 'not-run.json'),dict(status='failed',
            source_sha256=source,job_id=job,error=f'{type(error).__name__}: {error}'))
        raise


if __name__=='__main__':
    def interrupted(signum,frame):
        raise InterruptedError('driver signal '+str(signum))
    signal.signal(signal.SIGTERM,interrupted)
    signal.signal(signal.SIGINT,interrupted)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--wave',required=True)
    parser.add_argument('--slot',required=True)
    args=parser.parse_args()
    execute(args.root,args.wave,args.slot)
