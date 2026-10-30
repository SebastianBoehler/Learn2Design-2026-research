"""Tests that read raw results which are not committed skip instead of failing.

Most of `run_data/` (about 136 GB) is not tracked. A test whose import or run fails with a missing
file under `run_data/` reports "skipped: needs untracked raw data" in a checkout without that data,
and runs unchanged where the data is present.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

RAW = "run_data/"
MISSING_RAW = re.compile(r"FileNotFoundError: \[Errno 2\] No such file or directory: '[^']*run_data/")


def _missing_raw(excinfo) -> str | None:
    """The missing raw path if the failure names a missing file under run_data/, else None."""
    if excinfo is None:
        return None
    exc = excinfo.value
    while exc is not None:
        if isinstance(exc, FileNotFoundError) and RAW in str(exc.filename or ""):
            return str(exc.filename)
        if isinstance(exc, ValueError) and str(exc).startswith("missing evidence") and RAW in str(exc):
            return str(exc)
        exc = exc.__cause__ or exc.__context__
    return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    missing = _missing_raw(call.excinfo) if report.failed else None
    if missing:
        report.outcome, report.longrepr = (
            "skipped",
            (str(item.path), item.location[1], f"needs untracked raw data: {missing}"),
        )


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    report = (yield).get_result()
    if report.failed and getattr(report, "longrepr", None) is not None:
        if MISSING_RAW.search(str(report.longrepr)):
            report.outcome, report.longrepr = "skipped", (str(collector.path), 0, "needs untracked raw data")


def pytest_collection_modifyitems(config, items):
    """In the public export, tests of fingerprints over scrubbed frozen sources are expected to fail."""
    manifest = Path(__file__).with_name("RELEASE_MANIFEST.json")
    if not manifest.exists():
        return
    known = set(json.loads(manifest.read_text()).get("scrubbed_fingerprint_tests", []))
    reason = "frozen source scrubbed for the public release (see RELEASE_MANIFEST.json)"
    for item in items:
        if item.nodeid in known:
            item.add_marker(pytest.mark.xfail(reason=reason, strict=True))
