"""Exact native prefix extraction and historical-control identity gates."""
import ast
from copy import deepcopy
import hashlib
from pathlib import Path
from types import SimpleNamespace
import pytest
from lab.architecture_search import initialization
from lab.reset_age.patch import source_text, fork_identity


SOURCE = Path('run_data/exp092/reference/rank4_compatible.py')


def optimize(tree):
    klass = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                 and node.name == 'ParallelAdamSubmission')
    return next(node for node in klass.body if isinstance(node, ast.FunctionDef)
                and node.name == 'optimize')


def test_exact_native_source_and_initializer_fingerprints():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == initialization.ORIGINAL_SHA
    text = initialization.initializer_source(SOURCE)
    module = initialization.load(SOURCE)
    assert module.source_fork == dict(parent_native=fork_identity(SOURCE, False),
        initializer_sha256=hashlib.sha256(text.encode()).hexdigest())
    assert module.source_fork['parent_native']['fork_sha256'] == (
        'b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6')


def test_prefix_preserves_all_native_code_except_main_search_body():
    original = ast.parse(source_text(SOURCE.read_text(), False))
    changed = ast.parse(initialization.initializer_source(SOURCE))
    native_opt, init_opt = optimize(original), optimize(changed)
    assert isinstance(init_opt.body[-1], ast.Return)
    assert ast.unparse(init_opt.body[-1]) == 'return (np.asarray(X), np.asarray(C), np.asarray(merits))'
    prefix = init_opt.body[:-1]
    assert [ast.dump(node) for node in prefix] == [ast.dump(node) for node in native_opt.body[:len(prefix)]]
    calls = [ast.unparse(node.func) for node in ast.walk(init_opt) if isinstance(node, ast.Call)]
    assert 'self._screen_once' in calls and 'self._build_starts' in calls
    assert 'obj.start_logging' in calls and 'np.argmax' in calls
    assert 'self._chunked_vg_aux' not in calls
    assert not any(isinstance(node, ast.Attribute) and node.attr == 'budget_exceeded'
                   for node in ast.walk(init_opt))
    assigned = {node.id for node in ast.walk(init_opt)
                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store)}
    assert 'keep' in assigned and 'chosen' in assigned
    assert not {'m', 'v', 'mhat', 'vhat', 'step'} & assigned
    # Compare the entire module after removing only each optimize body.
    native_opt.body = init_opt.body = [ast.Pass()]
    assert ast.dump(original) == ast.dump(changed)


def test_loaded_initializer_preserves_baked_config_and_public_context(tmp_path):
    row = {}
    algorithm, module = initialization.build(SOURCE, tmp_path, row)
    for key, expected in module._BAKED_KWARGS.items():
        actual = getattr(algorithm, key)
        assert list(actual) == expected if isinstance(expected, list) else actual == expected
    assert (algorithm.chunk_size, algorithm.screen_chunk) == (4, 8)
    assert (algorithm.n_chains, algorithm.screen_pool, algorithm.screen_diverse) == (16, 1024, 64)
    assert algorithm._resume_from is None
    obj = SimpleNamespace(problem_spec={'params': {'topology': 'public-topology'}},
                          optimization_pairs=[('component', 'parameter')], bounds=([0.], [1.]))
    context = module._public_context(obj)
    assert context.topology_string == 'public-topology'
    assert context._optimization_pairs == obj.optimization_pairs
    assert context.bounds == obj.bounds
    assert row['initialization_source'] == module.source_fork


def test_changed_native_source_or_missing_anchor_is_rejected(tmp_path, monkeypatch):
    changed = tmp_path/'changed.py'
    changed.write_text(SOURCE.read_text()+'\n')
    with pytest.raises(ValueError, match='source differs'):
        initialization.initializer_source(changed)
    monkeypatch.setattr(initialization, 'ANCHOR', '\nnot a real native anchor\n')
    with pytest.raises(ValueError, match='anchor not unique'):
        initialization.initializer_source(SOURCE)


def paired_metadata():
    control = dict(identity=dict(base_hash='base', optimizer_seed=200105),
        initial_screen=dict(arrays=dict(candidates={'sha256': 'pool'}, merits={'sha256': 'merits'})),
        selected_starts=dict(arrays=dict(candidates={'sha256': 'starts'})),
        algorithm_source=fork_identity(SOURCE, False))
    row = deepcopy(control)
    row['initialization_source'] = dict(parent_native=row.pop('algorithm_source'))
    return row, control


def test_matched_accepts_exact_full_array_and_native_identities():
    row, control = paired_metadata()
    initialization.matched(row, control)


@pytest.mark.parametrize('field', ['identity', 'initial_screen', 'selected_starts', 'native'])
def test_matched_rejects_each_control_drift(field):
    row, control = paired_metadata()
    if field == 'identity':
        row[field]['optimizer_seed'] += 1
    elif field == 'native':
        row['initialization_source']['parent_native']['fork_sha256'] = 'other'
    else:
        row[field]['arrays']['candidates']['sha256'] = 'other'
    with pytest.raises(ValueError):
        initialization.matched(row, control)
