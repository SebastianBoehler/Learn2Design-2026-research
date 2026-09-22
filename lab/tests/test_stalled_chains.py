"""Focused eligibility, noninterference, source and resource boundary checks."""
import ast
from pathlib import Path
import numpy as np
import pytest
from lab.stalled_chains.policy import choose, instrument, validate_change, Probe
from lab.stalled_chains.worker import assignment
from lab.stalled_chains.deploy import science_plan


def test_replaces_only_stalled_nonelite_not_recently_kicked():
    old = np.arange(16, dtype=float)
    now = old.copy()
    now[15] -= .006  # worst, but still improving: preserve it
    kicked = np.full(16, -1.)
    kicked[14] = 500  # native restart after snapshot: preserve it
    assert choose(old, now, kicked, 300).tolist() == [13, 12]
    assert not len(choose(old, old-.01, kicked, 300))


def test_nonfinite_and_wrong_shape_do_not_silently_select():
    old = np.arange(16, dtype=float)
    old[15] = np.inf
    assert 15 not in choose(old, np.arange(16.), np.full(16, -1), 300)
    with pytest.raises(ValueError):
        choose(old[:8], old, old, 300)


def test_noop_preserves_every_slot_and_replacement_preserves_survivors():
    before = dict(x=np.ones((16,3)), m=np.ones((16,3)), v=np.ones((16,3)), merit=np.arange(16.))
    after = {k:v.copy() for k,v in before.items()}
    validate_change(before, after, dict(selected=[15], applied=False))
    after['x'][15] = 2
    after['m'][15] = after['v'][15] = 0
    after['merit'][15] = np.inf
    validate_change(before, after, dict(selected=[15], applied=True))
    after['m'][3] = 0
    with pytest.raises(AssertionError):
        validate_change(before, after, dict(selected=[15], applied=True))


def test_real_native_patch_compiles_and_callback_is_inside_kick_scope():
    from lab.reset_age.patch import source_text
    source = Path('run_data/exp092/reference/rank4_compatible.py').read_text()
    patched = instrument(source_text(source, False))
    compile(patched, '<pilot>', 'exec')
    tree = ast.parse(patched)
    kick_if = next(node for node in ast.walk(tree) if isinstance(node, ast.If)
                   and any(isinstance(n, ast.FunctionDef) and n.name == '_do_kick' for n in node.body))
    assert any(isinstance(n, ast.Attribute) and n.attr == 'consider' for n in ast.walk(kick_if))
    with pytest.raises(ValueError):
        instrument(patched)


def test_pilot_only_considers_once_and_waits_for_reference(tmp_path):
    class Obj:
        time_elapsed = 899
    probe = Probe('N', tmp_path)
    merit = np.arange(16.)
    probe.observe(301., merit, np.ones(16, bool))
    values = np.ones((16,3))
    calls = []
    assert probe.consider(Obj(), merit, np.full(16, -1), values, values, values, calls.append) is None
    Obj.time_elapsed = 901
    before = probe.consider(Obj(), merit, np.full(16, -1), values, values, values, calls.append)
    probe.finish(before, values, values, values, merit)
    assert (tmp_path/'intervention.json').exists() and not calls
    assert probe.consider(Obj(), merit, np.full(16, -1), values, values, values, calls.append) is None


def test_registered_schedule_and_bounded_single_gpu(tmp_path):
    assert [(assignment(i)['topology_seed'], assignment(i)['method']) for i in range(6)] == [
        (402,'N'), (402,'P'), (402,'S'), (408,'S'), (408,'P'), (408,'N')]
    assert sum(assignment(i)['stop_seconds'] for i in range(6)) == 10800
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/stalled-test')
    spec = science_plan(tmp_path/'plan', remote, 'stalled-test-science', 'a'*64, '/usr/bin/python3')
    assert spec.gpus == 1 and spec.time_limit == '03:55:00' and spec.account == 'gehler'
    assert b'lab.stalled_chains.coordinator' in (tmp_path/'plan/job.sbatch').read_bytes()


def test_gate_requires_activation_and_both_comparators():
    from lab.stalled_chains.coordinator import assess
    rows = []
    for i in range(6):
        case = assignment(i)
        rows.append(dict(status='success', method=case['method'], assignment=case,
            identity=dict(base_hash=str(case['topology_seed'])),
            loss={'P': .1, 'N': .12, 'S': .11}[case['method']],
            screen_audit=dict(screens=[dict(arrays=dict(candidates={'sha256':'same'}))],
                              selected_starts=dict(arrays={'sha256':'same'})),
            intervention=dict(applied=case['method']=='P', seconds=901),
            followup=[dict(seconds=1770)]))
    assert assess(rows)['propose_full_budget_repeat']
    for row in rows:
        row['intervention']['applied'] = False
    assert not assess(rows)['propose_full_budget_repeat']
    rows[0]['identity']['base_hash'] = 'wrong'
    with pytest.raises(ValueError, match='bases'):
        assess(rows)
