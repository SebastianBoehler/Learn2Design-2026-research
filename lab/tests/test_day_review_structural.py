"""Structural mapping and phase-transition checks using retained real fixtures."""
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from lab.day_review_20261010.candidates.blocks import BLOCKS, block_indices, children, pair_members
from lab.day_review_20261010.candidates.build_structural import BASE, BASE_SOURCE, patch_source
from lab.day_review_20261010.candidates.phase_first import admitted, numeric, observation, phase_mask, pool_trace, restrict_gradient
from lab.day_review_20261010.candidates.qualify_structural import validate_structural_trace

LIBRARY = BASE / 'assets/endpoint_library.json'
needs_fixture = pytest.mark.skipif(not LIBRARY.is_file(), reason='frozen MAL4-old library unavailable')
BOUNDS = dict(db=(0, 10), angle=(-360, 360), power=(0, 200), tuning=(-360, 360),
              mass=(.01, 200), length=(.1, 4000), reflectivity=(0, 1))


def fixture():
    entries = json.loads(LIBRARY.read_text())['entries']
    target = entries[0]
    keys = list(target['kv'])
    pairs = [(ast.literal_eval(a), ast.literal_eval(b)) for a, b in (k.split('|', 1) for k in keys)]
    properties = [pair_members(pair)[0][1] for pair in pairs]
    bounds = np.array([BOUNDS[prop] for prop in properties]).T
    parents = [entry for entry in entries if entry['topology'] != target['topology']]
    vectors = np.array([[entry['kv'].get(key, target['kv'][key]) for key in keys] for entry in parents])
    context = SimpleNamespace(topology_string=target['topology'], optimization_pairs=pairs, bounds=bounds)
    return context, vectors, parents


@needs_fixture
def test_real_block_children_preserve_parents_boundary_and_atomic_groups():
    context, parents, entries = fixture()
    before = parents.copy()
    proposed, origins = children(context, parents, entries)
    assert 0 < len(proposed) <= 12
    np.testing.assert_array_equal(parents, before)
    for child, origin in zip(proposed, origins):
        recipient = before[origin['recipient_parent_index']]
        copied = origin['copied_indices']
        remaining = np.setdiff1d(np.arange(len(recipient)), copied)
        np.testing.assert_array_equal(child[remaining], recipient[remaining])
        assert np.any(child[copied] != recipient[copied])
        assert entries[origin['recipient_parent_index']]['source'] != entries[origin['donor_parent_index']]['source']
        donor = entries[origin['donor_parent_index']]
        np.testing.assert_array_equal(child[copied], [donor['kv'][key] for key in origin['copied_pair_keys']])
        allowed = block_indices(context.optimization_pairs, frozenset(map(tuple, origin['block'])))
        assert set(copied) <= set(allowed)
        assert all('boundary' not in key for key in origin['copied_pair_keys'])
    again, same_origins = children(context, parents, entries)
    np.testing.assert_array_equal(proposed, again)
    assert origins == same_origins


@needs_fixture
def test_tied_length_entire_membership_must_fit_block():
    context, _, _ = fixture()
    tied = [pair for pair in context.optimization_pairs if not isinstance(pair[0], str)]
    assert tied
    pair = tied[0]
    for block in BLOCKS:
        selected = block_indices([pair], block)
        if len(selected):
            for component, prop in pair_members(pair):
                assert prop == 'length'
                for atom in component.split('_'):
                    assert (int(atom[-2]), int(atom[-1])) in block


@needs_fixture
def test_foreign_or_invalid_bounds_fail_explicitly():
    context, parents, entries = fixture()
    invalid = parents.copy()
    invalid[0, 0] = context.bounds[1, 0] + 1
    with pytest.raises(ValueError, match='outside target bounds'):
        children(context, invalid, entries)
    bad_entries = [dict(entries[0], topology=context.topology_string), *entries[1:]]
    with pytest.raises(ValueError, match='target endpoint'):
        children(context, parents, bad_entries)


def test_twentieth_update_boundary_uses_retained_geometry_gradient():
    path = Path('run_data/geometry-20261007/hessian/w6-c3-N.npz')
    if not path.is_file():
        pytest.skip('retained geometry gradient unavailable')
    with np.load(path, allow_pickle=False) as saved:
        gradient = saved['g'].copy()[None, :]
        props = saved['names'].tolist()
    pairs = [(f'retained-coordinate-{i}', prop) for i, prop in enumerate(props)]
    mask = phase_mask(pairs)
    assert mask.any() and (~mask).any()
    for update in (0, 1, 19):
        actual = restrict_gradient(gradient, mask, update)
        np.testing.assert_array_equal(actual[:, mask], gradient[:, mask])
        assert np.all(actual[:, ~mask] == 0)
    np.testing.assert_array_equal(restrict_gradient(gradient, mask, 20), gradient)
    np.testing.assert_array_equal(restrict_gradient(gradient, mask, 89), gradient)
    assert phase_mask([(['ml11_mr12', 'length'], ['ml21_mr22', 'length'])]).tolist() == [False]


def test_nonfinite_receipts_preserve_status_without_fake_scores():
    receipt = numeric(np.array([1., np.nan, np.inf, -np.inf]))
    assert receipt['values'] == [1., None, None, None]
    assert receipt['status'] == ['finite', 'nan', 'positive-infinity', 'negative-infinity']
    json.dumps(receipt, allow_nan=False)
    with pytest.raises(ValueError, match='lengths differ'):
        pool_trace('C', np.zeros((2, 1)), 1, 0, [], [], [], 3.)


@needs_fixture
def test_hook_changes_only_audition_and_pure_helper_imports():
    source = (BASE / 'submission.py').read_text()
    assert hashlib.sha256(source.encode()).hexdigest() == BASE_SOURCE
    start, end = source.index('    def _merit_admission('), source.index('    def _build_starts(')
    for variant in ('C', 'R', 'CR'):
        changed = patch_source(source, variant)
        ast.parse(changed)
        assert changed[changed.index('    def _build_starts('):] == source[end:]
        prefix = changed[:changed.index('    def _merit_admission(')]
        prefix = prefix[:prefix.index('from candidate_blocks')] + prefix[prefix.index('\n\ndef _pair_key'):]
        assert prefix == source[:start]
        assert 'self.ma_native_min, self.ma_seconds = 4, 1800.0' in changed
        assert 'self.ma_rungs = ((512, 20), (96, 30), (32, 40))' in changed
        assert changed.count('_structural_children(ctx, extra, library_entries)') == (variant in ('C', 'CR'))
        assert changed.count('_structural_restrict(g, tuning_mask, step)') == (variant in ('R', 'CR'))
    assert len(json.loads(LIBRARY.read_text())['entries']) == 145
    assert source.count('self.mal_top = 512') == 1


def trace_fixture(variant):
    """Construct mechanics-only records from real vectors; no optical scores claimed."""
    context, parents, entries = fixture()
    child_vectors, child_origins = children(context, parents, entries) if variant != 'R' else (parents[:0], [])
    bounded = np.concatenate([parents[:16], parents[:32], parents[:5], parents, child_vectors])
    unit = np.clip((bounded - context.bounds[0]) / (context.bounds[1] - context.bounds[0]), 1e-12, 1-1e-12)
    Z = np.log(unit / (1-unit))
    corpus = [dict(role='public-corpus', entry_index=i) for i in range(5)]
    trace = pool_trace(variant, Z, 16, 32, corpus, entries, child_origins, 4.)
    mask = phase_mask(context.optimization_pairs)
    trace['phase_mask_indices'] = np.flatnonzero(mask).tolist()
    delta = np.full_like(Z, .001)
    if variant != 'C':
        delta[:, ~mask] = 0.
    at20 = Z + 20*delta
    ids = np.arange(len(Z))

    def record(indices, parameters, updates):
        # Scores are unit-test sentinels, not measurements of the retained vectors.
        item = observation(indices, parameters, np.zeros(len(indices)), np.ones(len(indices), bool),
                           np.zeros(len(indices)), np.zeros(len(indices)), float(5+updates))
        item['completed_updates'] = updates
        return item

    second = ids[:96]
    after_release = at20[second].copy()
    after_release[:, ~mask] += .001
    trace['rungs'] = [dict(index=0, updates_completed=20, completed=True,
                          pre=record(ids, Z, 0), post=record(ids, Z + 19*delta, 19)),
                      dict(index=1, updates_completed=2, completed=False,
                           pre=record(second, at20[second], 20), post=record(second, after_release, 21))]
    trace['updates_completed'] = 22
    trace['admitted'] = admitted(ids[:16], after_release[:16], np.zeros(16), 27.)
    return trace


@needs_fixture
@pytest.mark.parametrize('variant', ('C', 'R', 'CR'))
def test_actual_receipt_predicates_accept_exercised_hooks_and_reject_missing_release(variant):
    trace = trace_fixture(variant)
    result = validate_structural_trace(trace, variant)
    assert result['status'] == 'qualified' and result['updates_completed'] == 22
    assert result['children'] == (0 if variant == 'R' else 12)
    trace['rungs'][1]['post']['completed_updates'] = 20
    with pytest.raises(ValueError, match='subsequent update'):
        validate_structural_trace(trace, variant)


@needs_fixture
def test_receipt_predicates_reject_partial_mask_damage_and_fake_nonfinite_score():
    trace = trace_fixture('CR')
    child = next(item for item in trace['pool'] if item['origin']['role'] == 'block-child')
    copied = child['origin']['copied_indices'][0]
    child['parameters']['values'][copied] += .01
    with pytest.raises(ValueError, match='exact donor'):
        validate_structural_trace(trace, 'CR')
    trace = trace_fixture('R')
    outside = next(i for i in range(len(trace['pool'][0]['parameters']['values']))
                   if i not in trace['phase_mask_indices'])
    trace['rungs'][1]['pre']['parameters']['values'][0][outside] += .01
    with pytest.raises(ValueError, match='first twenty'):
        validate_structural_trace(trace, 'R')
    trace = trace_fixture('R')
    trace['rungs'][0]['pre']['losses']['values'][0] = None
    with pytest.raises(ValueError, match='finite numeric'):
        validate_structural_trace(trace, 'R')
