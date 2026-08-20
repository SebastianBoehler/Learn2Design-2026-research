from pathlib import Path

from concept_lab.static_figures import FIGURE_STEMS, generate_figures


def test_generates_three_formats_for_each_figure(tmp_path: Path) -> None:
    generated = generate_figures(tmp_path)

    expected = {tmp_path / f"{stem}.{suffix}" for stem in FIGURE_STEMS for suffix in ("svg", "pdf", "png")}
    assert set(generated) == expected
    assert all(path.stat().st_size > 1000 for path in expected)


def test_every_svg_declares_schematic_evidence(tmp_path: Path) -> None:
    generate_figures(tmp_path)

    for stem in FIGURE_STEMS:
        svg = (tmp_path / f"{stem}.svg").read_text()
        assert "SCHEMATIC" in svg
        assert "not measured UIFO geometry" in svg


def test_svg_generation_is_deterministic(tmp_path: Path) -> None:
    generate_figures(tmp_path)
    before = {path.name: path.read_bytes() for path in tmp_path.glob("*.svg")}

    generate_figures(tmp_path)

    assert {path.name: path.read_bytes() for path in tmp_path.glob("*.svg")} == before
