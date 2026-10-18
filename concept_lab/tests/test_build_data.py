import json
import shutil
from pathlib import Path

import pytest

from concept_lab.build_data import EvidenceError, build_bundle, write_bundle


ROOT = Path(__file__).resolve().parents[2]
EXP051 = Path("research_artifact/evidence/tables/exp051_topology_pairs.csv")
EXP052 = Path("research_artifact/evidence/tables/exp052_exp053_mechanism_forks.csv")
EXP055 = Path(".weco/overnight_a100/exp055_selector_fork/results/gate_report.json")
RAW_SNAPSHOT = Path("research_artifact/evidence/raw_snapshot.zip")


def _copy_sources(destination: Path) -> None:
    for relative in (EXP051, EXP052, RAW_SNAPSHOT):
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)


def test_builds_exact_exp051_pairs() -> None:
    dataset = build_bundle(ROOT)["datasets"]["exp051"]

    assert dataset["clock_seconds"] == 1200
    assert [row["topology_seed"] for row in dataset["rows"]] == list(range(137, 147))
    assert dataset["summary"] == pytest.approx(
        {
            "adam_mean": 2.4929128305181516,
            "candidate_mean": 1.5771897749034867,
            "mean_delta": -0.9157230556146649,
            "candidate_wins": 6,
        }
    )
    assert dataset["evidence"]["kind"] == "measured"


def test_builds_exact_common_prefix_reset_forks() -> None:
    dataset = build_bundle(ROOT)["datasets"]["exp052_053"]

    assert dataset["prefix_seconds"] == 600
    assert dataset["tail_seconds"] == 600
    assert [row["topology_seed"] for row in dataset["rows"]] == [147, 148, 149, 150]
    assert dataset["summary"] == pytest.approx(
        {
            "continue_mean": 1.0047651074129098,
            "current_reset_mean": 0.8288027124047477,
            "archive_reset_mean": 0.6663950996216091,
            "current_mean_delta": -0.17596239500816202,
            "archive_mean_delta": -0.3383700077913005,
        }
    )


def test_preserves_exp055_identity_and_no_promotion() -> None:
    dataset = build_bundle(ROOT)["datasets"]["exp055"]

    assert dataset["campaign_source_fingerprint"] == (
        "6a0ec80214e58a2c929eb399e63e62ca56dbb80f1052c8d8bb33f6e9feb7f04d"
    )
    assert dataset["analysis_class"] == "prospective-descriptive-no-promotion"
    assert dataset["submission_change_authorized"] is False
    assert dataset["prefix_seconds"] == 720
    assert dataset["tail_seconds"] == 480
    assert [row["topology_seed"] for row in dataset["rows"]] == list(range(156, 162))
    assert dataset["summary"] == pytest.approx(
        {
            "always_archive_mean_loss": 1.2570488788378646,
            "always_continue_mean_loss": 1.8161313865147921,
            "archive_win_count": 5,
            "selector_correct_count": 3,
            "selector_max_regret": 0.3280325876087673,
            "selector_mean_loss": 1.3136591542878768,
            "selector_mean_regret": 0.0598176143040318,
        }
    )
    assert dataset["evidence"]["qualification"].startswith("Prospective descriptive")


def test_builds_exp065_meta_policy_rows() -> None:
    data = build_bundle(ROOT)["datasets"]["exp065"]

    assert data["generalization_unit"] == "topology"
    assert data["posthoc_policy_hypothesis"] is True
    assert data["trained_controller"] is False
    assert data["prefix_seconds"] == 360
    assert data["tail_seconds"] == 240
    row = data["rows"][-1]
    assert (
        row["prefix_eval_count"],
        row["prefix_feasible_eval_count"],
        row["archive_eval_count"],
        row["archive_feasible_eval_count"],
        row["rescue_eval_count"],
        row["rescue_feasible_eval_count"],
        row["rescue_feasible_fraction"],
    ) == (1423, 374, 955, 1, 952, 0, 0.0)


def test_builds_exp065_from_tracked_snapshot_without_ambient_run_data(
    tmp_path: Path,
) -> None:
    _copy_sources(tmp_path)

    data = build_bundle(tmp_path)["datasets"]["exp065"]

    assert data["topology_seeds"] == [173, 174, 175, 176, 177]


def test_missing_source_fails_closed(tmp_path: Path) -> None:
    with pytest.raises(EvidenceError, match="exp051_topology_pairs.csv"):
        build_bundle(tmp_path)


def test_contradictory_delta_names_rejected_source(tmp_path: Path) -> None:
    _copy_sources(tmp_path)
    path = tmp_path / EXP051
    text = path.read_text()
    path.write_text(text.replace("-0.014912969934952613,true", "9.0,true", 1))

    with pytest.raises(EvidenceError, match="exp051_topology_pairs.csv"):
        build_bundle(tmp_path)


def test_generated_bundle_is_byte_deterministic(tmp_path: Path) -> None:
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"

    write_bundle(ROOT, first)
    write_bundle(ROOT, second)

    assert first.read_bytes() == second.read_bytes()
    assert json.loads(first.read_text())["schema_version"] == 2


def test_tracked_bundle_matches_the_snapshot_backed_builder(tmp_path: Path) -> None:
    generated = tmp_path / "evidence.json"

    write_bundle(ROOT, generated)

    assert generated.read_bytes() == (
        ROOT / "docs/explainer/concept-lab/data/evidence.json"
    ).read_bytes()
