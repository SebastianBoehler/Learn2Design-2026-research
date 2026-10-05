"""One allocated lane owns qualification, validation and all of its successors."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import pwd
import signal
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from lab.campaigns.slurm_control_store import ensure_private_directory
from lab.round3_campaign.driver import run_commands
from lab.final_round_campaign.validation import read, sha


LANES = ('N', 'SG', 'B', 'R2')
ALLOCATION_SECONDS = 68700


def epoch(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError('schedule timestamp requires a timezone')
    return stamp.timestamp()


def allocation(root, lane, plan, spec, source, env, user):
    target = plan['target']
    expected = dict(SLURM_CLUSTER_NAME=target['cluster'], SLURM_JOB_ACCOUNT=target['account'],
        SLURM_JOB_PARTITION=target['partition'], SLURM_NTASKS='1', SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE=str(32 * 1024))
    job = env.get('SLURM_JOB_ID', '')
    if user != target['user'] or any(env.get(k) != v for k,v in expected.items()):
        raise ValueError('own allocation identity/resources differ')
    gpus = env.get('SLURM_JOB_GPUS', '').split(',')
    if not job.isdigit() or len(gpus) != 1 or not gpus[0]:
        raise ValueError('own allocation requires exactly one GPU and numeric job')
    identity = read(root / 'lanes' / lane / 'identity.json')
    if identity != spec.identity(job) or identity['source_sha256'] != source:
        raise ValueError('own controller identity differs')
    return job, identity


def assignments(root, lane, plan, manifest):
    rows = []
    for name in plan['lanes'][lane]['sequence']:
        row = read(root / f'assignments/{name}.json')
        if (row != plan['assignments'][name] or row['arm'] != name
                or row['package_sha256'] != manifest['files'][f"packages/{row['method']}.zip"]):
            raise ValueError('own frozen assignment differs: ' + name)
        rows.append(row)
    qualifications = [row for row in rows if row['qualification']]
    science = [row for row in rows if not row['qualification']]
    if (not qualifications or len(science) != 4 or rows != qualifications + science
            or {r['method'] for r in qualifications} != {r['method'] for r in science}
            or sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds']
                   for r in qualifications) != 1500
            or any(r['participant_runtime_cap_seconds'] != 16200
                   or r['validation_runtime_cap_seconds'] != 600
                   or r['stop_seconds'] != 14400 for r in science)):
        raise ValueError('own complete qualification/science schedule differs')
    return rows


def gate(receipt, source, job, row, compatibility):
    expected = dict(status='validated', source_sha256=source, job_id=job,
        arm=row['arm'], method=row['method'], zip_sha256=row['package_sha256'],
        qualification=row['qualification'])
    if any(receipt.get(k) != v for k,v in expected.items()):
        raise ValueError('own scientific validation/identity failed')
    signature = receipt.get('runtime_compatibility_sha256')
    if (not isinstance(signature,str) or len(signature) != 64
            or compatibility is not None and signature != compatibility):
        raise ValueError('own runtime compatibility changed between stages')
    return signature


def run_stage(root, state, row, finish_wall, finish_mono, runner, wall, mono):
    start = mono()
    worker_cap = row['participant_runtime_cap_seconds']
    validation_cap = row['validation_runtime_cap_seconds']
    end = start + worker_cap + validation_cap
    if end > finish_mono or wall()+worker_cap+validation_cap > finish_wall:
        raise TimeoutError('insufficient time for complete registered stage')
    args = ['--root', str(root), '--assignment',str(root/f"assignments/{row['arm']}.json"),
            '--output',str(root/f"results/{row['arm']}")]
    scripts = root / 'repo/lab/final_round_campaign'
    clock = f'{worker_cap//3600:02}:{worker_cap%3600//60:02}:{worker_cap%60:02}'
    command = ['srun','--exclusive','--exact','--nodes=1','--ntasks=1',
        '--cpus-per-task=4','--cpu-bind=threads','--gpus-per-task=1','--mem=32G',
        '--gpu-bind=single:1','--kill-on-bad-exit=1','--wait=10','--time='+clock,
        sys.executable,'-I','-B',str(scripts/'worker.py'),*args]
    prefix = state / row['arm']
    worker_end = start + worker_cap
    runner([(command,prefix.with_suffix('.out'),prefix.with_suffix('.err'))],
           worker_end, min(finish_wall,wall()+worker_end-mono()),
           (end,min(finish_wall,wall()+end-mono())))
    if mono() >= end or wall() >= finish_wall:
        raise TimeoutError('own validation deadline passed')
    output = prefix.with_suffix('.validation.json')
    validator = [sys.executable,'-I','-B',str(scripts/'validation.py'),*args]
    validation_end = min(end, mono()+validation_cap)
    runner([(validator,output,prefix.with_suffix('.validation.err'))],
           validation_end,min(finish_wall,wall()+validation_end-mono()))
    return read(output), mono()-start


def execute(root, lane, *, runner=run_commands, wall=time.time, mono=time.monotonic,
            env=None, user=None, control_loader=None):
    if lane not in LANES:
        raise ValueError('unknown independent lane')
    if control_loader is None:
        from lab.final_round_campaign.deployment import controls
        control_loader = controls
    root = Path(root).resolve(strict=True)
    manifest, plan, specs = control_loader(root)
    source = manifest['source_sha256']
    job, identity = allocation(root,lane,plan,specs[lane],source,
        os.environ if env is None else env,
        pwd.getpwuid(os.getuid()).pw_name if user is None else user)
    state = root / 'lanes' / lane / 'driver'
    ensure_private_directory(state)
    if any(state.iterdir()):
        raise FileExistsError('own lane already contains driver evidence')
    started, start_mono = wall(), mono()
    save(state/'started.json',dict(source_sha256=source,job_id=job,lane=lane,started_at=started))
    dispatched = False
    try:
        if started > epoch(plan['schedule']['allocation_latest_start']):
            raise TimeoutError('own allocation started after frozen admission cutoff')
        finish_wall = epoch(plan['schedule']['cluster_validation_finish_by'])
        if finish_wall-started < ALLOCATION_SECONDS:
            raise TimeoutError('insufficient time for complete independent lane')
        finish_mono = start_mono + ALLOCATION_SECONDS
        infrastructure = root/'infra-smoke/qualification.json'
        receipt = read(infrastructure)
        if receipt.get('status') != 'validated' or receipt.get('source_sha256') != source:
            raise ValueError('frozen infrastructure qualification differs')
        infrastructure_sha = sha(infrastructure)
        rows = assignments(root,lane,plan,manifest)
        compatibility, receipts = None, []
        for row in rows:
            if control_loader(root)[0] != manifest:
                raise ValueError('frozen source changed between own stages')
            if read(root/'lanes'/lane/'identity.json') != identity or sha(infrastructure) != infrastructure_sha:
                raise ValueError('own controller or infrastructure identity changed')
            dispatched = True
            receipt, elapsed = run_stage(root,state,row,finish_wall,finish_mono,runner,wall,mono)
            compatibility = gate(receipt,source,job,row,compatibility)
            save(root/f"results/{row['arm']}/validation.json",receipt)
            save(state/f"{row['arm']}.complete.json",dict(status='validated',source_sha256=source,
                assignment=row,validation=receipt,elapsed_seconds=elapsed))
            receipts.append(receipt)
        names = sorted(p.name for p in state.iterdir() if p.is_file())
        save(state/'complete.json',dict(status='validated',source_sha256=source,job_id=job,
            lane=lane,arms=receipts,elapsed_seconds=mono()-start_mono,
            files={name:sha(state/name) for name in names}))
    except BaseException as error:
        save(state/('failed.json' if dispatched else 'not-run.json'),dict(
            status='failed' if dispatched else 'not_run',source_sha256=source,job_id=job,lane=lane,
            error=f'{type(error).__name__}: {error}'))
        raise


if __name__ == '__main__':
    def interrupted(signum, frame):
        raise InterruptedError('driver received signal '+str(signum))
    signal.signal(signal.SIGTERM,interrupted)
    signal.signal(signal.SIGINT,interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--lane',choices=LANES,required=True)
    args = parser.parse_args()
    execute(args.root,args.lane)
