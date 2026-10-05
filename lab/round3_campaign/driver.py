"""Compute-node validation barriers; no SSH, scheduler submissions or retries."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import pwd
import signal
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from lab.campaigns.slurm_control_store import ensure_private_directory

METHODS = ('S', 'N', 'R')
CAMPAIGN = 'ROUND3-A100-20260929'


def read(path):
    return json.loads(Path(path).read_text())


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify_source(root):
    manifest = read(root / 'source-manifest.json')
    identity = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    if identity != manifest['source_sha256']:
        raise ValueError('source manifest identity differs')
    required = {'plan.json', 'repo/lab/round3_campaign/driver.py',
                'repo/lab/round3_campaign/worker.py', 'repo/lab/round3_campaign/validation.py'}
    required.update(f'packages/{method}.zip' for method in METHODS)
    required.update(f'assignments/{stage}-{method}.json'
                    for stage in ('mechanics', 'F1', 'F2') for method in METHODS)
    if not required <= manifest['files'].keys():
        raise ValueError('source manifest lacks required schedule files')
    for name, expected in manifest['files'].items():
        path = root / name
        if (Path(name).is_absolute() or '..' in Path(name).parts
                or not path.resolve().is_relative_to(root.resolve()) or path.is_symlink()
                or digest(path) != expected):
            raise ValueError('frozen source differs: ' + name)
    return manifest


def allocation(plan, env, user):
    target = plan['target']
    required = {'SLURM_CLUSTER_NAME': target['cluster'],
                'SLURM_JOB_ACCOUNT': target['account'],
                'SLURM_JOB_PARTITION': target['partition'],
                'SLURM_NTASKS': '3', 'SLURM_CPUS_PER_TASK': '4',
                'SLURM_MEM_PER_NODE': str(96 * 1024)}
    if user != target['user'] or any(env.get(k) != v for k, v in required.items()):
        raise ValueError('driver allocation identity/resources differ')
    if not env.get('SLURM_JOB_ID', '').isdigit():
        raise ValueError('driver requires an exact numeric Slurm job ID')
    gpus = env.get('SLURM_JOB_GPUS', '').split(',')
    if len(gpus) != 3 or len(set(gpus)) != 3:
        raise ValueError('driver requires exactly three allocated GPUs')


def allocation_identity(root, plan, source, job):
    row = read(root / 'identity.json')
    expected = dict(schema='learn2design.slurm-identity.v1', job_id=job,
        source_sha256=source, nodes=1, tasks=3, gpus=3, cpus=4,
        memory='96G', time_limit='09:45:00',
        **{key: plan['target'][key] for key in ('cluster', 'user', 'account', 'partition', 'qos')})
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('durable controller allocation identity differs')
    return row


def assignment(root, plan, manifest, stage, method):
    name = f'{stage}-{method}'
    row = read(root / f'assignments/{name}.json')
    if stage == 'mechanics':
        case = plan['mechanics']
        expected = dict(arm=name, method=method, case=case['case'],
            topology_seed=case['topology_seed'], optimizer_seed=case['optimizer_seed'],
            base_hash=case['base_hash'], budget_seconds=14400, stop_seconds=600,
            participant_runtime_cap_seconds=1500)
    else:
        expected = next(arm for arm in plan['arms'] if arm['arm'] == name)
        expected = {k: v for k, v in expected.items() if k != 'wave'}
        expected['stop_seconds'] = 14400
    if any(row.get(k) != value for k, value in expected.items()):
        raise ValueError('assignment differs from frozen plan: ' + name)
    if row.get('package_sha256') != manifest['files'][f'packages/{method}.zip']:
        raise ValueError('assignment package identity differs: ' + name)
    return row


def run_commands(commands, deadline, absolute, cleanup=None):
    """Bound only this driver's child srun groups; never signal other jobs."""
    processes, streams = [], []
    try:
        for argv, stdout, stderr in commands:
            if time.monotonic() >= deadline or time.time() >= absolute:
                raise TimeoutError('phase deadline before child start')
            out = stdout.open('xb')
            streams.append(out)
            err = stderr.open('xb')
            streams.append(err)
            processes.append(subprocess.Popen(argv, stdout=out, stderr=err,
                                              start_new_session=True))
        while True:
            codes = [process.poll() for process in processes]
            if any(code is not None and code != 0 for code in codes):
                raise RuntimeError('phase child failed: ' + repr(codes))
            if time.monotonic() >= deadline or time.time() >= absolute:
                raise TimeoutError('phase child exceeded deadline')
            if all(code is not None for code in codes):
                return
            time.sleep(min(.1, max(0, deadline - time.monotonic())))
    finally:
        for process in processes:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGINT)
                except ProcessLookupError:
                    pass
        retention_mono, retention_wall = cleanup or (deadline, absolute)
        grace_end = time.monotonic() + min(30, max(0, retention_mono - time.monotonic()),
                                          max(0, retention_wall - time.time()))
        for process in processes:
            try:
                process.wait(timeout=max(0, grace_end - time.monotonic()))
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait(timeout=3)
        for stream in streams:
            stream.close()


def epoch(value):
    return datetime.fromisoformat(value).timestamp()


def require_time(wall, mono, absolute, deadline, label):
    if wall() >= absolute or mono() >= deadline:
        raise TimeoutError(label + ' cutoff passed')


def gate(rows, source, job, assignments, compatibility=None):
    planned = {row['arm']: row for row in assignments}
    if len(rows) != 3 or {row.get('arm') for row in rows} != set(planned):
        raise ValueError('validation requires every planned arm')
    for row in rows:
        if (row.get('status') != 'validated' or row.get('source_sha256') != source
                or str(row.get('job_id')) != job
                or row.get('method') != planned[row['arm']]['method']
                or row.get('zip_sha256') != planned[row['arm']]['package_sha256']):
            raise ValueError('scientific validation/identity failed')
    for key in ('gpu_uuid', 'step_id'):
        values = [row.get(key) for row in rows]
        if any(value is None or value == '' for value in values) or len(set(values)) != 3:
            raise ValueError('three-way resource isolation failed: ' + key)
    affinity = [set(row.get('cpu_affinity', [])) for row in rows]
    if any(len(value) != 4 for value in affinity) or any(
            affinity[a] & affinity[b] for a, b in ((0, 1), (0, 2), (1, 2))):
        raise ValueError('three-way CPU affinity overlaps or differs')
    groups = [set(row.get('memory_limit_cgroups', [])) for row in rows]
    if any(not value for value in groups) or any(
            groups[a] & groups[b] for a, b in ((0, 1), (0, 2), (1, 2))):
        raise ValueError('three-way memory limiter overlaps or is missing')
    signatures = {row.get('runtime_compatibility_sha256') for row in rows}
    if len(signatures) != 1 or None in signatures:
        raise ValueError('matched runtime compatibility differs')
    signature = signatures.pop()
    if len(signature) != 64 or (compatibility is not None and signature != compatibility):
        raise ValueError('runtime compatibility changed across stages')
    return signature


def execute(root, *, runner=run_commands, wall=time.time, mono=time.monotonic,
            env=None, user=None):
    started, start_mono = wall(), mono()
    root = Path(root).resolve(strict=True)
    manifest, plan = verify_source(root), read(root / 'plan.json')
    source = manifest['source_sha256']
    authorization = read(root / 'authorization.json')
    expected = dict(campaign=CAMPAIGN, source_sha256=source, authorized=True,
                    max_concurrent_gpus=3, max_allocated_gpu_seconds=105600)
    if any(authorization.get(k) != v for k, v in expected.items()):
        raise ValueError('exact campaign authorization is absent')
    if (plan['campaign'] != CAMPAIGN or plan['comparison_methods'] != list(METHODS)
            or plan['resources']['science_bundle']['seconds'] != 35100
            or plan['resources']['retries'] != 0 or plan['resources']['replacement_arms'] != 0):
        raise ValueError('fixed campaign schedule differs')
    environment = os.environ if env is None else env
    allocation(plan, environment, pwd.getpwuid(os.getuid()).pw_name if user is None else user)
    schedule = plan['schedule']
    end_wall = epoch(schedule['cluster_validation_latest'])
    end_mono = start_mono + min(35100, end_wall - started)
    job = environment['SLURM_JOB_ID']
    identity = allocation_identity(root, plan, source, job)
    for stage in ('mechanics', 'F1', 'F2'):
        for method in METHODS:
            assignment(root, plan, manifest, stage, method)
    state = root / 'driver'
    ensure_private_directory(state)
    if any(state.iterdir()):
        raise FileExistsError('driver state already contains evidence')
    save(state / 'started.json', dict(source_sha256=source, job_id=job, started_at=started))
    dispatched = False
    try:
        require_time(wall, mono, epoch(schedule['bundle_latest_start']), end_mono, 'bundle start')
        (root / 'results').mkdir(mode=0o700, exist_ok=False)
        compatibility = None
        for stage, worker_cap, validation_cap, latest in (
                ('mechanics', 1500, 300, 'bundle_latest_start'),
                ('F1', 16200, 300, 'F1_latest_start'),
                ('F2', 16200, 600, 'F2_latest_start')):
            if verify_source(root) != manifest:
                raise ValueError('source identity changed between stages')
            if allocation_identity(root, plan, source, job) != identity:
                raise ValueError('controller identity changed between stages')
            rows = [assignment(root, plan, manifest, stage, method) for method in METHODS]
            require_time(wall, mono, epoch(schedule[latest]), end_mono, stage + ' start')
            phase_start = mono()
            phase_end = min(end_mono, phase_start + worker_cap + validation_cap)
            worker_end = min(phase_end - validation_cap, phase_start + worker_cap)
            commands, checks = [], []
            for row in rows:
                name = row['arm']
                args = ['--root', str(root), '--assignment', str(root / f'assignments/{name}.json'),
                        '--output', str(root / f'results/{name}')]
                runtime = [sys.executable, '-I', '-B', str(root / 'repo/lab/round3_campaign/worker.py'), *args]
                seconds = max(1, int(worker_end - mono()))
                slurm_time = f'{seconds // 3600:02}:{seconds % 3600 // 60:02}:{seconds % 60:02}'
                argv = ['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
                        '--cpus-per-task=4', '--cpu-bind=threads', '--gpus-per-task=1', '--mem=32G',
                        '--gpu-bind=single:1', '--kill-on-bad-exit=1', '--wait=10',
                        '--time=' + slurm_time, *runtime]
                commands.append((argv, state / f'{name}.out', state / f'{name}.err'))
                checks.append(([sys.executable, '-I', '-B',
                    str(root / 'repo/lab/round3_campaign/validation.py'), *args],
                    state / f'{name}.validation.json', state / f'{name}.validation.err'))
            worker_wall = min(end_wall, wall() + max(0, worker_end - mono()))
            dispatched = True
            cleanup = (phase_end, min(end_wall, wall() + max(0, phase_end - mono())))
            runner(commands, worker_end, worker_wall, cleanup)
            require_time(wall, mono, end_wall, phase_end, stage + ' validation')
            validation_end = min(phase_end, mono() + validation_cap)
            validation_wall = min(end_wall, wall() + max(0, validation_end - mono()))
            runner(checks, validation_end, validation_wall)
            receipts = [read(stdout) for _, stdout, _ in checks]
            compatibility = gate(receipts, source, job, rows, compatibility)
            require_time(wall, mono, validation_wall, validation_end, stage + ' completion')
            save(state / f'{stage}.json', dict(status='validated', source_sha256=source,
                 arms=receipts, elapsed_seconds=mono() - phase_start))
        save(state / 'complete.json', dict(status='validated', source_sha256=source,
             job_id=job, elapsed_seconds=mono() - start_mono))
    except BaseException as error:
        status = 'failed' if dispatched else 'not_run'
        save(state / ('failed.json' if dispatched else 'not-run.json'), dict(status=status, source_sha256=source,
             job_id=job, error=f'{type(error).__name__}: {error}'))
        raise


if __name__ == '__main__':
    def interrupted(signum, frame):
        raise InterruptedError('driver received signal ' + str(signum))

    signal.signal(signal.SIGTERM, interrupted)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    execute(parser.parse_args().root)
