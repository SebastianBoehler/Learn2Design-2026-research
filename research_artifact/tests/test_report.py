from __future__ import annotations

from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]


def test_submission_report_is_at_most_four_pages() -> None:
    result = subprocess.run(
        ["pdfinfo", str(ROOT / "technical_report/main.pdf")],
        check=True,
        capture_output=True,
        text=True,
    )
    match = re.search(r"^Pages:\s+(\d+)$", result.stdout, re.MULTILINE)

    assert match is not None
    assert int(match.group(1)) <= 4
