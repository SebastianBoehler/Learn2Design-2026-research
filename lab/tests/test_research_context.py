import json
from pathlib import Path

import pytest

from lab.research_context import validate_plan


def _plan():
    return json.loads((Path(__file__).resolve().parents[2] / "lab/round2.json").read_text())


def test_current_plan_preserves_confirmation_and_total_budget():
    plan = _plan()
    assert validate_plan(plan) == 104
    confirmation = next(row for row in plan["workstreams"] if row["id"] == "confirmation")
    assert confirmation["science_gpu_hours"] == 40


def test_cannot_overbook_or_spend_confirmation_reserve_twice():
    plan = _plan()
    plan["workstreams"][0]["science_gpu_hours"] += 1
    with pytest.raises(ValueError, match="ceiling"):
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
