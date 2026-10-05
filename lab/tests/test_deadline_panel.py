"""Submitted-source identity and charged evidence survival for the deadline worker."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import zipfile

import numpy as np
import pytest

from lab.deadline_panel import methods
from lab.deadline_panel.recording import RecordedObjective
from lab.deadline_panel.worker import execute
from lab.experiment_scoring import endpoint


PACKAGE = methods.ROOT / 'run_data/night-refine/metadata-package'


def test_real_factories_match_submitted_assets_and_exp121_sources():
    with zipfile.ZipFile(methods.ROOT / 'run_data/exp112/draft-package-87cacf80.zip') as archive:
        for name, digest in methods.ASSETS.items():
            assert hashlib.sha256(archive.read('assets/' + name)).hexdigest() == digest
        for name in ('algorithm', 'mixed', 'patch', 'state'):
            path = f'lab/reset_age/{name}.py'
            assert (methods.ROOT / path).read_bytes() == archive.read(path)
    forks = {}
    for method in ('S', 'N', 'C', 'R', 'U'):
        algorithm = methods.build(package=PACKAGE, method=method)
        assert (algorithm.n_chains, algorithm.lr, algorithm.screen_pool) == (16, .2, 1024)
        assert algorithm.dataset_path == str(PACKAGE / 'assets/dataset.h5')
        forks[method] = algorithm.module.source_fork
    assert forks['N']['correction_age_enabled'] is False
    assert forks['N']['fork_sha256'] == 'b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6'
    assert forks['S']['correction_age_enabled'] == 'mixed'
    assert len({fork['fork_sha256'] for fork in forks.values()}) == 5
    files = methods.source_files(PACKAGE)
    assert all(path.is_file() for path in files)
    assert methods.ROOT / 'lab/probe_allocation/variants.py' in files
    assert PACKAGE / 'assets/canonical_index.npz' in files


def test_modified_or_missing_asset_fails_before_construction(tmp_path):
    directory = tmp_path / 'assets'
    directory.mkdir()
    (directory / 'rank4_compatible.py').write_text('incorrect source')
    with pytest.raises(ValueError, match='submitted asset differs'):
        methods.build(package=tmp_path, method='S')
    with pytest.raises(ValueError, match='method must be'):
        methods.build(package=PACKAGE, method='X')


def test_reserved_case_cannot_reach_runner(tmp_path):
    with pytest.raises(ValueError, match='428 remains reserved'):
        execute(package=PACKAGE, method='S', output=tmp_path / 'run',
                topology_seed=428, optimizer_seed=1)
    assert not (tmp_path / 'run').exists()


def test_real_objective_partial_is_scored_and_checkpoint_time_is_charged(tmp_path, monkeypatch):
    import jax.numpy as jnp
    from dfbench import ContinuousProblem, Objective
    import dfbench.core.objective as objective_module
    import lab.deadline_panel.recording as recording

    class Quadratic(ContinuousProblem):
        def to_spec(self):
            return {'type': 'Quadratic', 'params': {}}

        @property
        def bounds(self):
            return jnp.array([[-2.], [2.]])

        def objective_function(self, x):
            return jnp.sum(x * x)

        def objective_function_aux(self, x):
            return self.objective_function(x), {'is_feasible': x[0] >= 0}

    objective = Objective(Quadratic(), max_time=14400, save_params_history=False,
                          save=['batched_loss', 'batched_is_feasible'], display_mode='log')
    clock = [100.0]
    monkeypatch.setattr(objective_module.time, 'time', lambda: clock[0])
    actual_save = recording.save

    def charged_save(*args):
        actual_save(*args)
        clock[0] += 2.0

    monkeypatch.setattr(recording, 'save', charged_save)
    record = {'checkpoint_seconds': 0.0}
    wrapped = RecordedObjective(objective, tmp_path, SimpleNamespace(phase_log=[]), record, 600)
    wrapped.algorithm_str = 'charged-test'
    wrapped.start_logging()
    values, aux = wrapped.vmap_value_aux(jnp.array([[-.1], [.5]]))
    np.testing.assert_allclose(values, [.01, .25], atol=1e-7)
    assert objective.algorithm_str == 'charged-test'
    assert objective.time_elapsed == 6.0  # start marker, trace and mechanism saves all charged.
    trace = json.loads((tmp_path / 'partial-trace.json').read_text())['trace']
    assert endpoint(trace, budget_seconds=600)['score'] == pytest.approx(.25)
    assert json.loads((tmp_path / 'scored-start.json').read_text())['nominal_seconds'] == 14400
    clock[0] = 701.0
    assert wrapped.budget_exceeded and not objective.budget_exceeded


def test_refinement_arrays_persist_when_first_main_batch_follows(tmp_path):
    objective = SimpleNamespace(time_steps=[1.], loss_history=[[.2]],
                                is_feasible_history=[[True]], eval_count=2568, time_elapsed=2.)
    algorithm = SimpleNamespace(phase_log=['refinement complete'], refinement_evidence={
        'method': 'C', 'evaluated_points': 1536,
        'best_x': np.zeros((64, 2)), 'best_merit': np.full(64, .2),
    })
    record = {'checkpoint_seconds': 0.0}
    wrapped = RecordedObjective(objective, tmp_path, algorithm, record, 14400)
    wrapped.flush()
    wrapped.flush()  # Repeated retention must not overwrite the fixed arrays.
    with np.load(tmp_path / 'refinement.npz') as arrays:
        assert arrays['best_x'].shape == (64, 2)
    assert record['refinement']['evaluated_points'] == 1536


def test_diagnostic_failure_cannot_remove_partial_science(tmp_path):
    objective = SimpleNamespace(time_steps=[1.], loss_history=[[.2]],
                                is_feasible_history=[[True]], eval_count=1, time_elapsed=2.)
    record = {'checkpoint_seconds': 0.0, 'nonfinite_diagnostic': float('nan')}
    wrapped = RecordedObjective(objective, tmp_path, SimpleNamespace(phase_log=[]), record, 14400)
    wrapped.flush()
    trace = json.loads((tmp_path / 'partial-trace.json').read_text())['trace']
    assert endpoint(trace, budget_seconds=14400)['score'] == .2
    assert json.loads((tmp_path / 'diagnostics-error.json').read_text())['status'] == 'failed'


def test_start_rejects_horizon_without_finalization_headroom(tmp_path, monkeypatch):
    import time
    monkeypatch.setenv('LEARN2DESIGN_WORKER_DEADLINE', str(time.time() + 14410))
    observed = RecordedObjective(SimpleNamespace(), tmp_path, None, {}, 14400)
    with pytest.raises(RuntimeError, match='insufficient allocation time'):
        observed.start_logging()
    assert not (tmp_path / 'scored-start.json').exists()
