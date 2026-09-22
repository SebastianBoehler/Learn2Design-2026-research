import json
from pathlib import Path

import pytest

from lab.research_context import validate_plan


def _plan():
    return json.loads((Path(__file__).resolve().parents[2] / "lab/round2.json").read_text())


def test_current_plan_preserves_confirmation_and_work_estimates():
    plan = _plan()
    assert validate_plan(plan) >= 40
    confirmation = next(row for row in plan["workstreams"] if row["id"] == "confirmation")
    assert confirmation["science_gpu_hours"] == 40


def test_deadline_budget_allows_more_than_old_gpu_ceiling():
    plan = _plan()
    original = validate_plan(plan)
    plan["workstreams"][0]["science_gpu_hours"] += 200
    assert validate_plan(plan) == original + 200
    assert validate_plan(plan) > 104


@pytest.mark.parametrize('value', [-1, float('inf'), float('nan')])
def test_work_estimates_must_be_finite_nonnegative(value):
    plan = _plan()
    plan["workstreams"][0]["science_gpu_hours"] = value
    with pytest.raises(ValueError, match="finite"):
        validate_plan(plan)


def test_cannot_schedule_review_after_deadline():
    plan = _plan()
    plan["review_ready"] = "2026-09-14T12:00:00+02:00"
    with pytest.raises(ValueError, match="ordered"):
        validate_plan(plan)


def test_plan_cannot_grant_submission_authority():
    plan = _plan()
    plan["submission_mutation_authorized"] = True
    with pytest.raises(ValueError, match="authorize"):
        validate_plan(plan)


def test_context_rejects_duplicate_usage_debits(tmp_path):
    from datetime import datetime, timezone
    from lab.research_context import render_context

    folder = tmp_path / 'lab'
    folder.mkdir()
    (folder / 'round2.json').write_text(json.dumps(_plan()))
    debit = {'resource_id': 'same-pod', 'allocated_gpu_hours_accounted': 2.64}
    (folder / 'round2_usage.json').write_text(json.dumps({'entries': [debit, debit]}))
    with pytest.raises(ValueError, match='duplicated'):
        render_context(tmp_path, datetime.now(timezone.utc))


def test_context_uses_current_status_without_expired_round2_plan(tmp_path):
    from datetime import datetime, timezone
    from lab.research_context import render_context

    (tmp_path / 'lab').mkdir()
    (tmp_path / 'lab/round2_usage.json').write_text(json.dumps({'entries': []}))
    current = tmp_path / 'submissions/current'
    current.mkdir(parents=True)
    (current / 'manifest.json').write_text(json.dumps({
        'codabench_submission_id': 213, 'source_sha256': 'exact-source',
    }))
    (tmp_path / 'STATUS.md').write_text('Current campaign: exact approved jobs only.')
    text = render_context(tmp_path, datetime(2026, 9, 22, tzinfo=timezone.utc))
    assert 'Current campaign: exact approved jobs only.' in text
    assert 'Submitted artifact: 213' in text
    assert 'Short screens do not establish four-hour performance' in text
    assert 'hours remaining' not in text
    assert 'two sustained GPUs' not in text
