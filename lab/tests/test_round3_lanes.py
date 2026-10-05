"""Independent allocations progress locally without cross-lane or SSH callbacks."""
import hashlib
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from lab.campaigns.slurm_job_validation import validate_inputs
from lab.round3_campaign import lane_deployment as deploy, lane_driver as driver
from lab.tests.test_round3_deployment import prepared, retain_infrastructure
from lab.tests.test_round3_driver import campaign, Clock, write


@pytest.fixture
def lanes(prepared):
    root, _ = prepared
    plan = driver.read(root / 'plan.json')
    plan['execution_model'] = 'independent_lanes'
    plan['resources']['independent_lanes'] = dict(count=3, gpus_per_lane=1,
        cpus_per_lane=4, memory_gib_per_lane=32, seconds_per_lane=35100)
    plan['resources']['prior_allocated_gpu_seconds'] = 48
    plan['schedule'].update(bundle_latest_start='2026-09-29T21:00:00+02:00',
                            cluster_validation_latest='2026-09-30T06:45:00+02:00')
    write(root / 'plan.json', plan)
    write(root / 'repo/lab/round3_campaign/lane_driver.py', {'fixture': True})
    manifest = driver.read(root / 'source-manifest.json')
    for name in ('plan.json', 'repo/lab/round3_campaign/lane_driver.py'):
        manifest['files'][name] = deploy.digest(root / name)
    manifest['source_sha256'] = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    write(root / 'source-manifest.json', manifest)
    auth = driver.read(root / 'authorization.json')
    auth.update(source_sha256=manifest['source_sha256'], execution_model='independent_lanes', methods=['S', 'N', 'R'])
    write(root / 'authorization.json', auth)
    deploy.render(root, nonce_prefix='round3-independent-test')
    # Use the real controller's result-parent creation, then relocate specs locally.
    for method, job in zip(driver.METHODS, ('123', '124', '125')):
        spec, _ = deploy.control(root, method)
        from dataclasses import replace
        spec = replace(spec, campaign_dir=root / 'lanes' / method,
            result_path=root / 'lanes' / method / 'driver/complete.json',
            stdout_path=root / 'lanes' / method / 'logs/%j.out',
            stderr_path=root / 'lanes' / method / 'logs/%j.err')
        write(root / 'lanes' / method / 'identity.json', spec.identity(job))
        scheduler = SimpleNamespace(live_cluster=lambda: 'galvani', live_user=lambda: 'gfh527')
        validate_inputs(scheduler, spec, (root / f'lanes/{method}/control/job.sbatch').read_bytes(),
                        root / 'controller')
    return root


class LaneRunner:
    def __init__(self, root, method, clock):
        self.root, self.method, self.clock, self.calls = root, method, clock, []
        self.after = lambda *_: None

    def __call__(self, commands, deadline, absolute, cleanup=None):
        assert len(commands) == 1 and deadline > self.clock.mono() and absolute > self.clock.wall()
        argv, out, err = commands[0]
        arm = driver.read(Path(argv[argv.index('--assignment') + 1]))
        assert arm['method'] == self.method and arm['budget_seconds'] == 14400
        assert not any('ssh' in arg or 'sbatch' in arg for arg in argv)
        validation = argv[0] != 'srun'
        if validation:
            identity = driver.read(self.root / f'lanes/{self.method}/identity.json')
            write(out, dict(status='validated', arm=arm['arm'], method=self.method,
                source_sha256=identity['source_sha256'], job_id=identity['job_id'],
                zip_sha256=arm['package_sha256'], gpu_uuid='GPU-' + self.method,
                step_id=str(len(self.calls)), runtime_compatibility_sha256='a' * 64))
            cap = 600 if arm['arm'].startswith('F2') else 300
        else:
            assert '--gpus-per-task=1' in argv and '--mem=32G' in argv
            out.write_text('test worker completion\n')
            cap = 1500 if arm['arm'].startswith('mechanics') else 16200
        err.write_text('')
        self.calls.append((validation, arm['arm']))
        self.clock.seconds += cap - 1
        self.after(validation, arm, out)


def run(root, method, clock, runner):
    job = driver.read(root / f'lanes/{method}/identity.json')['job_id']
    env = dict(SLURM_JOB_ID=job, SLURM_JOB_ACCOUNT='gehler', SLURM_CLUSTER_NAME='galvani',
        SLURM_JOB_PARTITION='a100-galvani', SLURM_NTASKS='1', SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE=str(32 * 1024), SLURM_JOB_GPUS='3')
    return driver.execute(root, method, runner=runner, wall=clock.wall, mono=clock.mono,
                          env=env, user='gfh527')


def test_three_lanes_independently_complete_full_horizons_and_refuse_reentry(lanes):
    for method, start in zip(driver.METHODS, ('18:16:16', '19:00:00', '20:59:59')):
        clock = Clock(); clock.epoch = driver.epoch('2026-09-29T' + start + '+02:00')
        runner = LaneRunner(lanes, method, clock)
        run(lanes, method, clock, runner)
        assert runner.calls == [(check, phase + '-' + method)
            for phase in ('mechanics', 'F1', 'F2') for check in (False, True)]
        assert clock.seconds == 35094
        result = driver.read(lanes / f'lanes/{method}/driver/complete.json')
        assert result['arms'] == [phase + '-' + method for phase in ('mechanics', 'F1', 'F2')]
        with pytest.raises(FileExistsError):
            run(lanes, method, clock, runner)


@pytest.mark.parametrize('failure', ['validation', 'source', 'runtime', 'job', 'gpu'])
def test_lane_failure_stops_successor_and_does_not_touch_other_lanes(lanes, failure):
    clock = Clock(); runner = LaneRunner(lanes, 'N', clock)
    def corrupt(validation, arm, out):
        if not validation or not arm['arm'].startswith('F1'):
            return
        if failure == 'source':
            (lanes / 'packages/N.zip').write_bytes(b'changed')
        else:
            row = driver.read(out)
            key, value = {'validation': ('status', 'failed'), 'runtime': ('runtime_compatibility_sha256', 'b' * 64),
                          'job': ('job_id', '999'), 'gpu': ('gpu_uuid', 'GPU-other')}[failure]
            row[key] = value; write(out, row)
    runner.after = corrupt
    with pytest.raises(ValueError):
        run(lanes, 'N', clock, runner)
    assert not any(arm.startswith('F2') for _, arm in runner.calls)
    assert (lanes / 'lanes/N/driver/failed.json').exists()
    assert not (lanes / 'lanes/S/driver/started.json').exists()


def test_late_lane_runs_no_workers(lanes):
    clock = Clock(); clock.epoch = driver.epoch('2026-09-29T21:00:00+02:00')
    runner = LaneRunner(lanes, 'R', clock)
    with pytest.raises(TimeoutError):
        run(lanes, 'R', clock, runner)
    assert not runner.calls and (lanes / 'lanes/R/driver/not-run.json').exists()


def test_controls_are_separate_one_gpu_jobs_within_original_budget(lanes):
    total = 48
    nonces = set()
    for kind in ('infra', *driver.METHODS):
        spec, _ = deploy.control(lanes, kind)
        assert spec.gpus == spec.tasks == spec.nodes == 1
        total += 240 if kind == 'infra' else 35100
        nonces.add(spec.submission_nonce)
        folder = 'infra-smoke/control' if kind == 'infra' else f'lanes/{kind}/control'
        batch = (lanes / folder / 'job.sbatch').read_text()
        assert '--no-requeue' in batch and '--nodelist' not in batch
        subprocess.run(['bash', '-n', str(lanes / folder / 'job.sbatch')], check=True)
    assert len(nonces) == 4 and total == 105588 and total <= 105600


def test_lane_observer_requires_gate_and_reconnects_same_immutable_task(lanes, monkeypatch):
    from datetime import datetime
    class AdmissionClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromisoformat("2026-09-29T13:00:00+00:00")
    monkeypatch.setattr(deploy, "datetime", AdmissionClock)
    deployment = driver.read(lanes / 'deployment.json')
    write(lanes / 'uploaded.json', dict(source_sha256=deployment['source_sha256'],
        remote_root=deployment['remote_root'],
        control_hashes={k: v['script_sha256'] for k, v in deployment['tasks'].items()}))
    calls = []
    def client_factory(**kwargs):
        assert kwargs['ssh_alias'] == 'mlcloud-galvani'
        return kwargs
    def runner(client, task, **kwargs):
        calls.append(task)
        return {}
    options = dict(client_factory=client_factory, runner=runner)
    with pytest.raises(FileNotFoundError):
        deploy.observe(lanes, 'S', **options)
    retain_infrastructure(lanes)
    from lab.round3_campaign.deployment import validate_infrastructure
    validate_infrastructure(lanes)
    for method in driver.METHODS:
        deploy.observe(lanes, method, **options)
        deploy.observe(lanes, method, **options)
        assert calls[-1] == calls[-2]
    assert len({task.task_id for task in calls}) == 3
