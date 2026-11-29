"""`lab convergence <batch|run dir>`: is a run still improving at its end, when did it stall, curve shape.

Per run (objective clock, best feasible loss so far): values at the official checkpoints that fit in the budget
(15 min, 1 h, 4 h) and at 25/50/75/100 % of the budget; the share of the run's total gain reached at each; the last
improvement time and the stall (budget minus that time); the gain in the last 10 % and 25 % of the budget.
"still improving" means the last 10 % of the budget improved the best by more than 0.005 (a description, not a gate).
"""
from pathlib import Path

import numpy as np

from . import curves as CV
from . import paths as P
from . import runs as RU

EPS = 1e-4
LATE = 0.005


def analyse(cur, budget):
    if not cur:
        return None
    t0, first = cur[0][0], cur[0][1]
    end = CV.at(cur, budget)
    imp = [t for (t, b), (_, pb) in zip(cur[1:], cur[:-1]) if b is not None and pb is not None and b < pb - EPS]
    last = imp[-1] if imp else t0
    gain = (first - end) if end is not None else None

    def share(v):
        return None if v is None or not gain else round((first - v) / gain, 3)

    marks = {f"{m // 60}min": CV.at(cur, m) for m in P.CHECKPOINTS if m <= budget}
    fracs = {f"{int(f * 100)}%": CV.at(cur, f * budget) for f in (0.25, 0.5, 0.75, 1.0)}
    late10 = (CV.at(cur, 0.9 * budget) or end) - end if end is not None else None
    late25 = (CV.at(cur, 0.75 * budget) or end) - end if end is not None else None
    return dict(first_value_s=round(t0, 1), end=end, checkpoints=marks, fractions=fracs,
                gain_share={k: share(v) for k, v in fracs.items()}, last_improvement_s=round(last, 1),
                stall_s=round(budget - last, 1), gain_last10=late10, gain_last25=late25,
                still_improving=bool(late10 is not None and late10 > LATE), n_improvements=len(imp))


def target(spec):
    """A lab batch name, or a directory holding <run>/result.json files (any campaign's raw dir)."""
    bs = RU.batches()
    if spec in bs:
        return P.RAW / spec, [(r["key"], r["budget"]) for r in bs[spec]]
    d = Path(spec)
    if (d / "result.json").exists():
        return d.parent, [(d.name, None)]
    if d.is_dir():
        return d, [(x.name, None) for x in sorted(d.iterdir()) if (x / "result.json").exists()]
    raise SystemExit(f"{spec}: neither a lab batch nor a directory with result.json files")


def run(spec):
    import json
    d, items = target(spec)
    out = {}
    for name, budget in items:
        p = d / name / "result.json"
        budget = budget or (json.loads(p.read_text()).get("budget") if p.exists() else None)
        out[name] = analyse(CV.curve(d, name), float(budget or 0)) if budget else None
    ok = [v for v in out.values() if v]
    summ = dict(n=len(out), with_curve=len(ok),
                still_improving=sum(v["still_improving"] for v in ok),
                median_stall_s=float(np.median([v["stall_s"] for v in ok])) if ok else None,
                mean_end=float(np.mean([v["end"] for v in ok if v["end"] is not None])) if ok else None)
    return dict(spec=str(spec), runs=out, summary=summ)


def text(r):
    s = r["summary"]
    lines = [f"{r['spec']}: {s['with_curve']}/{s['n']} runs with a curve; still improving at the end: "
             f"{s['still_improving']}/{s['with_curve']}; median stall {s['median_stall_s']} s; mean end {s['mean_end']}"]
    for k, v in r["runs"].items():
        if not v:
            lines.append(f"  {k}: no curve (failed or not pulled)")
            continue
        ck = " ".join(f"{m} {x:+.3f}" if x is not None else f"{m} -" for m, x in v["checkpoints"].items())
        gs = " ".join(f"{m}:{x}" for m, x in v["gain_share"].items())
        lines.append(f"  {k}: end {v['end']:+.3f}; {ck}; gain share {gs}; last improvement {v['last_improvement_s']} s"
                     f" (stall {v['stall_s']} s); last 10 % {v['gain_last10']:+.4f} -> "
                     f"{'STILL IMPROVING' if v['still_improving'] else 'flat'}")
    return "\n".join(lines)
