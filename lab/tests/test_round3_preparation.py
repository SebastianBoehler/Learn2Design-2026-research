"""The offline proposal preserves the declared topology/optimizer assignments."""
from copy import deepcopy
import json

import pytest

from lab.round3_campaign.preparation import PLAN, assignments, prepare


def test_fixed_plan_binds_all_cases_and_separates_mechanics():
    plan = json.loads(PLAN.read_text())
    hashes = {method: method.lower() * 64 for method in ('S', 'N', 'R')}
    rows = assignments(plan, hashes)
    mechanics = [r for r in rows if r['arm'].startswith('mechanics-')]
    science = [r for r in rows if not r['arm'].startswith('mechanics-')]
    assert {r['topology_seed'] for r in mechanics} == {1276646315}
    assert {r['stop_seconds'] for r in mechanics} == {600}
    assert {r['budget_seconds'] for r in mechanics} == {14400}
    assert {r['participant_runtime_cap_seconds'] for r in mechanics} == {1500}
    for case in plan['cases']:
        actual = [r for r in science if r['case'] == case['case']]
        assert {r['method'] for r in actual} == {'S', 'N', 'R'}
        assert {r['optimizer_seed'] for r in actual} == {case['optimizer_seed']}
        assert {r['base_hash'] for r in actual} == {case['base_hash']}
        assert {r['topology_seed'] for r in actual} == {case['topology_seed']}
        assert {r['stop_seconds'] for r in actual} == {14400}
        assert {r['participant_runtime_cap_seconds'] for r in actual} == {16200}
    assert all(r['package_sha256'] == hashes[r['method']] for r in rows)


def test_no_missing_arm_or_adaptive_reserve():
    plan = deepcopy(json.loads(PLAN.read_text()))
    plan['arms'].pop()
    with pytest.raises(ValueError, match='exactly six'):
        assignments(plan, {method: 'a' * 64 for method in ('S', 'N', 'R')})


def test_preparation_never_overwrites_existing_evidence(tmp_path):
    (tmp_path / 'receipt.json').write_text('preserved')
    with pytest.raises(FileExistsError):
        prepare(tmp_path)
    assert (tmp_path / 'receipt.json').read_text() == 'preserved'
