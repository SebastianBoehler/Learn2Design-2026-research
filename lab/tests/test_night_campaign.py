"""Exact twelve-arm plan, serial lanes and final raw-to-controller boundary."""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from lab.night_refine import protocol, plan


def test_balanced_and_predeclared_alternative_are_matched_full_panels():
    for choice, cases, methods in [('coupled', 4, ['S','P','Q']), ('power', 6, ['S','P'])]:
        rows = [protocol.assignment(i, choice) for i in range(12)]
        assert len({r['case_id'] for r in rows}) == cases
        for c in {r['case_id'] for r in rows}:
            subset = [r for r in rows if r['case_id'] == c]
            assert sorted(r['method'] for r in subset) == sorted(methods)
            assert len({r['base_hash'] for r in subset}) == 1
        assert all(r['seconds'] == r['stop_seconds'] == 14400 and r['topology_seed'] != 428 for r in rows)
    with pytest.raises(ValueError): protocol.assignment(12)


def test_science_plan_excludes_failed_node_and_preserves_four_hours(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/night-refine-test')
    for i in range(12):
        target = tmp_path/str(i)
        spec = plan.prepare(target, remote, f'night-refine-test-{i}', 'a'*64, '/runtime/bin/python', i)
        plan.validate_plan(target, spec, 'a'*64, (), 'arm')
        assert spec.time_limit == '04:35:00' and spec.gpus == 1
        assert '#SBATCH --exclude=galvani-cn205' in (target/'job.sbatch').read_text()


@pytest.mark.parametrize('failure', [None, 'serialization', 'count'])
def test_worker_persistence_validator_allocation_boundary(tmp_path, monkeypatch, failure):
    import dfbench
    from lab.night_refine import algorithm, coordinator, worker, validate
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
