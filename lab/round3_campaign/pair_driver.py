"""One additional Galvani allocation comparing exact N/R packages on F3."""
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
    CAMPAIGN, assignment, epoch, read, require_time, run_commands, save, verify_source,
)
from lab.round3_campaign.lane_driver import gate


def approved(root):
    manifest, plan = verify_source(root), read(root / 'plan.json')
    target = plan['target']
    expected = dict(ssh_alias='mlcloud-galvani', cluster='galvani', user='gfh527',
                    account='gehler', partition='a100-galvani', qos='normal')
    if any(target.get(k) != v for k, v in expected.items()):
        raise ValueError('supplemental Galvani target differs')
    if target.get('exclude_node') != 'galvani-cn213':
        raise ValueError('supplement must exclude the failed device-visibility node')
    pair = plan.get('supplement')
    if pair != dict(arms=['F3-N', 'F3-R'], lane_seconds=33300,
                    infrastructure_seconds=240, max_gpu_seconds=36000,
                    max_concurrent_gpus=4, retries=0):
        raise ValueError('supplemental pair resource/order contract differs')
    auth = read(root / 'authorization.json')
    required = dict(campaign=CAMPAIGN, source_sha256=manifest['source_sha256'],
                    authorized=True, execution_model='supplemental_pair',
                    max_concurrent_gpus=4, additional_max_gpu_seconds=36000,
                    arms=pair['arms'])
    if any(auth.get(k) != v for k, v in required.items()):
        raise ValueError('source-bound fourth-lane authorization is absent')
    if 'repo/lab/round3_campaign/pair_driver.py' not in manifest['files']:
        raise ValueError('pair driver is absent from frozen source')
    rows = [assignment(root, plan, manifest, 'F3', m) for m in ('N', 'R')]
    if any(rows[0][k] != rows[1][k] for k in
           ('case', 'topology_seed', 'optimizer_seed', 'base_hash', 'budget_seconds', 'stop_seconds')):
        raise ValueError('F3 pair context, seeds or horizons differ')
    if rows[0]['topology_seed'] != 538265998 or rows[0]['optimizer_seed'] != 929103:
        raise ValueError('previously drawn F3 seeds differ')
    return manifest, plan, rows


def admit(root, plan, source, env, user):
    target = plan['target']
    expected = dict(SLURM_CLUSTER_NAME='galvani', SLURM_JOB_ACCOUNT='gehler',
                    SLURM_JOB_PARTITION='a100-galvani', SLURM_NTASKS='1',
                    SLURM_CPUS_PER_TASK='4', SLURM_MEM_PER_NODE=str(32 * 1024))
    if user != target['user'] or any(env.get(k) != v for k, v in expected.items()):
        raise ValueError('supplemental allocation identity/resources differ')
    job, gpu = env.get('SLURM_JOB_ID', ''), env.get('SLURM_JOB_GPUS', '')
    if not job.isdigit() or not gpu or len(gpu.split(',')) != 1:
        raise ValueError('supplement requires one GPU and an exact job ID')
    identity = read(root / 'pair/identity.json')
    spec = read(root / 'pair/control/spec.json')
    required = dict(schema='learn2design.slurm-identity.v1', source_sha256=source,
                    job_id=job, experiment=CAMPAIGN, nodes=1, tasks=1, gpus=1,
                    cpus=4, memory='32G', time_limit='09:15:00',
                    result_path=str(root / 'pair/driver/complete.json'),
                    **{k: target[k] for k in ('cluster', 'user', 'account', 'partition', 'qos')})
    if (any(identity.get(k) != v for k, v in required.items())
            or any(identity[k] != spec[k] for k in ('task_id', 'submission_nonce', 'script_sha256'))):
        raise ValueError('supplemental controller identity differs')
    return identity


def execute(root, *, runner=run_commands, wall=time.time, mono=time.monotonic,
            env=None, user=None):
    started, origin = wall(), mono()
    root = Path(root).resolve(strict=True)
    manifest, plan, rows = approved(root)
    source = manifest['source_sha256']
    identity = admit(root, plan, source, os.environ if env is None else env,
                     pwd.getpwuid(os.getuid()).pw_name if user is None else user)
    job = identity['job_id']
    end_wall = min(started + 33300, epoch(plan['schedule']['cluster_validation_latest']))
    end_mono = origin + end_wall - started
    state = root / 'pair/driver'
    ensure_private_directory(state)
    if any(state.iterdir()):
        raise FileExistsError('supplement driver already contains evidence')
    save(state / 'started.json', dict(source_sha256=source, job_id=job,
                                    arms=[r['arm'] for r in rows], started_at=started))
    dispatched = False
    try:
        require_time(wall, mono, epoch(plan['schedule']['bundle_latest_start']), end_mono, 'pair start')
        if end_wall - started < 33300:
            raise TimeoutError('insufficient room for both complete arms')
        signature = gpu = None
        for row, validation_cap in zip(rows, (300, 600), strict=True):
            if verify_source(root) != manifest or read(root / 'pair/identity.json') != identity:
                raise ValueError('supplement source or allocation changed')
            phase_end = min(end_mono, mono() + 16200 + validation_cap)
            worker_end = phase_end - validation_cap
            name = row['arm']
            args = ['--root', str(root), '--assignment', str(root / f'assignments/{name}.json'),
                    '--output', str(root / f'results/{name}')]
            argv = ['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
                    '--cpus-per-task=4', '--cpu-bind=threads', '--gpus-per-task=1',
                    '--mem=32G', '--gpu-bind=single:1', '--kill-on-bad-exit=1',
                    '--wait=10', '--time=04:30:00', sys.executable, '-I', '-B',
                    str(root / 'repo/lab/round3_campaign/worker.py'), *args]
            worker_wall = min(end_wall, wall() + worker_end - mono())
            cleanup = (phase_end, min(end_wall, wall() + phase_end - mono()))
            dispatched = True
            runner([(argv, state / f'{name}.out', state / f'{name}.err')],
                   worker_end, worker_wall, cleanup)
            require_time(wall, mono, end_wall, phase_end, name + ' validation')
            check = [sys.executable, '-I', '-B',
                     str(root / 'repo/lab/round3_campaign/validation.py'), *args]
            path = state / f'{name}.validation.json'
            validation_wall = min(end_wall, wall() + phase_end - mono())
            runner([(check, path, state / f'{name}.validation.err')], phase_end, validation_wall)
            receipt = read(path)
            signature, gpu = gate(receipt, row, source, job, signature, gpu)
            require_time(wall, mono, validation_wall, phase_end, name + ' completion')
            save(state / f'{name}.json', receipt)
        save(state / 'complete.json', dict(status='validated', source_sha256=source,
             job_id=job, arms=[r['arm'] for r in rows], elapsed_seconds=mono() - origin,
             runtime_compatibility_sha256=signature))
    except BaseException as error:
        save(state / ('failed.json' if dispatched else 'not-run.json'),
             dict(status='failed' if dispatched else 'not_run', source_sha256=source,
                  job_id=job, error=f'{type(error).__name__}: {error}'))
        raise


if __name__ == '__main__':
    def interrupted(signum, frame):
        raise InterruptedError('pair driver received signal ' + str(signum))
    signal.signal(signal.SIGTERM, interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    execute(parser.parse_args().root)
