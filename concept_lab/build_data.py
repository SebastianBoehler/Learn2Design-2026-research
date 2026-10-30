"""Validate persisted evidence and emit the browser's compact data bundle."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

from lab.experiments.exp067.evidence import load_exp065_snapshot_evidence
from lab.experiments.exp067.errors import EvidenceError as RawEvidenceError
from lab.experiments.exp067.source import SnapshotEvidenceSource

from .schema import EvidenceError, EvidenceLabel


EXP051 = Path("research_artifact/evidence/tables/exp051_topology_pairs.csv")
EXP052 = Path("research_artifact/evidence/tables/exp052_exp053_mechanism_forks.csv")
EXP055 = Path(".weco/overnight_a100/exp055_selector_fork/results/gate_report.json")
EXP055_FINGERPRINT = "6a0ec80214e58a2c929eb399e63e62ca56dbb80f1052c8d8bb33f6e9feb7f04d"
EXP065_SUMMARY = Path("run_data/exp065_role_prior_action_labels/wave_a_summary.json")


def _fail(source: Path, message: str) -> EvidenceError:
    return EvidenceError(f"{source}: {message}")


def _read_text(root: Path, source: Path) -> str:
    path = root / source
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise _fail(source, str(exc)) from exc


def _finite(source: Path, value: str, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise _fail(source, f"{field} is not numeric: {value!r}") from exc
    if not math.isfinite(number):
        raise _fail(source, f"{field} is not finite")
    return number


def _close(source: Path, actual: float, expected: float, field: str) -> None:
    if not math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12):
        raise _fail(source, f"{field} mismatch: {actual} != {expected}")


def _mean(values: Iterable[float]) -> float:
    values = list(values)
    return sum(values) / len(values)


def _csv_rows(root: Path, source: Path, columns: list[str]) -> list[dict[str, str]]:
    reader = csv.DictReader(_read_text(root, source).splitlines())
    if reader.fieldnames != columns:
        raise _fail(source, f"columns {reader.fieldnames!r} != {columns!r}")
    rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise _fail(source, "malformed row")
    return rows


def _source_record(root: Path, source: Path) -> dict[str, str]:
    payload = (root / source).read_bytes()
    return {"path": source.as_posix(), "sha256": hashlib.sha256(payload).hexdigest()}


def _snapshot_raw(root: Path, source: Path) -> bytes:
    try:
        return SnapshotEvidenceSource(root).read_bytes(PurePosixPath(source.as_posix()))
    except RawEvidenceError as exc:
        raise _fail(source, str(exc)) from exc


def _build_exp051(root: Path) -> dict[str, Any]:
    columns = ["topology_seed", "adam_loss", "candidate_loss", "candidate_minus_adam", "candidate_win"]
    raw = _csv_rows(root, EXP051, columns)
    if len(raw) != 11 or raw[-1]["topology_seed"] != "mean":
        raise _fail(EXP051, "expected ten topology rows plus one mean row")
    rows: list[dict[str, Any]] = []
    for expected_seed, row in zip(range(137, 147), raw[:-1], strict=True):
        if row["topology_seed"] != str(expected_seed):
            raise _fail(EXP051, f"expected topology seed {expected_seed}")
        adam = _finite(EXP051, row["adam_loss"], "adam_loss")
        candidate = _finite(EXP051, row["candidate_loss"], "candidate_loss")
        delta = _finite(EXP051, row["candidate_minus_adam"], "candidate_minus_adam")
        _close(EXP051, delta, candidate - adam, "candidate_minus_adam")
        win = row["candidate_win"] == "true"
        if row["candidate_win"] not in {"true", "false"} or win != (delta < 0):
            raise _fail(EXP051, "candidate_win contradicts paired delta")
        rows.append({"topology_seed": expected_seed, "adam_loss": adam, "candidate_loss": candidate, "delta": delta})
    summary = {
        "adam_mean": _mean(row["adam_loss"] for row in rows),
        "candidate_mean": _mean(row["candidate_loss"] for row in rows),
        "mean_delta": _mean(row["delta"] for row in rows),
        "candidate_wins": sum(row["delta"] < 0 for row in rows),
    }
    mean_row = raw[-1]
    for field, key in (
        ("adam_loss", "adam_mean"),
        ("candidate_loss", "candidate_mean"),
        ("candidate_minus_adam", "mean_delta"),
    ):
        _close(EXP051, _finite(EXP051, mean_row[field], field), summary[key], field)
    if mean_row["candidate_win"] != f"{summary['candidate_wins']}/10":
        raise _fail(EXP051, "stored win count mismatch")
    return {
        "experiment": "EXP-051",
        "clock_seconds": 1200,
        "method": "archive20/archive60 submission candidate versus clipped Adam 0.2",
        "rows": rows,
        "summary": summary,
        "evidence": EvidenceLabel(
            "measured",
            EXP051.as_posix(),
            "Strict-clock paired public-topology screen; not an organizer four-hour score.",
        ).as_dict(),
        "source": _source_record(root, EXP051),
    }


def _build_exp052(root: Path) -> dict[str, Any]:
    columns = [
        "topology_seed",
        "continue_loss",
        "current_reset_loss",
        "archive_reset_loss",
        "current_minus_continue",
        "archive_minus_continue",
    ]
    raw = _csv_rows(root, EXP052, columns)
    if len(raw) != 5 or raw[-1]["topology_seed"] != "mean":
        raise _fail(EXP052, "expected four topology rows plus one mean row")
    rows: list[dict[str, Any]] = []
    for expected_seed, row in zip(range(147, 151), raw[:-1], strict=True):
        if row["topology_seed"] != str(expected_seed):
            raise _fail(EXP052, f"expected topology seed {expected_seed}")
        values = {key: _finite(EXP052, row[key], key) for key in columns[1:]}
        _close(
            EXP052,
            values["current_minus_continue"],
            values["current_reset_loss"] - values["continue_loss"],
            "current delta",
        )
        _close(
            EXP052,
            values["archive_minus_continue"],
            values["archive_reset_loss"] - values["continue_loss"],
            "archive delta",
        )
        rows.append({"topology_seed": expected_seed, **values})
    mapping = {
        "continue_mean": "continue_loss",
        "current_reset_mean": "current_reset_loss",
        "archive_reset_mean": "archive_reset_loss",
        "current_mean_delta": "current_minus_continue",
        "archive_mean_delta": "archive_minus_continue",
    }
    summary = {key: _mean(row[field] for row in rows) for key, field in mapping.items()}
    for key, field in mapping.items():
        _close(EXP052, _finite(EXP052, raw[-1][field], field), summary[key], field)
    return {
        "experiment": "EXP-052/053",
        "prefix_seconds": 600,
        "tail_seconds": 600,
        "rows": rows,
        "summary": summary,
        "evidence": EvidenceLabel(
            "measured", EXP052.as_posix(), "Common-state causal mechanism fork; not an end-to-end policy estimate."
        ).as_dict(),
        "source": _source_record(root, EXP052),
    }


def _build_exp055(root: Path) -> dict[str, Any]:
    payload = _snapshot_raw(root, EXP055)
    try:
        report = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise _fail(EXP055, f"invalid JSON: {exc}") from exc
    expected = {
        "analysis_class": "prospective-descriptive-no-promotion",
        "campaign_source_fingerprint": EXP055_FINGERPRINT,
        "experiment": "EXP-055R-archive-continue-selector-fork",
        "submission_change_authorized": False,
    }
    for key, value in expected.items():
        if report.get(key) != value:
            raise _fail(EXP055, f"{key} identity mismatch")
    pairs = report.get("pairs")
    if not isinstance(pairs, list) or [row.get("topology_seed") for row in pairs] != list(range(156, 162)):
        raise _fail(EXP055, "expected topology seeds 156--161")
    required = ("archive_loss", "continue_loss", "archive_minus_continue", "selector_loss", "selector_regret")
    for row in pairs:
        values = {key: _finite(EXP055, row.get(key), key) for key in required}
        _close(
            EXP055, values["archive_minus_continue"], values["archive_loss"] - values["continue_loss"], "archive delta"
        )
    computed = {
        "always_archive_mean_loss": _mean(float(row["archive_loss"]) for row in pairs),
        "always_continue_mean_loss": _mean(float(row["continue_loss"]) for row in pairs),
        "archive_win_count": sum(float(row["archive_minus_continue"]) < 0 for row in pairs),
        "selector_correct_count": sum(bool(row.get("selector_correct")) for row in pairs),
        "selector_max_regret": max(float(row["selector_regret"]) for row in pairs),
        "selector_mean_loss": _mean(float(row["selector_loss"]) for row in pairs),
        "selector_mean_regret": _mean(float(row["selector_regret"]) for row in pairs),
    }
    summary = report.get("summary")
    if not isinstance(summary, dict):
        raise _fail(EXP055, "missing summary")
    for key, value in computed.items():
        _close(EXP055, _finite(EXP055, summary.get(key), key), float(value), key)
    return {
        "experiment": report["experiment"],
        "analysis_class": report["analysis_class"],
        "campaign_source_fingerprint": report["campaign_source_fingerprint"],
        "submission_change_authorized": False,
        "prefix_seconds": 720,
        "tail_seconds": 480,
        "rows": pairs,
        "summary": summary,
        "evidence": EvidenceLabel(
            "measured",
            EXP055.as_posix(),
            "Prospective descriptive evidence only; no promotion or submission mutation was authorized.",
        ).as_dict(),
        "source": {
            "path": EXP055.as_posix(),
            "sha256": hashlib.sha256(payload).hexdigest(),
        },
    }


def _build_exp065(root: Path) -> dict[str, Any]:
    return {
        **load_exp065_snapshot_evidence(root),
        "generalization_unit": "topology",
        "posthoc_policy_hypothesis": True,
        "trained_controller": False,
        "evidence": EvidenceLabel(
            "measured",
            EXP065_SUMMARY.as_posix(),
            "Five development topologies; rule is posthoc and unvalidated.",
        ).as_dict(),
    }


def build_bundle(repo_root: Path) -> dict[str, object]:
    root = Path(repo_root).resolve()
    return {
        "schema_version": 2,
        "datasets": {
            "exp051": _build_exp051(root),
            "exp052_053": _build_exp052(root),
            "exp055": _build_exp055(root),
            "exp065": _build_exp065(root),
        },
    }


def write_bundle(repo_root: Path, output: Path) -> None:
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(build_bundle(repo_root), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    write_bundle(args.repo_root, args.output)


if __name__ == "__main__":
    main()
