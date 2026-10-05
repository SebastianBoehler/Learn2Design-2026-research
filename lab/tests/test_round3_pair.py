"""One authorized extra allocation advances matched full N/R arms autonomously."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest
from lab.campaigns.slurm_job_validation import validate_inputs
from lab.round3_campaign import pair_deployment as deploy, pair_driver as driver
from lab.tests.test_round3_deployment import prepared, retain_infrastructure
from lab.tests.test_round3_driver import campaign, Clock, write


@pytest.fixture
def pair(prepared):
    root, _ = prepared
    plan = driver.read(root / 'plan.json')
    plan['target']['exclude_node'] = 'galvani-cn213'
    plan['supplement'] = dict(arms=['F3-N', 'F3-R'], lane_seconds=33300,
        infrastructure_seconds=240, max_gpu_seconds=36000, max_concurrent_gpus=4, retries=0)
    plan['schedule'].update(bundle_latest_start='2026-09-29T22:30:00+02:00',
        cluster_validation_latest='2026-09-30T07:45:00+02:00')
    for method in ('N', 'R'):
        row = dict(arm='F3-' + method, case='F3', method=method, topology_seed=538265998,
            optimizer_seed=929103, base_hash='a' * 64, budget_seconds=14400,
            stop_seconds=14400, participant_runtime_cap_seconds=16200)
        plan['arms'].append(row)
        write(root / f'assignments/F3-{method}.json', dict(row,
            package_sha256=deploy.digest(root / f'packages/{method}.zip')))
    write(root / 'plan.json', plan)
    write(root / 'repo/lab/round3_campaign/pair_driver.py', {'fixture': True})
    manifest = driver.read(root / 'source-manifest.json')
    for name in ('plan.json', 'assignments/F3-N.json', 'assignments/F3-R.json',
                 'repo/lab/round3_campaign/pair_driver.py'):
        manifest['files'][name] = deploy.digest(root / name)
    manifest['source_sha256'] = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    write(root / 'source-manifest.json', manifest)
    auth = driver.read(root / 'authorization.json')
    auth.update(source_sha256=manifest['source_sha256'], execution_model='supplemental_pair',
        max_concurrent_gpus=4, additional_max_gpu_seconds=36000, arms=['F3-N', 'F3-R'])
    write(root / 'authorization.json', auth)
    deploy.render(root, 'round3-fourth-test')
    spec, _ = deploy.control(root, 'pair')
    spec = replace(spec, campaign_dir=root / 'pair', result_path=root / 'pair/driver/complete.json',
        stdout_path=root / 'pair/logs/%j.out', stderr_path=root / 'pair/logs/%j.err')
    write(root / 'pair/identity.json', spec.identity('123'))
    scheduler = SimpleNamespace(live_cluster=lambda: 'galvani', live_user=lambda: 'gfh527')
    validate_inputs(scheduler, spec, (root / 'pair/control/job.sbatch').read_bytes(), root / 'controller')
    return root


class PairRunner:
    def __init__(self, root, clock):
        self.root, self.clock, self.calls = root, clock, []
        self.after = lambda *_: None

    def __call__(self, commands, deadline, absolute, cleanup=None):
        assert len(commands) == 1 and deadline > self.clock.mono() and absolute > self.clock.wall()
        argv, out, err = commands[0]
        arm = driver.read(Path(argv[argv.index('--assignment') + 1]))
        assert arm['budget_seconds'] == arm['stop_seconds'] == 14400
        assert not any('ssh' in arg or 'sbatch' in arg for arg in argv)
        validation = argv[0] != 'srun'
        if validation:
            identity = driver.read(self.root / 'pair/identity.json')
            write(out, dict(status='validated', arm=arm['arm'], method=arm['method'],
                source_sha256=identity['source_sha256'], job_id='123', zip_sha256=arm['package_sha256'],
                gpu_uuid='GPU-pair', step_id=str(len(self.calls)), runtime_compatibility_sha256='b' * 64))
            cap = 300 if arm['method'] == 'N' else 600
        else:
            assert '--gpus-per-task=1' in argv and '--time=04:30:00' in argv
            out.write_text('worker complete\n'); cap = 16200
        err.write_text('')
        self.calls.append((validation, arm['arm']))
        self.clock.seconds += cap - 1
        self.after(validation, arm, out)


def run(root, clock, runner):
    env = dict(SLURM_JOB_ID='123', SLURM_JOB_ACCOUNT='gehler', SLURM_CLUSTER_NAME='galvani',
        SLURM_JOB_PARTITION='a100-galvani', SLURM_NTASKS='1', SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE='32768', SLURM_JOB_GPUS='3')
    return driver.execute(root, runner=runner, wall=clock.wall, mono=clock.mono, env=env, user='gfh527')


def test_full_pair_advances_with_controller_created_parent_and_refuses_repeat(pair):
    clock = Clock(); clock.epoch = driver.epoch('2026-09-29T22:29:59+02:00')
    runner = PairRunner(pair, clock)
    run(pair, clock, runner)
    assert runner.calls == [(False, 'F3-N'), (True, 'F3-N'), (False, 'F3-R'), (True, 'F3-R')]
    assert clock.seconds == 33296
    assert driver.read(pair / 'pair/driver/complete.json')['arms'] == ['F3-N', 'F3-R']
    with pytest.raises(FileExistsError):
        run(pair, clock, runner)


@pytest.mark.parametrize('failure', ['validation', 'source', 'job'])
def test_first_arm_failure_never_dispatches_second(pair, failure):
    clock = Clock(); runner = PairRunner(pair, clock)
    def corrupt(validation, arm, out):
        if not validation:
            return
        if failure == 'source':
            (pair / 'packages/N.zip').write_bytes(b'changed')
        else:
            row = driver.read(out)
            row['status' if failure == 'validation' else 'job_id'] = 'failed' if failure == 'validation' else '999'
            write(out, row)
    runner.after = corrupt
    with pytest.raises(ValueError):
        run(pair, clock, runner)
    assert not any(arm == 'F3-R' for _, arm in runner.calls)
    assert (pair / 'pair/driver/failed.json').exists()


@pytest.mark.parametrize('key', ['gpu_uuid', 'runtime_compatibility_sha256'])
def test_second_arm_must_match_first_runtime(pair, key):
    clock = Clock(); runner = PairRunner(pair, clock)
    def corrupt(validation, arm, out):
        if validation and arm['method'] == 'R':
            row = driver.read(out); row[key] = 'different'; write(out, row)
    runner.after = corrupt
    with pytest.raises(ValueError):
        run(pair, clock, runner)
    assert not (pair / 'pair/driver/complete.json').exists()


def test_late_pair_launches_no_workers(pair):
    clock = Clock(); clock.epoch = driver.epoch('2026-09-29T22:30:00+02:00')
    runner = PairRunner(pair, clock)
    with pytest.raises(TimeoutError):
        run(pair, clock, runner)
    assert not runner.calls and (pair / 'pair/driver/not-run.json').exists()


def test_bound_controls_and_source_bound_gate(pair, monkeypatch):
    from datetime import datetime
    class AdmissionClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromisoformat("2026-09-29T13:00:00+00:00")
    monkeypatch.setattr(deploy, "datetime", AdmissionClock)
    for kind, folder in [('infra', 'infra-smoke'), ('pair', 'pair')]:
        spec, _ = deploy.control(pair, kind)
        assert spec.gpus == spec.nodes == spec.tasks == 1
        assert '#SBATCH --exclude=galvani-cn213\n' in (pair / folder / 'control/job.sbatch').read_text()
        subprocess.run(['bash', '-n', str(pair / folder / 'control/job.sbatch')], check=True)
    assert 33300 + 240 <= 36000
    deployment = driver.read(pair / 'deployment.json')
    write(pair / 'uploaded.json', dict(source_sha256=deployment['source_sha256'],
        remote_root=deployment['remote_root'], control_hashes={k: v['script_sha256'] for k, v in deployment['tasks'].items()}))
    calls = []
    options = dict(client_factory=lambda **kwargs: kwargs,
                   runner=lambda client, task, **kwargs: calls.append(task))
    with pytest.raises(FileNotFoundError):
        deploy.observe(pair, 'pair', **options)
    retain_infrastructure(pair)
    deploy.validate_infrastructure(pair)
    deploy.observe(pair, 'pair', **options); deploy.observe(pair, 'pair', **options)
    assert calls[0] == calls[1]
