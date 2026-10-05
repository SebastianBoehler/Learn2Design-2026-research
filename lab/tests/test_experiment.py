"""Worker-boundary tests: methods own lifecycle; scientific logs survive failures."""
import hashlib
import json
from types import SimpleNamespace
import zipfile

import pytest

from lab import experiment


class SparseMethod:
    def optimize(self, obj, random_seed=None):
        assert not obj.time_steps
        obj.time_steps.append(0.1)
        obj.loss_history.append([0.2, -0.3, -9.0])
        obj.is_feasible_history.append([True, True, False])
        obj.eval_count = 3


class FailingMethod(SparseMethod):
    def optimize(self, obj, random_seed=None):
        super().optimize(obj, random_seed=random_seed)
        raise RuntimeError('optimizer failed after useful science')


class NoEvaluationMethod:
    def optimize(self, obj, random_seed=None):
        pass


def prepare_fixture(topology_seed, optimizer_seed, seconds, *, checkpoint_dir):
    assert checkpoint_dir.name == 'checkpoints'
    objective = SimpleNamespace(time_steps=[], loss_history=[], is_feasible_history=[],
                                eval_count=0, time_elapsed=0.2)
    return objective, {'base_hash': 'public-context', 'topology_seed': topology_seed,
                       'optimizer_seed': optimizer_seed}


@pytest.fixture(autouse=True)
def local_fixture(monkeypatch):
    monkeypatch.setattr(experiment, 'prepare', prepare_fixture)
    monkeypatch.setattr(experiment, '_runtime', lambda: {'backend': 'cpu', 'x64': False})


def execute(method, output, **kwargs):
    return experiment.run(method, output, topology_seed=11, optimizer_seed=29, **kwargs)


def test_sparse_method_keeps_signed_feasible_endpoint_and_source(tmp_path):
    extra = tmp_path / 'helper.py'
    extra.write_text('scale = 3\n')
    output = tmp_path / 'run'
    result = execute(SparseMethod, output, source_files=[extra])
    assert result['execution']['status'] == 'returned'
    assert result['endpoint']['score'] == -0.3
    assert result['eval_count'] == 3
    assert result['runtime'] == {'backend': 'cpu', 'x64': False}
    assert result['identity']['optimizer_seed'] == 29
    assert result['budget_seconds'] == 14400
    assert result['source']['sha256'] == hashlib.sha256((output / 'source.zip').read_bytes()).hexdigest()
    with zipfile.ZipFile(output / 'source.zip') as archive:
        assert b'scale = 3\n' in [archive.read(name) for name in archive.namelist()]
    trace = json.loads((output / 'trace.json').read_text())['trace']
    assert trace[0]['losses'] == [0.2, -0.3, -9.0]


def test_execution_failure_preserves_endpoint_but_still_raises(tmp_path):
    output = tmp_path / 'failed'
    with pytest.raises(RuntimeError, match='optimizer failed'):
        execute(FailingMethod, output)
    result = json.loads((output / 'result.json').read_text())
    assert result['execution']['status'] == 'failed'
    assert result['endpoint']['score'] == -0.3
    assert result['evidence']['status'] == 'recorded'
    assert (output / 'trace.json').is_file()


def test_no_feasible_run_is_retained_without_inventing_replacement(tmp_path):
    result = execute(NoEvaluationMethod, tmp_path / 'empty')
    assert result['endpoint']['status'] == 'missing_organizer_baseline'
    assert result['endpoint']['score'] is None
    assert result['execution']['status'] == 'returned'


def test_output_is_never_reused(tmp_path):
    output = tmp_path / 'run'
    execute(SparseMethod, output)
    before = (output / 'result.json').read_bytes()
    with pytest.raises(FileExistsError):
        execute(SparseMethod, output)
    assert (output / 'result.json').read_bytes() == before


def test_endpoint_failure_keeps_raw_trace(tmp_path, monkeypatch):
    def fail_endpoint(*args, **kwargs):
        raise ValueError('diagnostic error')
    monkeypatch.setattr(experiment, 'endpoint', fail_endpoint)
    output = tmp_path / 'run'
    with pytest.raises(ValueError, match='diagnostic error'):
        execute(SparseMethod, output)
    result = json.loads((output / 'result.json').read_text())
    assert result['execution']['status'] == 'returned'
    assert result['evidence']['status'] == 'failed'
    assert json.loads((output / 'trace.json').read_text())['trace']


@pytest.mark.parametrize('seconds', [0, -1, float('nan'), float('inf'), True])
def test_invalid_horizon_cannot_start_a_run(tmp_path, seconds):
    output = tmp_path / 'run'
    with pytest.raises(ValueError, match='finite and positive'):
        execute(SparseMethod, output, seconds=seconds)
    assert not output.exists()


class ParameterizedMethod(SparseMethod):
    def __init__(self, gain):
        self.gain = gain

    def optimize(self, obj, random_seed=None):
        super().optimize(obj, random_seed=random_seed)
        obj.loss_history[0][1] = self.gain


def test_constructor_parameters_are_executed_and_retained(tmp_path):
    first = execute(ParameterizedMethod, tmp_path / 'first', parameters={'gain': -1.0})
    second = execute(ParameterizedMethod, tmp_path / 'second', parameters={'gain': -2.0})
    assert first['parameters'] == {'gain': -1.0}
    assert second['parameters'] == {'gain': -2.0}
    assert first['endpoint']['score'] == -1.0
    assert second['endpoint']['score'] == -2.0


def test_constructor_failure_is_retained(tmp_path):
    output = tmp_path / 'run'
    with pytest.raises(TypeError):
        execute(ParameterizedMethod, output)
    result = json.loads((output / 'result.json').read_text())
    assert result['execution']['status'] == 'failed'
    assert result['evidence']['status'] == 'unavailable'
    assert result['parameters'] == {}


def test_missing_feasibility_keeps_preceding_science(tmp_path):
    class MissingFlag(SparseMethod):
        def optimize(self, obj, random_seed=None):
            super().optimize(obj, random_seed=random_seed)
            obj.time_steps.append(0.2)
            obj.loss_history.append(0.1)
            obj.is_feasible_history.append(None)
    output = tmp_path / 'run'
    with pytest.raises(ValueError, match='feasibility'):
        execute(MissingFlag, output)
    trace = json.loads((output / 'trace.json').read_text())['trace']
    assert trace[0]['losses'][1] == -0.3
    assert trace[1]['losses'] == [0.1]
    assert trace[1]['feasible'] == [None]
    result = json.loads((output / 'result.json').read_text())
    assert result['execution']['status'] == 'returned'
    assert result['evidence']['status'] == 'failed'


def test_constructor_cannot_mutate_recorded_parameters(tmp_path):
    class MutatingMethod(SparseMethod):
        def __init__(self, config):
            config['gains'].append(0.9)
    config = {'config': {'gains': [0.1]}}
    result = execute(MutatingMethod, tmp_path / 'run', parameters=config)
    assert result['parameters'] == {'config': {'gains': [0.1]}}
    assert config == {'config': {'gains': [0.1]}}
