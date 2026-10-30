import json
from pathlib import Path

from concept_lab.build_data import build_bundle
from concept_lab.static_figures import FIGURE_STEMS


ROOT = Path(__file__).resolve().parents[2]


def _source_files() -> list[Path]:
    patterns = (
        "concept_lab/*.py",
        "concept_lab/tests/*.py",
        "docs/explainer/concept-lab/*.js",
        "docs/explainer/concept-lab/*.css",
        "docs/explainer/concept-lab/*.html",
        "docs/explainer/concept-lab/chapters/*.js",
    )
    return sorted({path for pattern in patterns for path in ROOT.glob(pattern)})


def test_new_source_modules_stay_within_soft_line_budget() -> None:
    oversized = {
        path.relative_to(ROOT).as_posix(): len(path.read_text().splitlines())
        for path in _source_files()
        if len(path.read_text().splitlines()) > 300
    }

    assert oversized == {}


def test_tracked_evidence_bundle_matches_authoritative_sources() -> None:
    tracked = json.loads((ROOT / "docs/explainer/concept-lab/data/evidence.json").read_text())

    assert tracked == build_bundle(ROOT)


def test_browser_sources_declare_all_evidence_classes() -> None:
    browser_source = "\n".join(path.read_text() for path in (ROOT / "docs/explainer/concept-lab").rglob("*.js"))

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
    browser_source = "\n".join(path.read_text() for path in (ROOT / "docs/explainer/concept-lab").rglob("*.js"))
    styles = (ROOT / "docs/explainer/concept-lab/styles.css").read_text()

    assert 'type: "range"' in browser_source
    assert "prefers-reduced-motion: reduce" in styles


def test_article_shell_is_static_reading_not_a_tutor_interface() -> None:
    html = (ROOT / "docs/explainer/concept-lab/index.html").read_text()
    browser_source = "\n".join(path.read_text() for path in (ROOT / "docs/explainer/concept-lab").rglob("*.js"))

    assert '<nav class="article-contents"' in html
    assert '<aside class="document-toc"' not in html
    for forbidden in (
        'element("textarea"',
        'element("details"',
        'type: "radio"',
        "Reveal comparison answers",
        "state-summary",
    ):
        assert forbidden not in browser_source


def test_article_explains_configuration_power_checks_and_human_reference() -> None:
    browser_source = "\n".join(path.read_text() for path in (ROOT / "docs/explainer/concept-lab").rglob("*.js"))

    for required in (
        "fixed experiment structure",
        "3.5 × 10⁶ W",
        "2 × 10³ W",
        "1 × 10⁻² W",
        "LIGO Voyager",
        "not a proof of global optimality",
        "It did not launch eight copies from one identical point.",
        "Parallel multistart",
        "Per-instance selection",
        "Learning to optimize",
        "It does not prove that the topology has a deep basin there.",
        "gradient clipping is a separate operation",
        "thin feasible corridor",
        "Parallelize complementary search roles",
        "perspective rendering of an analytic teaching surface",
        "Meta-learning does not seek one point shared by every surface.",
        "submission 48 applies archive reanchor and Adam reset at 20% and 60%",
    ):
        assert required in browser_source


def test_swiss_visual_system_avoids_serifs_and_decorative_left_rules() -> None:
    styles = "\n".join(path.read_text() for path in (ROOT / "docs/explainer/concept-lab").glob("*.css"))

    assert "--serif" not in styles
    assert "border-left" not in styles
    assert "font-family: var(--font)" in styles


def test_learning_article_has_no_eyebrow_labels() -> None:
    browser_source = "\n".join(
        path.read_text()
        for path in (ROOT / "docs/explainer/concept-lab").rglob("*")
        if path.suffix in {".html", ".js", ".css"}
    )

    for forbidden in (
        "eyebrow",
        "chapter-kicker",
        "rail-label",
        "panel-question",
        "concept-index",
    ):
        assert forbidden not in browser_source


def test_browser_renders_one_continuous_learning_article() -> None:
    html = (ROOT / "docs/explainer/concept-lab/index.html").read_text()
    app = (ROOT / "docs/explainer/concept-lab/app.js").read_text()

    assert '<article id="article-root"' in html
    assert "renderAllSections" in app
    assert "renderCurrentChapter" not in app
    for section_id in (
        "orientation",
        "purpose",
        "topology",
        "meta-search",
        "bounds",
        "loss",
        "search",
        "adam",
        "reset",
        "evidence",
        "reconstruct",
    ):
        assert f'id: "{section_id}"' in app
