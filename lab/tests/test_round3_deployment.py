"""Offline controls bind the source, proven runtime and immutable remote task."""
import hashlib
import json
from pathlib import Path
import subprocess

import pytest

from lab.round3_campaign import deployment
from lab.tests.test_round3_driver import campaign  # Shared fixed-plan fixture.
from lab.tests.test_round3_worker import runtime_policy, valid_runtime


def write(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(row))


@pytest.fixture
def prepared(campaign):
    root, _, _ = campaign
    policy = runtime_policy()
    write(root / 'runtime-policy.json', policy)
    manifest = deployment.read(root / 'source-manifest.json')
    manifest['files']['runtime-policy.json'] = deployment.digest(root / 'runtime-policy.json')
    manifest['source_sha256'] = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    write(root / 'source-manifest.json', manifest)
    for name in ('authorization', 'identity'):
        row = deployment.read(root / f'{name}.json')
        row['source_sha256'] = manifest['source_sha256']
        write(root / f'{name}.json', row)
    plan = deployment.read(root / 'plan.json')
    args = dict(remote_root=Path(plan['target']['remote_root']),
                runtime_python=plan['target']['runtime_executable'],
                controller_python='/usr/bin/python3', nonce_prefix='round3-a100-20260929-test')
    return root, args


def test_renderer_freezes_exact_bounded_controls_and_environment(prepared):
    root, args = prepared
    row = deployment.render(root, **args)
    for kind, directory in (('infra', root / 'infra-smoke/control'), ('bundle', root / 'control')):
        spec, _ = deployment.control(root, kind)
        batch = (directory / 'job.sbatch').read_text()
        assert spec.controller_timeout_seconds == 86400
        assert spec.cluster == 'galvani' and spec.partition == 'a100-galvani'
        assert f'#SBATCH --time={spec.time_limit}\n' in batch
        assert '#SBATCH --no-requeue' in batch
        assert 'set -euo pipefail\numask 077' in batch
        assert deployment.FLAGS in batch
        assert '--deadline' not in batch and '--nodelist' not in batch
        subprocess.run(['/bin/bash', '-n', str(directory / 'job.sbatch')], check=True)
    infra, _ = deployment.control(root, 'infra')
    bundle, _ = deployment.control(root, 'bundle')
    assert (infra.gpus, infra.time_limit) == (1, '00:04:00')
    assert (bundle.gpus, bundle.tasks, bundle.cpus, bundle.memory, bundle.time_limit) == (3, 3, 4, '96G', '09:45:00')
    seconds = lambda value: sum(int(v) * scale for v, scale in zip(value.split(':'), (3600, 60, 1)))
    spent = deployment.read(root / 'plan.json')['resources']['prior_allocated_gpu_seconds']
    total = spent + infra.gpus * seconds(infra.time_limit) + bundle.gpus * seconds(bundle.time_limit)
    assert spent == 38 and total == 105578 and total <= 105600
    infra_batch = (root / 'infra-smoke/control/job.sbatch').read_text()
    assert '--time=00:03:00' in infra_batch
    assert bundle.result_path == args['remote_root'] / 'driver/complete.json'
    assert bundle.campaign_dir == args['remote_root']
    assert row['source_sha256'] == deployment.read(root / 'authorization.json')['source_sha256']
    with pytest.raises(FileExistsError):
        deployment.render(root, **args)


def test_renderer_rejects_authority_and_frozen_target_mismatch(prepared):
    root, args = prepared
    with pytest.raises(ValueError, match='frozen preflight target'):
        deployment.render(root, **dict(args, runtime_python='/wrong/python'))
    row = deployment.read(root / 'authorization.json'); row['authorized'] = False
    write(root / 'authorization.json', row)
    with pytest.raises(ValueError, match='authorization'):
        deployment.render(root, **args)
    assert not (root / 'control').exists()


def retain_infrastructure(root):
    spec, row = deployment.control(root, 'infra')
    path = root / 'retained/infra-smoke'
    identity = spec.identity('777')
    result = dict(schema='learn2design.mlcloud-smoke.v1', experiment=spec.experiment,
                  status='success', job_id='777', task_id=spec.task_id,
                  slurm={'nodes': '1', 'tasks': '1'}, cuda_visible_devices=['0'],
                  gpu={'name': 'NVIDIA A100-PCIE-40GB', 'uuid': 'GPU-one'})
    write(path / 'result.json', result)
    sha = deployment.digest(path / 'result.json')
    outcome = dict(schema='learn2design.slurm-controller-outcome.v1', status='success',
        task_id=spec.task_id, experiment=spec.experiment, submission_nonce=spec.submission_nonce,
        cluster=spec.cluster, user=spec.user, source_sha256=spec.source_sha256,
        script_sha256=spec.script_sha256, state='COMPLETED', exit_code='0:0',
        job_id='777', elapsed='00:00:03', result_sha256=sha)
    write(path / 'outcome.json', outcome)
    write(path / 'identity.json', identity)
    write(path / 'terminal.json', dict(identity, schema='learn2design.slurm-terminal.v1',
          state='COMPLETED', exit_code='0:0', elapsed='00:00:03', result_sha256=sha))
    write(path / 'runtime-metadata.json', dict(
        runtime_policy_sha256=deployment.digest(root / 'runtime-policy.json'),
        packages=deployment.read(root / 'runtime-policy.json')['packages'],
        executable=row['runtime_python'], objective_evaluations=0))
    runtime = valid_runtime()
    runtime.update(job_id='777', cpu_count=2, cpu_affinity=[0, 1], memory_limit_bytes=9019428864)
    write(path / 'runtime.json', runtime)


def test_infrastructure_gate_binds_runtime_and_retained_bytes(prepared):
    root, args = prepared
    deployment.render(root, **args)
    retain_infrastructure(root)
    metadata = root / 'retained/infra-smoke/runtime-metadata.json'
    row = deployment.read(metadata); row['packages']['dfbench'] = 'wrong'
    write(metadata, row)
    with pytest.raises(ValueError, match='runtime metadata'):
        deployment.validate_infrastructure(root)
    row['packages']['dfbench'] = '0.3.3'; write(metadata, row)
    gate = deployment.validate_infrastructure(root)
    assert gate['status'] == 'validated' and gate['job_id'] == '777'


@pytest.mark.parametrize('cap', [8 * 1024**3, 9019428864 - 4096, 9019428864 + 4096])
def test_infrastructure_gate_requires_exact_configured_hard_memory_cap(prepared, cap):
    root, args = prepared
    deployment.render(root, **args)
    retain_infrastructure(root)
    path = root / 'retained/infra-smoke/runtime.json'
    row = deployment.read(path)
    row['memory_limit_bytes'] = cap
    write(path, row)
    with pytest.raises(ValueError, match='memory'):
        deployment.validate_infrastructure(root)
    assert not (root / 'infrastructure-validation.json').exists()


def test_observer_reconnects_same_task_and_recovery_never_resubmits(prepared, monkeypatch):
    from datetime import datetime
    class AdmissionClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromisoformat("2026-09-29T13:00:00+00:00")
    monkeypatch.setattr(deployment, "datetime", AdmissionClock)
    root, args = prepared
    deployed = deployment.render(root, **args)
    write(root / 'uploaded.json', dict(source_sha256=deployed['source_sha256'],
        remote_root=deployed['remote_root'],
        control_hashes={kind: spec['script_sha256'] for kind, spec in deployed['tasks'].items()}))
    calls = []

    def client_factory(**kwargs):
        assert kwargs['ssh_alias'] == 'mlcloud-galvani'
        assert kwargs['expected_cluster'] == 'galvani'
        return kwargs

    def runner(client, task, **kwargs):
        calls.append(task)
        assert kwargs['recovery_seconds'] == 300
        return {'task_id': task.task_id}

    options = dict(client_factory=client_factory, runner=runner)
    deployment.observe(root, 'infra', **options)
    deployment.observe(root, 'infra', **options)
    assert calls[0] == calls[1]
    deployment.observe(root, 'infra', action='recover', observer_task_id='round3-recover-1', **options)
    assert 'recover' in calls[-1].command and calls[-1].task_id == 'round3-recover-1'
    assert calls[-1].result_path.endswith('outcome.round3-recover-1.json')
    with pytest.raises(FileNotFoundError):
        deployment.observe(root, 'bundle', **options)
    retain_infrastructure(root)
    deployment.validate_infrastructure(root)
    deployment.observe(root, 'bundle', **options)
    assert calls[-1].task_id.endswith('-bundle')
    (root / 'retained/infra-smoke/result.json').write_text('{}')
    with pytest.raises(ValueError, match='validated infrastructure'):
        deployment.observe(root, 'bundle', **options)
