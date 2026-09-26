"""Native-only admission and exact survivor-state semantics, without physics scoring."""
import ast
import copy
import json
from types import SimpleNamespace
import numpy as np
import pytest
from lab.overnight_wave import memory, twin
from lab.second_wave import portfolio
from lab.reset_age.mixed import MixedCorrectionAge
from lab.tests.test_second_wave_portfolio import built, Objective, REFERENCE


@pytest.mark.parametrize('policy', [memory, twin])
def test_acquisition_retains_real_logs_and_disjoint_admission(policy, tmp_path, built, monkeypatch):
    monkeypatch.setattr(twin, 'FreshAlgorithm', type(built[0]))
    row, obj = {}, Objective()
    alg = policy.build(None, tmp_path, row, 201108)
    pool, merits, fp = alg._screen_once(obj)
    expected = 9216 if policy is memory else 1024
    assert obj.eval_count == len(pool) == expected
    keep = alg.inner._portfolio_admission(obj, pool, merits, fp)
    assert len(np.unique(keep)) == 16
    loss, grad, flags, penalty = alg._chunked_vg_aux(obj, pool[keep])
    zeros = np.zeros_like(pool[keep])
    alg.inner._portfolio.evaluated(1, obj, pool[keep], zeros, zeros, np.zeros(16, int),
        pool[keep], np.full(16, np.inf), loss, grad, flags, penalty)
    (tmp_path/'curve.json').write_text(json.dumps([dict(losses=ls.tolist(), feasible=fs.tolist())
        for ls, fs in zip(obj.loss_history, obj.is_feasible_history, strict=True)]))
    assert policy.verify(row, tmp_path, pilot=True)['admission_counts'] == [8, 8]
    assert alg.inner.select_keep_moments == (policy is memory)
    with pytest.raises(ValueError, match='schedule'):
        policy.verify(row, tmp_path)
    with pytest.raises(ValueError, match='only once'):
        alg._screen_once(obj)
    with pytest.raises(ValueError, match='lifecycle'):
        alg.inner._portfolio_admission(obj, pool, merits, fp)
    trace = json.loads((tmp_path/'curve.json').read_text())
    trace[0]['losses'][0] += 1
    (tmp_path/'curve.json').write_text(json.dumps(trace))
    with pytest.raises(AssertionError):
        policy.verify(row, tmp_path, pilot=True)


def test_twin_first_deme_matches_portfolio_and_second_excludes_it():
    rng = np.random.default_rng(22)
    x, fp, score = rng.normal(size=(9216, 4)), rng.normal(size=(9216, 5)), rng.random(9216)
    keep = twin.select(x[:1024], score[:1024], fp[:1024])
    np.testing.assert_array_equal(keep[:8], portfolio.select(x, score, fp)[:8])
    assert len(np.unique(keep)) == 16 and max(keep) < 1024
    np.testing.assert_array_equal(twin.select(x[:1024], np.ones(1024), np.zeros((1024, 2))), np.arange(16))
    score[:1009] = np.inf
    with pytest.raises(ValueError, match='sixteen'):
        twin.select(x[:1024], score[:1024], fp[:1024])


@pytest.mark.parametrize('policy,keep', [(memory, True), (twin, False)])
def test_real_build_preserves_submitted_optimizer_except_registered_switch(policy, keep, tmp_path):
    row = {}
    alg = policy.build(REFERENCE, tmp_path, row, 201108)
    assert alg.inner.select_keep_moments is keep
    assert alg.inner.deme_select == 'within' and alg.inner.deme2_frac == .5
    assert alg.inner.deme2_kick_schedule == (.32, .52)
    assert row['algorithm_source']['submitted_fork_sha256'] == 'aa26cd2561287bffca3846822af56312620cdf7553486047d667777796405c71'
    assert row['method_mechanism']['expected_proposals'] == (8192 if keep else 0)


def selection_kernel():
    """Execute the actual attributed selection state branch, not a test reimplementation."""
    tree = ast.parse(portfolio.source_text(REFERENCE.read_text()))
    branch = next(node for node in ast.walk(tree) if isinstance(node, ast.If)
                  and ast.unparse(node.test) == 'self.select_keep_moments')
    clear = next(node for node in ast.walk(tree) if isinstance(node, ast.Expr)
                 and isinstance(node.value, ast.Call)
                 and ast.unparse(node.value.func) == 'self.correction_age.clear'
                 and ast.literal_eval(node.value.args[0]) == 'selection')
    return compile(ast.fix_missing_locations(ast.Module(body=[branch, clear], type_ignores=[])),
                   'actual-native-selection-state', 'exec')


@pytest.mark.parametrize('keep', [False, True])
@pytest.mark.parametrize('replaced', [[], [2, 5, 11, 15], list(range(16))])
def test_actual_selection_branch_preserves_or_clears_matching_ages(keep, replaced):
    rng = np.random.default_rng(19)
    state = dict(x=rng.normal(size=(16, 3)), m=rng.normal(size=(16, 3)),
                 v=rng.random((16, 3)), age=np.arange(16)+10, lineage=np.arange(16))
    age = MixedCorrectionAge(16, 'mixed')
    age.ages[:] = state['age']
    age.global_step = 100
    self = SimpleNamespace(select_keep_moments=keep, correction_age=age)
    after = copy.deepcopy(state)
    after['x'][replaced] += .2
    after['lineage'][replaced] += 16
    env = dict(np=np, jnp=np, self=self, X=after['x'], m=state['m'].copy(), v=state['v'].copy(),
               replaced=np.array(replaced, dtype=int), B=16, step=100, prog=.5)
    exec(selection_kernel(), env)
    after.update(m=env['m'], v=env['v'], age=age.ages.copy())
    memory.selection_state(state, after, replaced, keep)
    survivor = np.setdiff1d(np.arange(16), replaced)
    if keep and len(survivor):
        after['m'][survivor[0]] = 0
        with pytest.raises(AssertionError, match='survivor'):
            memory.selection_state(state, after, replaced, keep)
        after['m'][survivor[0]] = state['m'][survivor[0]]
    if replaced:
        after['age'][replaced[0]] = 1
        with pytest.raises(ValueError, match='clear'):
            memory.selection_state(state, after, replaced, keep)


def test_twin_rejects_gradient_before_scored_admission(tmp_path, built, monkeypatch):
    monkeypatch.setattr(twin, 'FreshAlgorithm', type(built[0]))
    alg = twin.build(None, tmp_path, {}, 201108)
    with pytest.raises(ValueError, match='before twin admission'):
        alg._chunked_vg_aux(Objective(), np.zeros((16, 4)))
