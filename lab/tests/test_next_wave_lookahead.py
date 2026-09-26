"""Lookahead mechanics tests use arrays and source kernels, never Objective scoring."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from lab.next_wave import lookahead
from lab.next_wave.lookahead_state import State
from lab.next_wave.lookahead_validation import replay
from lab.public_reference.screen_audit import retain
from lab.reset_age.mixed import source_text as submitted_source

REFERENCE = Path(__file__).resolve().parents[2]/'run_data/exp092/reference/rank4_compatible.py'


def test_only_added_operator_and_observation_change_submitted_source():
    class RemoveLookahead(ast.NodeTransformer):
        def visit_Expr(self, node):
            if isinstance(node.value, ast.Call) and ast.unparse(node.value.func).startswith('self._lookahead.'):
                return None
            return self.generic_visit(node)
        def visit_Assign(self, node):
            if 'self._lookahead.advance(' in ast.unparse(node):
                return None
            return self.generic_visit(node)
    original = REFERENCE.read_text()
    changed = RemoveLookahead().visit(ast.parse(lookahead.source_text(original)))
    assert ast.dump(changed) == ast.dump(ast.parse(submitted_source(original)))
    compile(lookahead.source_text(original), 'lookahead', 'exec')
    with pytest.raises(ValueError, match='anchor'):
        lookahead.source_text(original.replace('            losses_np = np.asarray(losses, dtype=np.float64)', ''))


def test_real_build_exact_submitted_settings_and_single_use(tmp_path):
    row = {}
    alg = lookahead.build(REFERENCE, tmp_path, row, 201108)
    assert row['algorithm_source']['submitted_fork_sha256'] == 'aa26cd2561287bffca3846822af56312620cdf7553486047d667777796405c71'
    assert alg.inner.select_keep_moments is False
    assert alg.inner.deme2_kick_schedule == (.32, .52)
    assert tuple(alg.inner.select_fracs) == (.5, .8)
    assert row['proposal']['evaluations'] == 0
    alg.used = True
    with pytest.raises(ValueError, match='once'):
        alg.optimize(None)


def initialize(tmp_path):
    row = {}
    state = State(tmp_path, row)
    x = np.arange(48, dtype=float).reshape(16, 3)/10
    m, v, age = np.zeros_like(x), np.zeros_like(x), np.zeros(16, int)
    state.evaluation_counts = (1024, 1040)
    state.evaluation_times = np.ones(16)
    obj = SimpleNamespace(time_elapsed=1., time_steps=[1.])
    loss, grad, flags, penalty = np.ones(16), np.ones_like(x), np.ones(16, bool), np.zeros(16)
    state.evaluated(1, obj, x, m, v, age, loss, grad, flags, penalty)
    row['selected_starts'] = retain(tmp_path/'starts.npz', dict(candidates=x))
    return row, state, x, m, v, age


def test_five_actual_updates_interpolate_half_and_keep_moments(tmp_path):
    _, state, x, m, v, age = initialize(tmp_path)
    anchor = x.copy()
    m[:], v[:], age[:] = .3, .8, 17
    originals = [a.copy() for a in (m, v, age)]
    for step in range(1, 6):
        x = state.advance(step, x+1, m, v, age)
        np.testing.assert_allclose(x, anchor+(step if step < 5 else 2.5), rtol=0, atol=2e-15)
    for actual, before in zip((m, v, age), originals, strict=True):
        np.testing.assert_array_equal(actual, before)
    np.testing.assert_array_equal(state.count, 0)
    np.testing.assert_array_equal(state.anchor, x)


def test_replacement_resets_only_its_anchor_and_local_counter(tmp_path):
    _, state, x, m, v, age = initialize(tmp_path)
    for step in range(1, 4):
        x = state.advance(step, x+1, m, v, age)
    old_anchor = state.anchor.copy()
    x[2] = -10
    state.reset('rescue', 3, [2], x, m, v, age)
    np.testing.assert_array_equal(state.anchor[2], -10)
    np.testing.assert_array_equal(state.anchor[3:], old_anchor[3:])
    for step in (4, 5):
        x = state.advance(step, x+1, m, v, age)
    assert state.count[2] == 2 and state.count[3] == 0
    np.testing.assert_array_equal(x[2], -8)
    with pytest.raises(ValueError, match='reset slots'):
        state.reset('rescue', 5, [1, 1], x, m, v, age)


def test_actual_evaluated_handoff_and_offline_replay(tmp_path):
    row, state, x, m, v, age = initialize(tmp_path)
    values = np.ones(1024+16*11)
    flags = np.ones_like(values, dtype=bool)
    for step in range(1, 12):
        if step > 1:
            state.evaluation_counts = (1024+16*(step-1), 1024+16*step)
            state.evaluation_times = np.full(16, step)
            state.evaluated(step, SimpleNamespace(time_elapsed=step, time_steps=[step]), x, m, v, age,
                np.ones(16), np.ones_like(x), np.ones(16, bool), np.zeros(16))
        m += .1
        v += .2
        age += 1
        x = state.advance(step, x+1, m, v, age)
        if step == 7:
            x[1] = -1
            m[1], v[1], age[1] = 0, 0, 0
            state.reset('kick', step, [1], x, m, v, age)
        state.end_wave(x)
    state.finish()
    assert replay(row, tmp_path, values, flags)['interpolated_slots'] == 31
    assert row['lookahead_audit']['finished']
    state.finish()  # Idempotent failure-path finalization.
    values[1024] += 1
    with pytest.raises(AssertionError):
        replay(row, tmp_path, values, flags)


def test_evaluation_never_reuses_pre_interpolation_point(tmp_path):
    _, state, x, m, v, age = initialize(tmp_path)
    for step in range(1, 6):
        x = state.advance(step, x+1, m, v, age)
    state.end_wave(x)
    state.evaluation_counts = (1104, 1120)
    with pytest.raises(AssertionError, match='evaluated coordinates'):
        state.evaluated(6, SimpleNamespace(time_elapsed=6., time_steps=[6.]), x+1, m, v, age,
            np.ones(16), np.ones_like(x), np.ones(16, bool), np.zeros(16))


def test_selection_global_clear_resets_anchors_without_claiming_scores(tmp_path):
    row, state, x, m, v, age = initialize(tmp_path)
    for step in range(1, 6):
        x = state.advance(step, x+1, m, v, age)
    x[8:] = -2
    state.reset('selection', 5, np.arange(16), x, m, v, age)
    np.testing.assert_array_equal(state.anchor, x)
    np.testing.assert_array_equal(state.count, 0)
    state.finish()
    assert row['lookahead_audit']['evaluated_after_event'] == 0
    assert sum(c['kind'] == 'evaluated' for c in row['lookahead_audit']['chunks']) == 1
    json.dumps(row)


def test_actual_source_places_interpolation_before_rescue_and_final_handoff():
    tree = ast.parse(lookahead.source_text(REFERENCE.read_text()))
    calls = {ast.unparse(n.func): n.lineno for n in ast.walk(tree)
             if isinstance(n, ast.Call) and ast.unparse(n.func).startswith('self._lookahead.')}
    resets = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
              and ast.unparse(n.func) == 'self._lookahead.reset']
    position = {ast.literal_eval(n.args[0]): n.lineno for n in resets}
    assert calls['self._lookahead.evaluated'] < calls['self._lookahead.advance']
    assert calls['self._lookahead.advance'] < position['rescue'] < position['selection'] < position['kick']
    assert position['kick'] < calls['self._lookahead.end_wave']


def test_buffered_records_reject_byte_tampering(tmp_path):
    row, state, x, m, v, age = initialize(tmp_path)
    for step in range(1, 7):
        if step == 6:
            state.evaluation_counts = (1104, 1120)
            state.evaluated(step, SimpleNamespace(time_elapsed=step, time_steps=[step]), x, m, v, age,
                np.ones(16), np.ones_like(x), np.ones(16, bool), np.zeros(16))
        x = state.advance(step, x+1, m, v, age)
        state.end_wave(x)
    state.finish()
    item = row['lookahead_audit']['chunks'][0]
    with (tmp_path/item['file']).open('ab') as stream:
        stream.write(b'changed')
    with pytest.raises(ValueError, match='identity'):
        replay(row, tmp_path, np.ones(1120), np.ones(1120, bool))


def test_complete_offline_pilot_validator_reconstructs_s_admission_and_tail(tmp_path):
    row = dict(method_mechanism=dict(lookahead.MECHANISM),
               proposal=dict(method='none', evaluations=0, generations=0))
    state = State(tmp_path, row)
    pool = np.random.default_rng(23).normal(size=(1024, 3))
    merits = np.arange(1024, dtype=float)
    chosen, distance = [0], np.linalg.norm(pool[:64]-pool[0], axis=1)
    while len(chosen) < 16:
        idx = int(np.argmax(distance))
        chosen.append(idx)
        distance = np.minimum(distance, np.linalg.norm(pool[:64]-pool[idx], axis=1))
    x = pool[chosen].copy()
    row['initial_screen'] = retain(tmp_path/'initial.npz', dict(candidates=pool,
        merits=merits, losses=merits, feasible=np.ones(1024, bool)))
    row['selected_starts'] = retain(tmp_path/'starts.npz', dict(candidates=x))
    row['lookahead_audit']['bounds'] = [[0., 0., 0.], [1., 1., 1.]]
    trace = [dict(seconds=0., losses=merits.tolist(), feasible=[True]*1024)]
    m, v, age = np.zeros_like(x), np.zeros_like(x), np.zeros(16, int)
    for step in range(1, 7):
        state.evaluation_counts = (1024+16*(step-1), 1024+16*step)
        state.evaluation_times = np.full(16, step)
        state.evaluated(step, SimpleNamespace(time_elapsed=step, time_steps=[step]),
            x, m, v, age, np.ones(16), np.ones_like(x), np.ones(16, bool), np.zeros(16))
        trace.append(dict(seconds=step, losses=[1.]*16, feasible=[True]*16))
        x = state.advance(step, x+1, m, v, age)
        state.end_wave(x)
    state.finish()
    (tmp_path/'curve.json').write_text(json.dumps(trace))
    assert lookahead.verify(row, tmp_path, pilot=True)['interpolated_slots'] == 16
    with pytest.raises(ValueError, match='selection schedule'):
        lookahead.verify(row, tmp_path, pilot=False)


def test_incumbent_uses_each_chunks_actual_deadline_timestamp(tmp_path):
    _, state, x, m, v, age = initialize(tmp_path)
    x = state.advance(1, x+1, m, v, age)
    state.end_wave(x)
    state.evaluation_counts = (1040, 1056)
    state.evaluation_times = np.r_[np.full(8, 14400.), np.full(8, 14401.)]
    state.evaluated(2, SimpleNamespace(time_elapsed=14401.), x, m, v, age,
        np.r_[np.full(8, .5), np.full(8, .1)], np.ones_like(x), np.ones(16, bool), np.zeros(16))
    assert state.best_loss == .5
    assert int(state.incumbent['slot']) < 8
