"""One independently scheduled A100 lane, with on-node validation between arms."""
import argparse
import os
from pathlib import Path
import pwd
import signal
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.campaigns.slurm_control_store import ensure_private_directory
from lab.round3_campaign.driver import (
    CAMPAIGN, METHODS, assignment, epoch, read, require_time, run_commands, save,
    verify_source,
)


def admit(root, method, plan, source, env, user):
    if method not in METHODS or plan.get('execution_model') != 'independent_lanes':
        raise ValueError('expected one frozen independent lane')
    if (plan['campaign'] != CAMPAIGN or plan['comparison_methods'] != list(METHODS)
            or plan['resources']['independent_lanes'] != dict(
                count=3, gpus_per_lane=1, cpus_per_lane=4,
                memory_gib_per_lane=32, seconds_per_lane=35100)
            or plan['resources']['retries'] != 0 or plan['resources']['replacement_arms'] != 0):
        raise ValueError('independent lane resource contract differs')
    authority = read(root / 'authorization.json')
    expected = dict(campaign=CAMPAIGN, source_sha256=source, authorized=True,
                    max_concurrent_gpus=3, max_allocated_gpu_seconds=105600,
                    execution_model='independent_lanes', methods=list(METHODS))
    if any(authority.get(k) != v for k, v in expected.items()):
        raise ValueError('exact independent lane authorization is absent')
    target = plan['target']
    required = dict(SLURM_CLUSTER_NAME=target['cluster'],
        SLURM_JOB_ACCOUNT=target['account'], SLURM_JOB_PARTITION=target['partition'],
        SLURM_NTASKS='1', SLURM_CPUS_PER_TASK='4', SLURM_MEM_PER_NODE=str(32 * 1024))
    if user != target['user'] or any(env.get(k) != v for k, v in required.items()):
        raise ValueError('lane allocation identity/resources differ')
    job = env.get('SLURM_JOB_ID', '')
    if not job.isdigit() or len(env.get('SLURM_JOB_GPUS', '').split(',')) != 1 or not env.get('SLURM_JOB_GPUS'):
        raise ValueError('lane requires one allocated GPU and an exact job ID')
    lane = root / 'lanes' / method
    identity = read(lane / 'identity.json')
    expected = dict(schema='learn2design.slurm-identity.v1', source_sha256=source,
        job_id=job, nodes=1, tasks=1, gpus=1, cpus=4, memory='32G', time_limit='09:45:00',
        experiment=CAMPAIGN, result_path=str(lane / 'driver/complete.json'),
        **{k: target[k] for k in ('cluster', 'user', 'account', 'partition', 'qos')})
    if any(identity.get(k) != v for k, v in expected.items()):
        raise ValueError('lane controller identity differs')
    spec = read(lane / 'control/spec.json')
    if (identity['task_id'] != spec['task_id'] or identity['submission_nonce'] != spec['submission_nonce']
            or identity['script_sha256'] != spec['script_sha256']):
        raise ValueError('lane control binding differs')
    return lane, identity


def gate(row, assigned, source, job, signature, gpu):
    expected = dict(status='validated', arm=assigned['arm'], method=assigned['method'],
                    source_sha256=source, job_id=job, zip_sha256=assigned['package_sha256'])
    if any(row.get(k) != v for k, v in expected.items()):
        raise ValueError('lane scientific validation/identity failed')
    observed = row.get('runtime_compatibility_sha256')
    if (not isinstance(observed, str) or len(observed) != 64
            or (signature is not None and observed != signature)):
        raise ValueError('runtime compatibility changed within lane')
    if not row.get('gpu_uuid') or not row.get('step_id') or (gpu is not None and row['gpu_uuid'] != gpu):
        raise ValueError('lane GPU or step identity differs')
    return observed, row['gpu_uuid']


def execute(root, method, *, runner=run_commands, wall=time.time, mono=time.monotonic,
            env=None, user=None):
    started, start_mono = wall(), mono()
    root = Path(root).resolve(strict=True)
    manifest, plan = verify_source(root), read(root / 'plan.json')
    if 'repo/lab/round3_campaign/lane_driver.py' not in manifest['files']:
        raise ValueError('lane driver is absent from frozen source')
    source = manifest['source_sha256']
    lane, identity = admit(root, method, plan, source, os.environ if env is None else env,
        pwd.getpwuid(os.getuid()).pw_name if user is None else user)
    job = identity['job_id']
    rows = [assignment(root, plan, manifest, stage, method) for stage in ('mechanics', 'F1', 'F2')]
    schedule = plan['schedule']
    end_wall = min(started + 35100, epoch(schedule['cluster_validation_latest']))
    end_mono = start_mono + end_wall - started
    state = lane / 'driver'
    ensure_private_directory(state)
    if any(state.iterdir()):
        raise FileExistsError('lane driver already contains evidence')
    save(state / 'started.json', dict(source_sha256=source, job_id=job,
                                    method=method, started_at=started))
    dispatched = False
    try:
        require_time(wall, mono, epoch(schedule['bundle_latest_start']), end_mono, 'lane start')
        if end_wall - started < 35100:
            raise TimeoutError('insufficient room for the full lane allocation')
        signature = gpu = None
        for row, worker_cap, validation_cap in zip(rows, (1500, 16200, 16200), (300, 300, 600)):
            if verify_source(root) != manifest or read(lane / 'identity.json') != identity:
                raise ValueError('lane source or controller identity changed')
            phase_end = min(end_mono, mono() + worker_cap + validation_cap)
            worker_end = min(phase_end - validation_cap, mono() + worker_cap)
            name = row['arm']
            args = ['--root', str(root), '--assignment', str(root / f'assignments/{name}.json'),
                    '--output', str(root / f'results/{name}')]
            seconds = max(1, int(worker_end - mono()))
            slurm_time = f'{seconds // 3600:02}:{seconds % 3600 // 60:02}:{seconds % 60:02}'
            argv = ['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
                '--cpus-per-task=4', '--cpu-bind=threads', '--gpus-per-task=1', '--mem=32G',
                '--gpu-bind=single:1', '--kill-on-bad-exit=1', '--wait=10', '--time=' + slurm_time,
                sys.executable, '-I', '-B', str(root / 'repo/lab/round3_campaign/worker.py'), *args]
            worker_wall = min(end_wall, wall() + max(0, worker_end - mono()))
            cleanup = (phase_end, min(end_wall, wall() + max(0, phase_end - mono())))
            dispatched = True
            runner([(argv, state / f'{name}.out', state / f'{name}.err')],
                   worker_end, worker_wall, cleanup)
            require_time(wall, mono, end_wall, phase_end, name + ' validation')
            validation_end = min(phase_end, mono() + validation_cap)
            validation_wall = min(end_wall, wall() + max(0, validation_end - mono()))
            path = state / f'{name}.validation.json'
            check = [sys.executable, '-I', '-B',
                     str(root / 'repo/lab/round3_campaign/validation.py'), *args]
            runner([(check, path, state / f'{name}.validation.err')], validation_end, validation_wall)
            receipt = read(path)
            signature, gpu = gate(receipt, row, source, job, signature, gpu)
            require_time(wall, mono, validation_wall, validation_end, name + ' completion')
            save(state / f'{name}.json', receipt)
        save(state / 'complete.json', dict(status='validated', source_sha256=source,
             job_id=job, method=method, arms=[r['arm'] for r in rows],
             elapsed_seconds=mono() - start_mono, runtime_compatibility_sha256=signature))
    except BaseException as error:
        save(state / ('failed.json' if dispatched else 'not-run.json'),
             dict(status='failed' if dispatched else 'not_run', source_sha256=source,
                  job_id=job, method=method, error=f'{type(error).__name__}: {error}'))
        raise


if __name__ == '__main__':
    def interrupted(signum, frame):
        raise InterruptedError('lane driver received signal ' + str(signum))
    signal.signal(signal.SIGTERM, interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--method', choices=METHODS, required=True)
    args = parser.parse_args()
    execute(args.root, args.method)
