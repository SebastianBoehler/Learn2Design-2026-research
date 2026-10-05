"""One allocation, one independent lane, bounded on-node workers and validation."""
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
from lab.native_refine_overnight.deployment import controls, digest, read, verify_source


def epoch(value):
    return datetime.fromisoformat(value).timestamp()


def allocation(plan, env, user, method, stage, spec, source, root):
    target = plan['target']
    required = dict(SLURM_CLUSTER_NAME=target['cluster'], SLURM_JOB_ACCOUNT=target['account'],
        SLURM_JOB_PARTITION=target['partition'], SLURM_NTASKS='1',
        SLURM_CPUS_PER_TASK='4', SLURM_MEM_PER_NODE=str(32 * 1024))
    if user != target['user'] or any(env.get(k) != v for k, v in required.items()):
        raise ValueError('independent allocation identity/resources differ')
    job = env.get('SLURM_JOB_ID', '')
    if (not job.isdigit() or not env.get('SLURM_JOB_GPUS')
            or len(env['SLURM_JOB_GPUS'].split(',')) != 1):
        raise ValueError('driver requires one exact allocated GPU and numeric job')
    directory = root / 'lanes' / f'{stage}-{method}'
    identity = read(directory / 'identity.json')
    if identity != spec.identity(job) or identity['source_sha256'] != source:
        raise ValueError('own durable controller identity differs')
    return job, identity


def assignment(root, plan, manifest, case, method):
    arm = f'{case}-{method}'
    row = read(root / f'assignments/{arm}.json')
    if (row != plan['assignments'][arm] or row['method'] != method
            or row['package_sha256'] != manifest['files'][f'packages/{method}.zip']):
        raise ValueError('assignment differs from frozen registry: ' + arm)
    return row


def gate(row, source, job, planned, compatibility=None):
    if (row.get('status') != 'validated' or row.get('source_sha256') != source
            or str(row.get('job_id')) != job or row.get('arm') != planned['arm']
            or row.get('method') != planned['method']
            or row.get('zip_sha256') != planned['package_sha256']):
        raise ValueError('own scientific validation/identity failed')
    signature = row.get('runtime_compatibility_sha256')
    if (not isinstance(signature, str) or len(signature) != 64
            or compatibility is not None and signature != compatibility):
        raise ValueError('own runtime compatibility changed between cases')
    return signature


def run_stage(root, state, row, worker_cap, validation_cap, finish_wall, finish_mono,
              runner, wall, mono):
    start = mono()
    end = min(finish_mono, start + worker_cap + validation_cap)
    worker_end = end - validation_cap
    if worker_end - start < worker_cap - 1:
        raise TimeoutError('insufficient time for complete registered participant cap')
    args = ['--root', str(root), '--assignment', str(root / f"assignments/{row['arm']}.json"),
            '--output', str(root / f"results/{row['arm']}")]
    script_root = root / 'repo/lab/native_refine_overnight'
    clock = f'{worker_cap // 3600:02}:{worker_cap % 3600 // 60:02}:{worker_cap % 60:02}'
    argv = ['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
        '--cpus-per-task=4', '--cpu-bind=threads', '--gpus-per-task=1', '--mem=32G',
        '--gpu-bind=single:1', '--kill-on-bad-exit=1', '--wait=10', '--time=' + clock,
        sys.executable, '-I', '-B', str(script_root / 'worker.py'), *args]
    prefix = state / row['arm']
    worker_wall = min(finish_wall, wall() + worker_end - mono())
    runner([(argv, prefix.with_suffix('.out'), prefix.with_suffix('.err'))],
           worker_end, worker_wall, (end, min(finish_wall, wall() + end - mono())))
    if mono() >= end or wall() >= finish_wall:
        raise TimeoutError('validation deadline passed')
    out = prefix.with_suffix('.validation.json')
    command = [sys.executable, '-I', '-B', str(script_root / 'validation.py'), *args]
    runner([(command, out, prefix.with_suffix('.validation.err'))], end,
           min(finish_wall, wall() + end - mono()))
    receipt = read(out)
    return receipt, mono() - start


def execute(root, method, stage, *, runner=run_commands, wall=time.time,
            mono=time.monotonic, env=None, user=None):
    root = Path(root).resolve(strict=True)
    if method not in ('N', 'NR') or stage not in ('mechanics', 'science'):
        raise ValueError('unknown independent lane')
    manifest, plan, specs = controls(root)
    source = manifest['source_sha256']
    environment = os.environ if env is None else env
    who = pwd.getpwuid(os.getuid()).pw_name if user is None else user
    job, identity = allocation(plan, environment, who, method, stage,
                               specs[f'{stage}-{method}'], source, root)
    started, start_mono = wall(), mono()
    finish_wall = epoch(plan['schedule']['cluster_validation_finish_by'])
    allowance = 1500 if stage == 'mechanics' else 50400
    finish_mono = start_mono + min(allowance, finish_wall - started)
    state = root / 'lanes' / f'{stage}-{method}' / 'driver'
    ensure_private_directory(state)
    if any(state.iterdir()):
        raise FileExistsError('own lane already contains driver evidence')
    save(state / 'started.json', dict(source_sha256=source, job_id=job,
        method=method, stage=stage, started_at=started))
    cases = ['mechanics'] if stage == 'mechanics' else plan['schedule']['lane_sequence']
    rows = [assignment(root, plan, manifest, case, method) for case in cases]
    dispatched = False
    try:
        if stage == 'science' and started > epoch(plan['schedule']['science_latest_start']):
            raise TimeoutError('full science allocation started after frozen cutoff')
        if stage == 'science' and finish_mono - start_mono < allowance - 1:
            raise TimeoutError('insufficient time for complete independent science schedule')
        compatibility = None
        receipts = []
        for row in rows:
            if verify_source(root) != manifest:
                raise ValueError('frozen source changed between own cases')
            if read(root / 'lanes' / f'{stage}-{method}' / 'identity.json') != identity:
                raise ValueError('own controller identity changed between cases')
            dispatched = True
            worker_cap, validation_cap = (1200, 300) if stage == 'mechanics' else (16200, 600)
            receipt, elapsed = run_stage(root, state, row, worker_cap, validation_cap,
                finish_wall, finish_mono, runner, wall, mono)
            compatibility = gate(receipt, source, job, row, compatibility)
            save(root / f"results/{row['arm']}/validation.json", receipt)
            save(state / f"{row['arm']}.complete.json", dict(status='validated',
                source_sha256=source, assignment=row, validation=receipt, elapsed_seconds=elapsed))
            receipts.append(receipt)
        names = [p.name for p in state.iterdir() if p.is_file()]
        save(state / 'complete.json', dict(status='validated', source_sha256=source,
            job_id=job, method=method, stage=stage, arms=receipts,
            elapsed_seconds=mono() - start_mono,
            files={name: digest(state / name) for name in sorted(names)}))
    except BaseException as error:
        save(state / ('failed.json' if dispatched else 'not-run.json'), dict(
            status='failed' if dispatched else 'not_run', source_sha256=source,
            job_id=job, method=method, stage=stage,
            error=f'{type(error).__name__}: {error}'))
        raise


if __name__ == '__main__':
    def interrupted(signum, frame):
        raise InterruptedError('driver received signal ' + str(signum))
    signal.signal(signal.SIGTERM, interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--method', choices=('N', 'NR'), required=True)
    parser.add_argument('--stage', choices=('mechanics', 'science'), required=True)
    options = parser.parse_args()
    execute(options.root, options.method, options.stage)
