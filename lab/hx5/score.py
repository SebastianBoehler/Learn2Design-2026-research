"""HX5 scores (pre-registered, docs/research/2026-11-29-hx5-protocol.md).

Run value: best feasible merit on the run's objective clock at its budget (fused_runner result.json `curve`), None if
the run failed, timed out, broke prepare's limit or found nothing feasible. Paired score of a node on a stage:
per topology the mean over optimizer seeds of (node - base reference), then the mean over topologies with a
percentile bootstrap 95 % CI over topologies (lab/hx4/score.py: 4,000 resamples, seed 20261128). A missing node value
on any pair whose reference exists means no score (the node is "buggy"); a missing reference value drops the pair.
"""
import importlib.util
import json
from pathlib import Path

_spec = importlib.util.spec_from_file_location("hx4_score", Path(__file__).resolve().parents[1] / "hx4/score.py")
S4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S4)
fmt, boot_ci = S4.fmt, S4.boot_ci


def at(curve, s):
    v = [b for t, b, *_ in curve if t <= s and b is not None]
    return min(v) if v else None


def run_value(dst, name, budget):
    """(value or None, info dict) for one run directory dst/name."""
    p, side, err = dst / name / "result.json", dst / f"{name}.hx5.json", dst / f"{name}.err"
    info = dict(status="absent")
    if side.exists():
        h = json.loads(side.read_text())
        info.update(prepare_s=h.get("prepare_s"), prepare_error=(h.get("prepare_error") or "")[-1500:] or None)
    if err.exists():
        t = err.read_text(errors="replace")
        info["err_tail"] = t[-2500:]
        info["exit"] = next((l.split()[1] for l in reversed(t.splitlines()) if l.startswith("exit ")), None)
    if not p.exists():
        return None, info
    r = json.loads(p.read_text())
    info["status"] = r.get("status")
    g = (r.get("ct1") or {}).get("global_phase") or {}
    cm = (r.get("ct1") or {}).get("commit") or {}
    info.update(race_status=g.get("status"), race_evals=g.get("evals"), race_lowfi=g.get("lowfi_evals"),
                race_best=g.get("best"), handoff_top4=sorted(g.get("handoff_merits") or [])[:4],
                n_distinct=g.get("n_distinct"), handoff_source=g.get("source"), commit_prog=cm.get("prog"),
                steered_sha256=g.get("steered_sha256"), first_full_s=(g.get("trace") or [[None]])[0][0],
                wall_s=r.get("wall_seconds"))
    if r.get("status") != "success":
        return None, info
    v = at(r.get("curve") or [], budget)
    info["mid"] = at(r.get("curve") or [], budget / 2)
    info["value"] = v
    return v, info


def paired(cand, ref):
    """cand/ref: {"<case>-s<o>": value or None}."""
    return S4.paired({k: {"end": v} for k, v in cand.items()}, {k: {"end": v} for k, v in ref.items()}, "end")


def gate(screen, screen_null):
    """Screen gate (pre-registered): go to confirm when the screen point estimate is below 0 and below the screen
    null's point estimate."""
    return screen["score"] is not None and screen["score"] < min(0.0, screen_null["score"])


def accepted(confirm, confirm_null, incumbent_confirm=None):
    """Acceptance (pre-registered): the confirm CI's upper end is below min(0, confirm null point estimate), and the
    confirm score is below the current incumbent's confirm score (0 for the base)."""
    if confirm["score"] is None or confirm["ci"][1] is None:
        return False
    bar = min(0.0, confirm_null["score"])
    inc = 0.0 if incumbent_confirm is None else incumbent_confirm
    return confirm["ci"][1] < bar and confirm["score"] < inc
