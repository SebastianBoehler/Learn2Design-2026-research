"""Exact campaign scope, dependency gates and persisted finalization boundary."""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest

from lab.sunday_power import protocol, plan


def test_two_waves_and_repeats_keep_exact_original_seeds():
    tangent = [protocol.assignment(i) for i in range(8)]
    assert [(c['method'], c['case_id'], c['repeat']) for c in tangent] == [
        ('A', 0, 0), ('A', 1, 0), ('A', 2, 0), ('A', 3, 0),
        ('A', 2, 1), ('A', 3, 1), ('B', 2, 0), ('B', 3, 0)]
    repeats = [protocol.assignment(i, 'repeat') for i in range(8)]
    assert [c['case_id'] for c in repeats] == [0, 1, 2, 3, 2, 3, 0, 1]
    for c in repeats:
        control = protocol.control_case(2*c['case_id'])
        for name in ('topology_seed', 'optimizer_seed', 'proposal_seed', 'base_hash'):
            assert c[name] == control[name]
        assert c['seconds'] == c['stop_seconds'] == 14400
        assert c['topology_seed'] != 428
    assert [protocol.assignment(i, mechanics=True)['stop_seconds'] for i in range(4)] == [600]*4
    for index in (-1, 8, True):
        with pytest.raises(ValueError):
            protocol.assignment(index)


@pytest.mark.parametrize('mechanics,time_limit', [(False, '04:35:00'), (True, '00:25:00')])
def test_frozen_plan_resources_and_dependency_verification(tmp_path, mechanics, time_limit):
    local = tmp_path / 'control'
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/sunday-power-test')
    spec = plan.prepare(local, remote, 'sunday-power-test', 'a'*64, '/runtime/bin/python', 0, mechanics)
    stage = 'mechanics' if mechanics else 'arm'
    plan.validate_plan(local, spec, 'a'*64, (), stage)
    assert spec.time_limit == time_limit
    assert spec.gpus == 1 and spec.cpus == 4 and spec.memory == '32G'
    batch = (local / 'job.sbatch').read_text()
    assert '#SBATCH --no-requeue' in batch
    assert ('--mechanics' in batch) is mechanics
    (local / 'job.sbatch').write_text(batch.replace('#SBATCH --no-requeue', ''))
    with pytest.raises(ValueError, match='script'):
        plan.validate_plan(local, spec, 'a'*64, (), stage)


def test_full_assignment_requires_frozen_decision(tmp_path):
    source = 'a'*64
    decision = dict(source=source, choice='tangent', science_arms=8, full_endpoints_observed=0,
                    assignments=[protocol.assignment(i) for i in range(8)])
    (tmp_path / 'decision.json').write_text(json.dumps(decision))
    assert protocol.read_decision(tmp_path, source) == decision
    decision['assignments'][4]['seconds'] = 300
    (tmp_path / 'decision.json').write_text(json.dumps(decision))
    with pytest.raises(ValueError, match='census'):
        protocol.read_decision(tmp_path, source)


@pytest.mark.parametrize('failure', [None, 'serialization', 'count'])
def test_worker_persistence_validator_allocation_boundary(tmp_path, monkeypatch, failure):
    import dfbench
    from lab.sunday_power import algorithm, coordinator, worker, validate
    source, case = 'b'*64, protocol.assignment(0, mechanics=True)
    identity = dict(source_sha256=source, job_id='12345', cluster='galvani', user='gfh527', account='gehler')
    (tmp_path / 'mechanics-0').mkdir()
    (tmp_path / 'mechanics-0/identity.json').write_text(json.dumps(identity))
    monkeypatch.setenv('SLURM_JOB_ID', '12345')
    monkeypatch.setattr(coordinator, 'verify', lambda root: source)
    monkeypatch.setattr(worker, 'bootstrap', lambda root: source)
    monkeypatch.setattr(worker, 'collect_runtime_provenance', lambda: {})
    monkeypatch.setattr(worker, 'collect_runtime_provenance_v2', lambda: {})
    monkeypatch.setattr(worker, 'runtime_gate', lambda row: None)
    monkeypatch.setattr(validate, 'runtime_gate', lambda row: None)
    monkeypatch.setattr(validate, 'verify_aux', lambda row, directory: None)
    monkeypatch.setattr(algorithm, 'verify', lambda row, directory, pilot: None)
    monkeypatch.setattr(worker, 'Capture', lambda *args: None)
    monkeypatch.setattr(worker, 'corpus_probe', lambda *args: dict(
        corpus_overlap=False, canonical_coverage=True, objective_evaluations=0))

    class Objective:
        def __init__(self):
            self.eval_count, self.time_elapsed = 0, 0.
            self.bounds = np.array([[0.], [1.]])
            self.time_steps, self.loss_history, self.is_feasible_history = [], [], []

        def start_logging(self):
            return None

    monkeypatch.setattr(dfbench, 'Objective', Objective)

    def prepare(*args, objective_factory):
        return objective_factory(), None, {k: case[k] for k in (
            'base_hash', 'topology_seed', 'optimizer_seed', 'proposal_seed')}

    monkeypatch.setattr(worker, 'prepare', prepare)

    def build(reference, directory, row, seed, **kwargs):
        def optimize(obj, random_seed):
            obj.start_logging()
            obj.time_steps = [599.9]
            obj.loss_history, obj.is_feasible_history = [np.array([.2])], [np.array([True])]
            obj.eval_count, obj.time_elapsed = 2 if failure == 'count' else 1, 600.01
            row['optional_prediction'] = float('nan') if failure == 'serialization' else None
        return SimpleNamespace(module=None, optimize=optimize, phase_log=[],
                               correction_age=SimpleNamespace(report=lambda: {}))

    monkeypatch.setattr(algorithm, 'build', build)
    if failure:
        with pytest.raises(ValueError):
            coordinator.execute(tmp_path, 0, mechanics=True)
        assert not (tmp_path / 'mechanics-0/result.json').exists()
        assert not (tmp_path / 'raw/mechanics-0/validated.json').exists()
        assert (tmp_path / 'raw/mechanics-0/curve.json').exists()
        if failure == 'serialization':
            receipt = json.loads((tmp_path / 'raw/mechanics-0/serialization-failure.json').read_text())
            assert receipt['nonfinite_paths'] == ['$.optional_prediction']
    else:
        coordinator.execute(tmp_path, 0, mechanics=True)
        assert json.loads((tmp_path / 'mechanics-0/result.json').read_text())['status'] == 'success'
        assert (tmp_path / 'raw/mechanics-0/validated.json').exists()
