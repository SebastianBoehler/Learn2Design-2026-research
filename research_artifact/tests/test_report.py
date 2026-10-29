from __future__ import annotations

from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[2]
SUBMITTED = ROOT / "technical_report/submission-20261104/report.pdf"


@pytest.mark.skipif(shutil.which("pdftotext") is None, reason="needs poppler's pdftotext")
def test_submitted_report_body_fits_four_pages() -> None:
    """Text, figures and acknowledgements must end by page 4; references may follow."""
    pages = subprocess.run(
        ["pdftotext", "-layout", str(SUBMITTED), "-"], check=True, capture_output=True, text=True
    ).stdout.split("\f")
    first = next(i for i, page in enumerate(pages, 1) if "Acknowledgements" in page)

    assert first <= 4
