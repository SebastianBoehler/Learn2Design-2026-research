"""Read-only search diagnostics for a single archived run."""

import json
from pathlib import Path

import numpy as np


def inspect(run_dir, at, window):
    run = Path(run_dir)
    result = json.loads((run / "result.json").read_text())
    budget = float(result["budget"])
    at = budget if at is None else at
    if not np.isfinite(at) or not np.isfinite(window) or not 0 < window <= at <= budget:
        raise ValueError("require 0 < window <= at <= run budget")

    rec = run.with_name(f"{run.name}.rec")
    start = at - window
    report = {
        "run": str(run), "status": result["status"], "budget_s": budget,
        "at_s": at, "window_s": window, "recorded": {},
        "unavailable": ["private evaluation counts", "candidate lineage", "exact optimizer checkpoints"],
    }
    eval_path = rec / "evals.npz"
    if eval_path.is_file():
        with np.load(eval_path, allow_pickle=False) as archive:
            times, losses, feasible = (archive[field] for field in ("t", "loss", "feasible"))
        if times.ndim != 1 or times.shape != losses.shape or times.shape != feasible.shape:
            raise ValueError(f"{eval_path}: inconsistent evaluation columns")
        if not np.isfinite(times).all():
            raise ValueError(f"{eval_path}: invalid objective timestamp")
        valid = feasible.astype(bool) & np.isfinite(losses)
        recent = (times > start) & (times <= at)

        def best(t):
            rows = valid & (times <= t)
            return float(losses[rows].min()) if rows.any() else None

        prior, current = best(start), best(at)
        report["recorded"]["evaluations"] = {
            "logged_rows_in_window": int(recent.sum()),
            "feasible_logged_rows_in_window": int((recent & valid).sum()),
            "best_feasible_at_window_start": prior,
            "best_feasible_at_window_end": current,
            "observed_gain": None if prior is None or current is None else prior - current,
        }
    else:
        report["unavailable"].append("logged evaluation archive")

    chain_path = rec / "chains.npz"
    if chain_path.is_file():
        with np.load(chain_path, allow_pickle=False) as archive:
            times, live, merit = (archive[field] for field in ("t", "live", "merit"))
        if times.ndim != 1 or live.ndim != 2 or live.shape != merit.shape or len(live) != len(times):
            raise ValueError(f"{chain_path}: inconsistent snapshot columns")
        snapshots = np.flatnonzero((times >= start) & (times <= at))
        report["recorded"]["slot_snapshots"] = [
            {"time_s": float(times[i]), "active_slots": int(live[i].sum()),
             "slot_merits": [
                 float(value) if active and np.isfinite(value) else None
                 for value, active in zip(merit[i], live[i], strict=True)
             ]}
            for i in snapshots
        ]
    else:
        report["unavailable"].append("slot snapshots")
    return report


def text(report):
    lines = [f"{report['run']} · {report['status']}",
             f"Objective window ending at {report['at_s']:g} s, width {report['window_s']:g} s"]
    observed = report["recorded"].get("evaluations")
    if observed is not None:
        lines.append(f"Logged rows {observed['logged_rows_in_window']}, "
                     f"feasible {observed['feasible_logged_rows_in_window']}")
        gain = observed["observed_gain"]
        lines.append("Observed feasible gain unavailable" if gain is None else f"Observed feasible gain {gain:+.6f}")
    slots = report["recorded"].get("slot_snapshots")
    if slots is not None:
        lines.append(f"Slot snapshots {len(slots)}")
        if slots:
            lines.append(f"Last snapshot {slots[-1]['time_s']:.1f} s, {slots[-1]['active_slots']} active slots")
    lines.append("Unavailable: " + ", ".join(report["unavailable"]))
    return "\n".join(lines)
