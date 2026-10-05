from datetime import datetime, timezone
import json

import pytest

from lab.research_context import render_context


NOW = datetime(2026, 9, 28, tzinfo=timezone.utc)


@pytest.fixture
def context_root(tmp_path):
    current = tmp_path / "submissions/current"
    current.mkdir(parents=True)
    (current / "manifest.json").write_text(json.dumps({
        "codabench_submission_id": 213, "source_sha256": "exact-source",
    }))
    (tmp_path / "STATUS.md").write_text("Current campaign: exact approved jobs only.")
    return tmp_path


def test_context_reads_current_status_and_submission_without_historical_files(context_root):
    text = render_context(context_root, NOW)
    assert "Current campaign: exact approved jobs only." in text
    assert "Submitted artifact: 213, SHA256 exact-source." in text
    assert NOW.isoformat() in text
    assert "does not inspect the cluster" in text
    assert "Short screens do not establish four-hour performance" in text
    assert "docs/scoring.md" in text


def test_historical_plans_and_ledgers_do_not_control_current_briefing(context_root):
    historical = context_root / "lab"
    historical.mkdir()
    for name in ("round2.json", "round2_usage.json"):
        (historical / name).write_text("broken historical artifact")
    text = render_context(context_root, NOW)
    assert "Current campaign:" in text
    assert "GPUh" not in text
    assert "hours remaining" not in text
    assert "two sustained GPUs" not in text


def test_context_reflects_status_updates(context_root):
    (context_root / "STATUS.md").write_text("Campaign complete; see retained results.")
    assert "Campaign complete; see retained results." in render_context(context_root, NOW)
    assert "Current campaign:" not in render_context(context_root, NOW)


@pytest.mark.parametrize("name", ["STATUS.md", "submissions/current/manifest.json"])
def test_missing_authority_file_is_an_error(context_root, name):
    (context_root / name).unlink()
    with pytest.raises(FileNotFoundError):
        render_context(context_root, NOW)


def test_malformed_submission_identity_is_an_error(context_root):
    (context_root / "submissions/current/manifest.json").write_text("{}")
    with pytest.raises(KeyError, match="codabench_submission_id"):
        render_context(context_root, NOW)
