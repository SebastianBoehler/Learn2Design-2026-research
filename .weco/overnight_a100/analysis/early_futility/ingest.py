"""Discover canonical paired gates and fail closed on ambiguous evidence."""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

from models import Campaign, Exclusion, GateRule, PairCurve, RunCurve


EXCLUDED_TOKENS = {"debug", "invalid_results", "local_gate", "preflight", "smoke"}
MARGIN_EXPERIMENTS = ("EXP-045", "EXP-046", "EXP-047", "EXP-048", "EXP-049")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _finite(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"expected finite numeric {label}")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"expected finite numeric {label}")
    return number


def _experiment_id(path: Path, report: dict) -> str:
    stated = report.get("experiment")
    if isinstance(stated, str) and stated.startswith("EXP-"):
        return stated
    for part in reversed(path.parts):
        match = re.match(r"exp(\d{3}[a-z]?)", part, re.IGNORECASE)
        if match:
            return f"EXP-{match.group(1).upper()}"
    raise ValueError("gate has no EXP identifier")


def _gate_passed(report: dict) -> bool:
    gate = report.get("gate")
    value = gate.get("passed") if isinstance(gate, dict) else report.get("passed")
    if not isinstance(value, bool):
        raise ValueError("gate has no boolean passed field")
    return value


def _rule(experiment: str, pair_count: int) -> GateRule:
    if experiment.startswith("EXP-047"):
        return GateRule(7, -0.05)
    if experiment.startswith("EXP-049"):
        return GateRule(4, -0.05)
    if experiment.startswith(("EXP-045", "EXP-046", "EXP-048")):
        return GateRule(2, -0.05)
    margin = -0.05 if experiment.startswith(MARGIN_EXPERIMENTS) else 0.0
    return GateRule(max(1, pair_count // 2 + 1), margin)


def load_result(path: Path) -> RunCurve:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("result root must be an object")
    seed = data.get("topology_seed")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("result needs integer topology_seed")
    loss = _finite(
        data.get("best_feasible_loss", data.get("combined_best_feasible_loss")),
        "best_feasible_loss",
    )
    budget = _finite(data.get("budget_seconds"), "budget_seconds")
    if loss <= 0.0 or budget <= 0.0:
        raise ValueError("loss and budget must be positive")
    arm = data.get("arm") or data.get("algorithm") or path.stem.removeprefix("arm-")
    if not isinstance(arm, str) or not arm:
        raise ValueError("result needs an arm identity")
    raw_curve = data.get("feasible_loss_curve")
    if not isinstance(raw_curve, dict) or not raw_curve:
        raise ValueError("result needs a finite feasible_loss_curve")
    curve: dict[float, float | None] = {}
    for raw_fraction, raw_value in raw_curve.items():
        try:
            fraction = float(raw_fraction)
        except (TypeError, ValueError) as error:
            raise ValueError("curve fraction is not numeric") from error
        value = None if raw_value is None else _finite(raw_value, "curve loss")
        if not 0.0 < fraction <= 1.0 or (value is not None and value <= 0.0) or fraction in curve:
            raise ValueError("curve checkpoint is invalid")
        curve[fraction] = value
    raw_trace = data.get("diagnostic_trace", [])
    if not isinstance(raw_trace, list) or not all(isinstance(row, dict) for row in raw_trace):
        raise ValueError("diagnostic_trace must be a list of objects")
    base_hash = data.get("base_hash")
    if base_hash is not None and not isinstance(base_hash, str):
        raise ValueError("base_hash must be a string or null")
    return RunCurve(
        path=path,
        sha256=sha256_file(path),
        experiment=str(data.get("experiment") or "unknown"),
        seed=seed,
        arm=arm,
        base_hash=base_hash,
        budget_seconds=budget,
        final_loss=loss,
        coarse_curve=curve,
        trace=tuple(raw_trace),
    )


def _expected_pairs(report: dict) -> tuple[list[dict[str, object]], str | None]:
    losses = report.get("losses")
    if isinstance(losses, dict):
        if len(losses) != 2:
            return [], "unsupported-three-arm-gate" if len(losses) == 3 else "unsupported-gate-schema"
        arms = list(losses)
        control = report.get("control") or report.get("baseline") or arms[0]
        candidate = report.get("candidate") or arms[1]
        if control not in losses or candidate not in losses or control == candidate:
            return [], "ambiguous-arm-orientation"
        left, right = losses[control], losses[candidate]
        if not isinstance(left, dict) or not isinstance(right, dict):
            return [], "unsupported-gate-schema"
        rows = []
        for raw_seed in sorted(set(left) & set(right), key=int):
            rows.append(
                {
                    "seed": int(raw_seed),
                    "control_loss": _finite(left[raw_seed], "control loss"),
                    "candidate_loss": _finite(right[raw_seed], "candidate loss"),
                    "control_arm": str(control),
                    "candidate_arm": str(candidate),
                }
            )
        return rows, None
    pair_rows = report.get("pairs")
    if not isinstance(pair_rows, list) or not pair_rows:
        return [], "unsupported-gate-schema"
    rows = []
    for pair in pair_rows:
        if not isinstance(pair, dict):
            return [], "unsupported-gate-schema"
        seed = pair.get("topology_seed", pair.get("seed"))
        control = pair.get("control_loss", pair.get("fixed_loss"))
        candidate = pair.get("candidate_loss", pair.get("dynamic_loss"))
        if not isinstance(seed, int) or control is None or candidate is None:
            return [], "unsupported-gate-schema"
        rows.append(
            {
                "seed": seed,
                "control_loss": _finite(control, "control loss"),
                "candidate_loss": _finite(candidate, "candidate loss"),
                "reported_delta": pair.get("delta"),
            }
        )
    return rows, None


def _looks_like_result(path: Path) -> bool:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data, dict) and "topology_seed" in data and (
        "best_feasible_loss" in data or "combined_best_feasible_loss" in data
    )


def _match(rows: list[RunCurve], arm: object, loss: float) -> RunCurve:
    matches = [row for row in rows if math.isclose(row.final_loss, loss, rel_tol=0.0, abs_tol=1e-9)]
    if isinstance(arm, str):
        matches = [row for row in matches if row.arm == arm]
    if len(matches) != 1:
        raise ValueError(f"expected one matching result, found {len(matches)}")
    return matches[0]


def _load_campaign(gate_path: Path, sealed_experiment: str) -> tuple[Campaign | None, list[Exclusion]]:
    exclusions: list[Exclusion] = []
    try:
        report = json.loads(gate_path.read_text(encoding="utf-8"))
        if not isinstance(report, dict):
            raise ValueError("gate root must be an object")
        experiment = _experiment_id(gate_path, report)
        expected, reason = _expected_pairs(report)
        if reason:
            return None, [Exclusion(gate_path, experiment, reason, "gate is not a supported two-arm schema")]
        runs = []
        for path in sorted(gate_path.parent.rglob("*.json")):
            if path.name.startswith("gate_report") or any(token in path.parts for token in EXCLUDED_TOKENS):
                continue
            if not _looks_like_result(path):
                continue
            try:
                runs.append(load_result(path))
            except (OSError, json.JSONDecodeError, ValueError) as error:
                return None, [Exclusion(path, experiment, "invalid-result", str(error))]
        pairs = []
        for item in expected:
            seed = int(item["seed"])
            choices = [row for row in runs if row.seed == seed]
            control = _match(choices, item.get("control_arm"), float(item["control_loss"]))
            candidate = _match(choices, item.get("candidate_arm"), float(item["candidate_loss"]))
            if control.path == candidate.path or control.base_hash != candidate.base_hash or not math.isclose(
                control.budget_seconds, candidate.budget_seconds, rel_tol=0.0, abs_tol=1e-9
            ):
                raise RuntimeError("pair identity mismatch")
            delta = candidate.final_loss - control.final_loss
            reported = item.get("reported_delta")
            if reported is not None and not math.isclose(
                delta, _finite(reported, "reported delta"), rel_tol=0.0, abs_tol=1e-9
            ):
                raise RuntimeError("reported delta mismatch")
            pairs.append(PairCurve(experiment, seed, control, candidate, delta))
        if not pairs:
            raise ValueError("gate has no matched pairs")
        return (
            Campaign(
                experiment=experiment,
                gate_path=gate_path,
                gate_sha256=sha256_file(gate_path),
                passed=_gate_passed(report),
                sealed=experiment.startswith(sealed_experiment),
                rule=_rule(experiment, len(pairs)),
                pairs=tuple(pairs),
            ),
            exclusions,
        )
    except RuntimeError as error:
        return None, [Exclusion(gate_path, locals().get("experiment"), "pair-identity-mismatch", str(error))]
    except (OSError, json.JSONDecodeError, ValueError) as error:
        return None, [Exclusion(gate_path, locals().get("experiment"), "invalid-gate", str(error))]


def discover_campaigns(
    root: Path, sealed_experiment: str = "EXP-047"
) -> tuple[list[Campaign], list[Exclusion]]:
    campaigns: list[Campaign] = []
    exclusions: list[Exclusion] = []
    for gate_path in sorted(root.rglob("gate_report*.json")):
        if "early_stop" in gate_path.name:
            try:
                report = json.loads(gate_path.read_text(encoding="utf-8"))
                experiment = _experiment_id(gate_path, report)
            except (OSError, json.JSONDecodeError, ValueError):
                experiment = None
            exclusions.append(
                Exclusion(gate_path, experiment, "incomplete-gate", "early-stop gate is not complete")
            )
            continue
        if "local_recomputed" in gate_path.name or any(
            token in gate_path.parts for token in EXCLUDED_TOKENS
        ):
            continue
        campaign, rejected = _load_campaign(gate_path, sealed_experiment)
        exclusions.extend(rejected)
        if campaign is not None:
            campaigns.append(campaign)
    return campaigns, exclusions
