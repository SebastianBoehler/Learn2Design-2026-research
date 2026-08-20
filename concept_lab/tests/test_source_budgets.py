import json
from pathlib import Path

from concept_lab.build_data import build_bundle
from concept_lab.static_figures import FIGURE_STEMS


ROOT = Path(__file__).resolve().parents[2]


def _source_files() -> list[Path]:
    patterns = (
        "concept_lab/*.py",
        "concept_lab/tests/*.py",
        "docs/concept-lab/*.js",
        "docs/concept-lab/*.css",
        "docs/concept-lab/*.html",
        "docs/concept-lab/chapters/*.js",
    )
    return sorted({path for pattern in patterns for path in ROOT.glob(pattern)})


def test_new_source_modules_stay_within_soft_line_budget() -> None:
    oversized = {path.relative_to(ROOT).as_posix(): len(path.read_text().splitlines()) for path in _source_files() if len(path.read_text().splitlines()) > 300}

    assert oversized == {}


def test_tracked_evidence_bundle_matches_authoritative_sources() -> None:
    tracked = json.loads((ROOT / "docs/concept-lab/data/evidence.json").read_text())

    assert tracked == build_bundle(ROOT)


def test_browser_sources_declare_all_evidence_classes() -> None:
    browser_source = "\n".join(path.read_text() for path in (ROOT / "docs/concept-lab").rglob("*.js"))

    assert 'evidenceBadge("schematic"' in browser_source
    assert 'evidenceBadge("measured"' in browser_source
    assert 'evidenceBadge("inferred"' in browser_source


def test_static_svgs_state_that_geometry_is_schematic() -> None:
    for stem in FIGURE_STEMS:
        svg = (ROOT / "technical_report/figures" / f"{stem}.svg").read_text()
        assert "SCHEMATIC" in svg
        assert "not measured UIFO geometry" in svg


def test_legacy_explorer_points_to_the_verified_loss_chapter() -> None:
    compatibility = (ROOT / "docs/sensitivity_loss_explorer.html").read_text()

    assert "./concept-lab/#loss" in compatibility
    assert "plotly" not in compatibility.lower()


def test_controls_use_native_keyboard_semantics_and_reduced_motion() -> None:
    browser_source = "\n".join(path.read_text() for path in (ROOT / "docs/concept-lab").rglob("*.js"))
    styles = (ROOT / "docs/concept-lab/styles.css").read_text()

    assert 'type: "range"' in browser_source
    assert 'type: "radio"' in browser_source
    assert 'element("details"' in browser_source
    assert "prefers-reduced-motion: reduce" in styles
