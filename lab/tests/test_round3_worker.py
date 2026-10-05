"""Qualification boundaries: nominal clock, retained raw, source and active runtime."""
import hashlib
import json
from pathlib import Path
import shutil
from types import SimpleNamespace
import zipfile

import pytest

from lab.campaigns.durable_json import write_json_durable as save
from lab.experiment_scoring import endpoint, objective_trace
from lab.round3_campaign import runtime, validation, worker


ROOT = Path(__file__).resolve().parents[2]


def valid_runtime():
    value = dict(gpu_name='NVIDIA A100-PCIE-40GB', gpu_count=1, backend='gpu', x64=True,
        platform_version='CUDA 13000', packages={'dfbench': '0.3.3'},
        slurm=dict(cluster='galvani', account='gehler', partition='a100-galvani', user='gfh527'),
        cpu_count=4, memory_limit_bytes=36077723648, job_id='42', step_id='0',
        gpu_uuid='GPU-one', visible_gpu_pci='00000000:30:00.0', gpu_pci='00000000:30:00.0',
        python='3.11.13', python_flags=dict(isolated=1, ignore_environment=1,
            hash_randomization=1, dont_write_bytecode=0), os_release='AlmaLinux8.10',
        cpu_affinity=list(range(4)),
        memory_limit_cgroups=['/sys/fs/cgroup/job42/step0'],
        cpu_models=['Intel 8468'], evaluator_distributions={'dfbench': {'RECORD': 'x'}},
        execution_environment={'JAX_ENABLE_X64': '1'})
    value['runtime_compatibility_sha256'] = runtime.compatibility(value)
    return value


def runtime_policy():
    value = valid_runtime()
    return runtime.with_memory_request(dict(gpu_name=value['gpu_name'], x64=True, cuda_major=13,
                packages=value['packages'], slurm=value['slurm'], cpu_limit=4,
                allowed_ram_percent=105, page_size_bytes=4096), 32 * 1024**3)


@pytest.fixture
def retained(tmp_path):
    root = tmp_path
    for name in ('lab/round3_campaign/runtime.py', 'lab/experiment_scoring.py'):
        target = root / 'repo' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    (root / 'packages').mkdir()
    package = root / 'packages/R.zip'
    with zipfile.ZipFile(package, 'w') as archive:
        archive.writestr('SCIENTIFIC_IDENTITY.json', json.dumps({'algorithm_fork_sha256': 'fork'}))
    assignment = dict(arm='mechanics-R', case='G1', method='R', topology_seed=123,
        optimizer_seed=456, base_hash='base', budget_seconds=14400, stop_seconds=600,
        participant_runtime_cap_seconds=1500, package_sha256=validation.sha(package))
    path = root / 'assignments/mechanics-R.json'
    save(path, assignment)
    save(root / 'runtime-policy.json', runtime_policy())
    files = {str(p.relative_to(root)): validation.sha(p) for p in root.rglob('*') if p.is_file()}
    source = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    save(root / 'source-manifest.json', {'files': files, 'source_sha256': source})
    output = root / 'results/mechanics-R'
    output.mkdir(parents=True)
    save(output / 'runtime.json', valid_runtime())
    save(output / 'scored-start.json', dict(entry_eval_count=0, source_sha256=source,
         package_sha256=assignment['package_sha256'], assignment=assignment,
         runtime_sha256=validation.sha(output / 'runtime.json'), budget_seconds=14400))
    trace = [dict(seconds=590.0, losses=[.2, -.1], feasible=[True, False]),
             dict(seconds=601.0, losses=[-.5], feasible=[True])]
    save(output / 'trace.json', {'trace': trace})
    result = dict(assignment=assignment, source_sha256=source, execution={'status': 'returned'},
        identity=dict(base_hash='base', topology_seed=123, optimizer_seed=456),
        runtime_sha256=validation.sha(output / 'runtime.json'), scored_seconds=602,
        returned_at_scored_seconds=601, wall_seconds=800,
        policy=dict(main_steps=1, failures=[], algorithm_fork={'fork_sha256': 'fork'},
            refinement=dict(method='R', steps=24, candidates=64, evaluated_points=1536)),
        endpoint=endpoint(trace, budget_seconds=600))
    save(output / 'result.json', result)
    rehash(output)
    return root, path, output


def rehash(output):
    save(output / 'evidence.json', {'files': {name: validation.sha(output / name) for name in
        ('result.json', 'runtime.json', 'scored-start.json', 'trace.json')}})


def test_gate_reconstructs_prefix_and_excludes_late_admitted_sample(retained):
    receipt = validation.validate(*retained)
    assert receipt['endpoint']['score'] == .2
    assert receipt['endpoint']['excluded_late_samples'] == 1
    assert receipt['status'] == 'validated'


@pytest.mark.parametrize('change,match', [
    (lambda r: r.update(returned_at_scored_seconds=599, scored_seconds=700), 'horizon'),
    (lambda r: r['policy']['refinement'].update(evaluated_points=1472), 'refinement'),
    (lambda r: r['identity'].update(optimizer_seed=999), 'seed'),
    (lambda r: r['execution'].update(status='failed'), 'complete'),
    (lambda r: r['policy']['algorithm_fork'].update(fork_sha256='other'), 'fork'),
])
def test_reconstructed_bad_result_never_releases_successor(retained, change, match):
    root, path, output = retained
    result = validation.read(output / 'result.json')
    change(result)
    save(output / 'result.json', result)
    rehash(output)
    with pytest.raises(ValueError, match=match):
        validation.validate(root, path, output)


def test_source_and_raw_tampering_fail_closed(retained):
    root, path, output = retained
    (output / 'trace.json').write_text('{}')
    with pytest.raises(ValueError, match='raw hash'):
        validation.validate(root, path, output)
    path.write_text('{}')
    with pytest.raises(ValueError, match='frozen source'):
        validation.validate(root, path, output)


def test_unresolved_feasibility_is_retained_but_cannot_qualify(retained):
    root, path, output = retained
    trace = [{'seconds': 590, 'losses': [.2], 'feasible': [False]}]
    save(output / 'trace.json', {'trace': trace})
    result = validation.read(output / 'result.json')
    result['endpoint'] = endpoint(trace, budget_seconds=600)
    save(output / 'result.json', result)
    rehash(output)
    with pytest.raises(ValueError, match='unresolved'):
        validation.validate(root, path, output)
    assert (output / 'trace.json').exists()


def test_runtime_proof_ties_active_cuda_device_and_comparable_environment():
    value = valid_runtime()
    runtime.check(value, runtime_policy())
    value['visible_gpu_pci'] = '00000000:31:00.0'
    with pytest.raises(ValueError, match='active CUDA'):
        runtime.check(value, runtime_policy())
    value = valid_runtime()
    value['packages'] = {'dfbench': '0.4'}
    with pytest.raises(ValueError, match='package'):
        runtime.check(value, runtime_policy())
    value = valid_runtime()
    value['job_id'], value['gpu_uuid'], value['step_id'] = '99', 'GPU-two', '2'
    assert runtime.compatibility(value) == valid_runtime()['runtime_compatibility_sha256']


@pytest.mark.parametrize('gib,expected', [(8, 9019428864), (32, 36077723648)])
def test_slurm_memory_allocation_has_exact_page_rounded_hard_cap(gib, expected):
    policy = runtime.with_memory_request(runtime_policy(), gib * 1024**3)
    assert policy['memory_request_bytes'] == gib * 1024**3
    assert policy['memory_limit_bytes'] == expected
    value = dict(valid_runtime(), memory_limit_bytes=expected)
    runtime.check(value, policy)
    for wrong in (gib * 1024**3, expected - 4096, expected + 4096):
        with pytest.raises(ValueError, match='memory allocation'):
            runtime.check(dict(value, memory_limit_bytes=wrong), policy)
    with pytest.raises(ValueError, match='declared memory hard cap'):
        runtime.check(value, dict(policy, memory_limit_bytes=gib * 1024**3))


def test_observer_keeps_nominal_clock_and_persists_partial_after_termination(tmp_path):
    objective = SimpleNamespace(budget_exceeded=False, time_elapsed=590, max_time=14400,
        eval_count=8, time_steps=[590], loss_history=[[.2]], is_feasible_history=[[True]])
    scoring = SimpleNamespace(objective_trace=objective_trace)
    observed = worker.ObservedObjective(objective, {'stop_seconds': 600}, 'source', tmp_path,
                                        save, scoring, 'runtime')
    assert observed.max_time == 14400 and not observed.budget_exceeded
    with pytest.raises(worker.Terminated):
        try:
            worker.interrupted(15, None)
        finally:
            observed.flush()
    assert validation.read(tmp_path / 'trace.json')['trace'][0]['losses'] == [.2]
    objective.time_elapsed = 601
    assert observed.budget_exceeded and observed._checkpoint_seconds >= 0


def test_package_extraction_rejects_escape(tmp_path):
    archive = tmp_path / 'unsafe.zip'
    directory = tmp_path / 'extract'
    directory.mkdir()
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.writestr('../escape', 'bad')
    with pytest.raises(ValueError, match='unsafe'):
        worker.extract(archive, directory)
    assert not (tmp_path / 'escape').exists()


@pytest.mark.parametrize('text', ['CUDA 13.0.1', 'cuda13000', 'CUDA: 13020'])
def test_active_backend_cuda_version_forms(text):
    assert runtime.cuda_major(text) == 13


def test_visible_and_scheduler_pci_formats_normalize_identically():
    assert runtime.pci_identity('0000:3B:00.0') == runtime.pci_identity('00000000:3b:00.0')


def test_pre_evaluation_marker_cannot_be_substituted_across_cases(retained):
    root, path, output = retained
    marker = validation.read(output / 'scored-start.json')
    marker['assignment']['optimizer_seed'] += 1
    save(output / 'scored-start.json', marker)
    rehash(output)
    with pytest.raises(ValueError, match='lifecycle marker'):
        validation.validate(root, path, output)


@pytest.mark.parametrize('v2', [False, True])
@pytest.mark.parametrize('shared', [False, True])
def test_cgroup_parser_retains_every_limiting_ancestor_for_isolation_gate(monkeypatch, v2, shared):
    mount = '/sys/fs/cgroup' if v2 else '/sys/fs/cgroup/memory'
    control = '0::' if v2 else '5:memory:'
    kind = 'cgroup2 cgroup rw' if v2 else 'cgroup cgroup rw,memory'
    filename = 'memory.max' if v2 else 'memory.limit_in_bytes'
    texts = {'/proc/self/cgroup': control + '/slurm/job42/step0\n',
        '/proc/self/mountinfo': f'1 0 0:1 / {mount} rw - {kind}\n',
        f'{mount}/slurm/job42/step0/{filename}': str(32 * 1024**3),
        f'{mount}/slurm/job42/{filename}': str((32 if shared else 96) * 1024**3),
        f'{mount}/{filename}': 'max' if v2 else str(2**63 - 4096)}
    original_read, original_exists = Path.read_text, Path.exists
    monkeypatch.setattr(Path, 'read_text', lambda self, *a, **kw:
        texts[str(self)] if str(self) in texts else original_read(self, *a, **kw))
    monkeypatch.setattr(Path, 'exists', lambda self:
        str(self) in texts if str(self).startswith(mount) else original_exists(self))
    groups = [mount + '/slurm/job42'] if shared else []
    assert runtime.memory_limit() == (32 * 1024**3, groups + [mount + '/slurm/job42/step0'])


def test_gpu_identity_uses_visible_pci_when_slurm_global_index_is_not_nvml_index(monkeypatch):
    # Infra job2925626 had SLURM_STEP_GPUS=4; nvidia-smi --id=4 failed with exit6.
    monkeypatch.setenv('SLURM_STEP_GPUS', '4')
    observed = []
    monkeypatch.setattr(runtime, 'visible_gpu_pci', lambda: '00000000:41:00.0')
    def query(command, **kwargs):
        observed.append(command)
        assert command[1] == '--id=00000000:41:00.0'
        return SimpleNamespace(stdout='GPU-one, NVIDIA A100-PCIE-40GB, 580.173.02, 00000000:41:00.0\n')
    monkeypatch.setattr(runtime.subprocess, 'run', query)
    value = runtime.visible_gpu_identity()
    assert value['gpu_uuid'] == 'GPU-one'
    assert value['visible_gpu_pci'] == value['gpu_pci']
    assert len(observed) == 1


def test_visible_pci_identity_mismatch_fails_without_querying_other_devices(monkeypatch):
    monkeypatch.setattr(runtime, 'visible_gpu_pci', lambda: '00000000:41:00.0')
    calls = []
    def query(command, **kwargs):
        calls.append(command)
        return SimpleNamespace(stdout='GPU-other, NVIDIA A100-PCIE-40GB, 580.173.02, 00000000:81:00.0\n')
    monkeypatch.setattr(runtime.subprocess, 'run', query)
    with pytest.raises(ValueError, match='active CUDA PCI'):
        runtime.visible_gpu_identity()
    assert len(calls) == 1
