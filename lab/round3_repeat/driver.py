"""One full repeated arm, source-bound and admitted before the deadline buffer."""
import argparse
import os
from pathlib import Path
import pwd
import signal
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.round3_campaign.driver import read, verify_source, require_time, epoch, run_commands, save
from lab.campaigns.slurm_control_store import ensure_private_directory

CAMPAIGN = 'ROUND3-REPEAT-20260930'
ARMS = ('F1repeat-N', 'F1repeat-R', 'F3repeat-N', 'F3repeat-R')


def admit(root, arm, manifest, env, user):
    plan = read(root / 'repeat-plan.json')
    authority = read(root / 'repeat-authorization.json')
    if (arm not in ARMS or plan['campaign'] != CAMPAIGN
            or plan['arms'] != list(ARMS) or plan['allocation_seconds'] != 16800
            or plan['max_allocated_gpu_seconds'] != 67440
            or plan['max_concurrent_gpus'] != 4):
        raise ValueError('repeat campaign contract differs')
    expected = dict(campaign=CAMPAIGN, source_sha256=manifest['source_sha256'],
                    authorized=True, arms=list(ARMS), max_concurrent_gpus=4,
                    max_allocated_gpu_seconds=67440)
    if any(authority.get(k) != v for k, v in expected.items()):
        raise ValueError('repeat source authority differs')
    target = plan['target']
    expected_env = dict(SLURM_CLUSTER_NAME='galvani', SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani', SLURM_NTASKS='1',
        SLURM_CPUS_PER_TASK='4', SLURM_MEM_PER_NODE='32768')
    if user != 'gfh527' or any(env.get(k) != v for k, v in expected_env.items()):
        raise ValueError('repeat allocation identity/resources differ')
    if target != dict(cluster='galvani', user='gfh527', account='gehler',
                      partition='a100-galvani', qos='normal', ssh_alias='mlcloud-galvani'):
        raise ValueError('repeat target differs')
    job, gpu = env.get('SLURM_JOB_ID', ''), env.get('SLURM_JOB_GPUS', '')
    if not job.isdigit() or not gpu or len(gpu.split(',')) != 1:
        raise ValueError('repeat needs an exact job and one GPU')
    lane = root / 'lanes' / arm
    identity, spec = read(lane / 'identity.json'), read(lane / 'control/spec.json')
    expected = dict(job_id=job, experiment=CAMPAIGN, source_sha256=manifest['source_sha256'],
        nodes=1, tasks=1, gpus=1, cpus=4, memory='32G', time_limit='04:40:00',
        result_path=str(lane / 'driver/complete.json'),
        **{k: target[k] for k in ('cluster', 'user', 'account', 'partition', 'qos')})
    if (any(identity.get(k) != v for k, v in expected.items()) or
            any(identity.get(k) != spec.get(k) for k in ('task_id', 'submission_nonce', 'script_sha256'))):
        raise ValueError('repeat controller binding differs')
    assignment = read(root / f'assignments/{arm}.json')
    if assignment != plan['assignments'][arm]:
        raise ValueError('repeat assignment differs')
    return plan, lane, identity, assignment


def execute(root, arm, *, runner=run_commands, wall=time.time, mono=time.monotonic,
            env=None, user=None):
    started, origin = wall(), mono()
    root = Path(root).resolve(strict=True)
    manifest = verify_source(root)
    plan, lane, identity, assigned = admit(root, arm, manifest,
        os.environ if env is None else env,
        pwd.getpwuid(os.getuid()).pw_name if user is None else user)
    state = lane / 'driver'
    ensure_private_directory(state)
    if any(state.iterdir()):
        raise FileExistsError('repeat driver already contains evidence')
    save(state / 'started.json', dict(job_id=identity['job_id'], arm=arm,
                                    source_sha256=manifest['source_sha256'], started_at=started))
    dispatched = False
    try:
        end_wall = min(started + 16800, epoch(plan['validation_latest']))
        end_mono = origin + end_wall - started
        require_time(wall, mono, epoch(plan['latest_start']), end_mono, 'repeat start')
        if end_wall - started < 16800:
            raise TimeoutError('insufficient room for complete repeat and validation')
        args = ['--root', str(root), '--assignment', str(root / f'assignments/{arm}.json'),
                '--output', str(root / f'results/{arm}')]
        worker_end = min(origin + 16200, end_mono - 600)
        worker_wall = min(started + 16200, end_wall - 600)
        command = ['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
            '--cpus-per-task=4', '--cpu-bind=threads', '--gpus-per-task=1', '--mem=32G',
            '--gpu-bind=single:1', '--kill-on-bad-exit=1', '--wait=10', '--time=04:30:00',
            sys.executable, '-I', '-B', str(root / 'repo/lab/round3_campaign/worker.py'), *args]
        dispatched = True
        runner([(command, state / 'worker.out', state / 'worker.err')],
               worker_end, worker_wall, (end_mono, end_wall))
        require_time(wall, mono, end_wall, end_mono, 'repeat validation')
        if verify_source(root) != manifest or read(lane / 'identity.json') != identity:
            raise ValueError('repeat source or controller changed')
        check = [sys.executable, '-I', '-B', str(root / 'repo/lab/round3_campaign/validation.py'), *args]
        path = state / 'validation.json'
        runner([(check, path, state / 'validation.err')], end_mono, end_wall)
        row = read(path)
        expected = dict(status='validated', arm=arm, method=assigned['method'],
                        job_id=identity['job_id'], source_sha256=manifest['source_sha256'],
                        zip_sha256=assigned['package_sha256'])
        if any(row.get(k) != v for k, v in expected.items()):
            raise ValueError('repeat scientific validation differs')
        require_time(wall, mono, end_wall, end_mono, 'repeat completion')
        save(state / 'complete.json', dict(status='validated', arm=arm,
             job_id=identity['job_id'], source_sha256=manifest['source_sha256'], validation=row))
    except BaseException as error:
        save(state / ('failed.json' if dispatched else 'not-run.json'), dict(
            status='failed' if dispatched else 'not_run', job_id=identity['job_id'],
            arm=arm, source_sha256=manifest['source_sha256'], error=f'{type(error).__name__}: {error}'))
        raise


if __name__ == '__main__':
    def interrupted(signum, frame):
        raise InterruptedError('repeat driver received signal ' + str(signum))
    signal.signal(signal.SIGTERM, interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--arm', choices=ARMS, required=True)
    args = parser.parse_args()
    execute(args.root, args.arm)
