"""Exercise bounded schedule barriers without Slurm, GPUs or physics calls."""
import hashlib
import json
from pathlib import Path
import sys
import time

import pytest

from lab.round3_campaign.driver import execute, run_commands, verify_source
from lab.round3_campaign.preparation import PLAN, assignments


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


class Clock:
    epoch = 1790686800.0  # 2026-09-29 13:00 UTC, target 15:00 Berlin.

    def __init__(self):
        self.seconds = 0

    def wall(self):
        return self.epoch + self.seconds

    def mono(self):
        return self.seconds


@pytest.fixture
def campaign(tmp_path):
    plan = json.loads(PLAN.read_text())
    write(tmp_path / 'plan.json', plan)
    hashes = {}
    for method in ('S', 'N', 'R'):
        path = tmp_path / f'packages/{method}.zip'
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(method.encode())
        hashes[method] = hashlib.sha256(path.read_bytes()).hexdigest()
    for row in assignments(plan, hashes):
        write(tmp_path / f'assignments/{row["arm"]}.json', row)
    for name in ('driver', 'worker', 'validation'):
        path = tmp_path / f'repo/lab/round3_campaign/{name}.py'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('# immutable local test source\n')
    files = {p.relative_to(tmp_path).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
             for p in tmp_path.rglob('*') if p.is_file()}
    source = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    write(tmp_path / 'source-manifest.json', dict(files=files, source_sha256=source))
    write(tmp_path / 'authorization.json', dict(campaign=plan['campaign'], source_sha256=source,
        authorized=True, max_concurrent_gpus=3, max_allocated_gpu_seconds=105600))
    write(tmp_path / 'identity.json', dict(schema='learn2design.slurm-identity.v1', job_id='123',
        source_sha256=source, nodes=1, tasks=3, gpus=3, cpus=4, memory='96G',
        time_limit='09:45:00', cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal'))
    env = dict(SLURM_JOB_ID='123', SLURM_JOB_ACCOUNT='gehler', SLURM_CLUSTER_NAME='galvani',
        SLURM_JOB_PARTITION='a100-galvani', SLURM_NTASKS='3', SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE=str(96 * 1024), SLURM_JOB_GPUS='0,1,2')
    return tmp_path, env, source


class Runner:
    def __init__(self, campaign, clock):
        self.root, self.env, self.source = campaign
        self.clock, self.calls = clock, []
        self.after = lambda *_: None

    def __call__(self, commands, deadline, absolute, cleanup=None):
        assert deadline > self.clock.mono() and absolute > self.clock.wall()
        names = []
        validation = commands[0][0][0] != 'srun'
        for index, (argv, stdout, stderr) in enumerate(commands):
            assignment = json.loads(Path(argv[argv.index('--assignment') + 1]).read_text())
            name = assignment['arm']
            names.append(name)
            if validation:
                row = dict(status='validated', arm=name, method=assignment['method'],
                    source_sha256=self.source, zip_sha256=assignment['package_sha256'],
                    job_id='123', gpu_uuid=f'GPU-{index}', step_id=str(index),
                    cpu_affinity=list(range(index * 4, (index + 1) * 4)),
                    memory_limit_cgroups=[f'/cgroup/step{index}'],
                    runtime_compatibility_sha256='a' * 64)
                write(stdout, row)
            else:
                assert '--exclusive' in argv and '--exact' in argv
                assert '--gpus-per-task=1' in argv and '--mem=32G' in argv
                assert '--cpus-per-task=4' in argv and '-I' in argv
                assert not any('ssh' in arg or 'sbatch' in arg for arg in argv)
                stdout.write_text('worker test outcome\n')
            stderr.write_text('')
        self.calls.append((validation, names))
        self.clock.seconds += 1
        self.after(validation, names, commands)


def run(campaign, clock, runner):
    root, env, _ = campaign
    return execute(root, runner=runner, wall=clock.wall, mono=clock.mono,
                   env=env, user='gfh527')


def test_all_phases_validate_before_successor_without_observer(campaign):
    clock = Clock()
    runner = Runner(campaign, clock)
    run(campaign, clock, runner)
    assert [(check, names[0].split('-')[0]) for check, names in runner.calls] == [
        (False, 'mechanics'), (True, 'mechanics'), (False, 'F1'),
        (True, 'F1'), (False, 'F2'), (True, 'F2')]
    assert (campaign[0] / 'driver/complete.json').exists()
    with pytest.raises(FileExistsError):
        run(campaign, clock, runner)
    assert len(runner.calls) == 6


@pytest.mark.parametrize('failure', ['child', 'duplicate_gpu', 'missing_receipt', 'changed_source',
                                    'runtime_change', 'late_successor', 'shared_cpu', 'shared_memory'])
def test_failure_stops_successor_and_preserves_receipt(campaign, failure):
    clock = Clock()
    runner = Runner(campaign, clock)

    def inject(validation, names, commands):
        if failure == 'child' and not validation:
            raise RuntimeError('child failed')
        if not validation:
            return
        if failure == 'duplicate_gpu':
            for _, path, _ in commands:
                row = json.loads(path.read_text()); row['gpu_uuid'] = 'same'
                write(path, row)
        elif failure == 'missing_receipt':
            commands[-1][1].unlink()
        elif failure in ('shared_cpu', 'shared_memory'):
            for _, path, _ in commands:
                row = json.loads(path.read_text())
                if failure == 'shared_cpu':
                    row['cpu_affinity'] = list(range(4))
                else:
                    row['memory_limit_cgroups'] = ['/cgroup/shared']
                write(path, row)
        elif failure == 'changed_source':
            (campaign[0] / 'packages/R.zip').write_bytes(b'changed')
        elif failure == 'runtime_change' and names[0].startswith('F1'):
            for _, path, _ in commands:
                row = json.loads(path.read_text()); row['runtime_compatibility_sha256'] = 'b' * 64
                write(path, row)
        elif failure == 'late_successor':
            clock.seconds = 13 * 3600

    runner.after = inject
    with pytest.raises((RuntimeError, ValueError, FileNotFoundError, TimeoutError)):
        run(campaign, clock, runner)
    assert (campaign[0] / 'driver/failed.json').exists()
    assert not (campaign[0] / 'driver/complete.json').exists()
    assert not any(names[0].startswith('F2') for _, names in runner.calls)


@pytest.mark.parametrize('change', ['authorization', 'source', 'allocation', 'late_start'])
def test_invalid_admission_runs_no_workers(campaign, change):
    root, env, _ = campaign
    clock = Clock()
    runner = Runner(campaign, clock)
    if change == 'authorization':
        row = json.loads((root / 'authorization.json').read_text()); row['authorized'] = False
        write(root / 'authorization.json', row)
    elif change == 'source':
        (root / 'assignments/F1-S.json').write_text('{}')
    elif change == 'allocation':
        env['SLURM_MEM_PER_NODE'] = '100'
    else:
        clock.seconds = 4 * 3600
    with pytest.raises((ValueError, TimeoutError)):
        run(campaign, clock, runner)
    assert not runner.calls
    if change == 'late_start':
        assert json.loads((root / 'driver/not-run.json').read_text())['status'] == 'not_run'


def test_actual_child_is_bounded_and_reaped(tmp_path):
    argv = [sys.executable, '-c', 'import time;time.sleep(20)']
    started = time.monotonic()
    with pytest.raises(TimeoutError):
        run_commands([(argv, tmp_path / 'out', tmp_path / 'err')], started + .2, time.time() + 10)
    assert time.monotonic() - started < 5


def test_timeout_stays_failure_when_child_exits_successfully_during_grace(tmp_path):
    script = ('import signal,time,sys;'
              'signal.signal(signal.SIGINT,lambda *args:sys.exit(0));time.sleep(20)')
    argv = [sys.executable, '-c', script]
    started, wall = time.monotonic(), time.time()
    with pytest.raises(TimeoutError):
        run_commands([(argv, tmp_path / 'out', tmp_path / 'err')], started + .3,
                     wall + 10, (started + 2, wall + 2))
    assert time.monotonic() - started < 3


def test_plan_assignment_disagreement_fails_even_when_source_hash_valid(campaign):
    root, _, _ = campaign
    path = root / 'assignments/F1-S.json'
    row = json.loads(path.read_text()); row['optimizer_seed'] += 1
    write(path, row)
    manifest = json.loads((root / 'source-manifest.json').read_text())
    manifest['files']['assignments/F1-S.json'] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest['source_sha256'] = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    write(root / 'source-manifest.json', manifest)
    authority = json.loads((root / 'authorization.json').read_text())
    authority['source_sha256'] = manifest['source_sha256']
    write(root / 'authorization.json', authority)
    identity = json.loads((root / 'identity.json').read_text())
    identity['source_sha256'] = manifest['source_sha256']
    write(root / 'identity.json', identity)
    clock = Clock(); runner = Runner((root, campaign[1], manifest['source_sha256']), clock)
    with pytest.raises(ValueError, match='assignment differs'):
        run(campaign, clock, runner)
    assert not any(names[0].startswith('F1') for _, names in runner.calls)
