"""Pre-registered HX6 summaries from the archived round records (archive/<arm>/rounds/rNN.json). Effect sizes with
bootstrap intervals; no pass/fail thresholds (protocol, analysis plan).

Block-2 amendment (December 1): every "d300" quantity below is the arm's primary read, 300 s in block 1 and 1,200 s in
block 2 (`primary_at_s` per row); block 2 also reports the 300-s filter as `best_filter_d300`. Contrasts stay within a
block, so they never mix horizons.
"""
import json
import random

from . import metrics as M
from . import quota as Q
from . import study as S

B = 4000


def records(arm):
    d = S.archive(arm) / "rounds"
    return [json.loads(f.read_text()) for f in sorted(d.glob("r*.json"))] if d.exists() else []


def boot(xs, stat, seed=0):
    if len(xs) < 2:
        return None, None
    rng = random.Random(seed)
    v = sorted(stat([rng.choice(xs) for _ in xs]) for _ in range(B))
    return v[int(0.025 * B)], v[int(0.975 * B) - 1]


def slope(pts):
    """OLS slope of y on x for [(x, y)]."""
    if len({x for x, _ in pts}) < 2:
        return None
    mx = sum(x for x, _ in pts) / len(pts)
    my = sum(y for _, y in pts) / len(pts)
    return sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)


def spearman(pts):
    if len(pts) < 3:
        return None

    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for k, i in enumerate(o):
            r[i] = float(k)
        return r
    rx, ry = rank([x for x, _ in pts]), rank([y for _, y in pts])
    return slope(list(zip(rx, ry))) if len(set(rx)) > 1 else None


def screen_context(arm, recs):
    """Per scored screen: (d300, context at the submitting call, compaction epoch, calls since compaction)."""
    lab = M.archive_lab(arm)
    calls = sorted((c for r in recs for f in r.get("context_by_call", []) for c in f["calls"]), key=lambda c: c["t"])
    first = M.screens(lab) if lab.exists() else {}
    out = []
    for r in recs:
        for b, s in r["screens"].items():
            t = first.get(b, (None, None))[1]
            prev = [c for c in calls if t and c["t"] <= t]
            dp = s.get("d_primary", s["d300"])
            if dp is not None and prev:
                c = prev[-1]
                out.append(dict(batch=b, round=r["round"], d300=dp, context=c["context"], epoch=c["epoch"],
                                age_calls=c["age_calls"]))
    return out


def arm_summary(arm):
    recs = records(arm)
    rows, best = [], None
    for r in recs:
        r = dict(r, best_d300=r.get("best_primary", r["best_d300"]), d300_filter=r["best_d300"])
        if r["best_d300"] is not None:
            best = r["best_d300"] if best is None else min(best, r["best_d300"])
        p = r.get("probe") or {}
        ctx = [c for c in r.get("context", []) if c.get("n_calls")]
        rows.append(dict(round=r["round"], best_d300=r["best_d300"], best_so_far=best, n_screens=len(r["screens"]),
                         mean_d300=(lambda v: sum(v) / len(v) if v else None)(
                             [s.get("d_primary", s["d300"]) for s in r["screens"].values()
                              if s.get("d_primary", s["d300"]) is not None]),
                         best_filter_d300=r["d300_filter"], primary_at_s=r.get("primary_at_s", 300),
                         gpu_h=r["gpu_h"], new_families=len(r["new_families"]), noise_chasing=len(r["noise_chasing"]),
                         repeats=sum(1 for v in r["novelty"].values() if v["method_repeat"]),
                         lesson=p.get("lesson_frac"), history=p.get("history_frac"), probe_tools=bool(p.get("used_tools")),
                         context_max=max((c["context_max"] for c in ctx), default=None),
                         compactions=sum(len(c["compactions"]) for c in ctx), audit=len(r.get("audit", []))))
    pts = [(x["round"], x["best_d300"]) for x in rows if x["best_d300"] is not None]
    sl = slope(pts)
    ci = boot(pts, lambda s: slope(s) if len({x for x, _ in s}) > 1 else 0.0)
    sc = screen_context(arm, recs)
    return dict(arm=arm, rows=rows, slope_best_d300_per_round=sl, slope_ci=ci, final_best=best,
                rho_d300_context=spearman([(x["context"], x["d300"]) for x in sc]),
                rho_d300_age=spearman([(x["age_calls"], x["d300"]) for x in sc]), screens_with_context=sc,
                rounds_done=Q.last_closed(M.archive_lab(arm)) if M.archive_lab(arm).exists() else 0)


def contrasts(summ):
    """Within each block: per-round best d300 differences between arms over common rounds (round bootstrap)."""
    out = []
    by = {}
    for a, s in summ.items():
        by.setdefault(S.ARMS[a]["block"], {})[a] = {r["round"]: r["best_d300"] for r in s["rows"]}
    for blk, arms in by.items():
        names = sorted(arms)
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                common = [(arms[x][r], arms[y][r]) for r in arms[x] if r in arms[y]
                          and arms[x][r] is not None and arms[y][r] is not None]
                diffs = [u - v for u, v in common]
                out.append(dict(block=blk, contrast=f"{x}-{y}", rounds=len(diffs),
                                mean=sum(diffs) / len(diffs) if diffs else None,
                                ci=boot(diffs, lambda s: sum(s) / len(s))))
    return out


def run():
    summ = {a: arm_summary(a) for a in S.ARMS if records(a)}
    return dict(arms=summ, contrasts=contrasts(summ))


def _f(x, n=3):
    return "-" if x is None else (f"{x:+.{n}f}" if isinstance(x, float) else str(x))


def text(r):
    lines = []
    for a, s in r["arms"].items():
        lines.append(f"{a} ({S.ARMS[a]['kind']}, block {S.ARMS[a]['block']}, primary {S.primary_at(a)} s; "
                     f"'d300' below = the primary read): rounds {len(s['rows'])}, final best d300 {_f(s['final_best'])}, "
                     f"slope per round {_f(s['slope_best_d300_per_round'])} CI {s['slope_ci']}, "
                     f"rho(d300, context) {_f(s['rho_d300_context'])}, rho(d300, calls since compaction) "
                     f"{_f(s['rho_d300_age'])}")
        for x in s["rows"]:
            lines.append("   r{round:02d} best {b} so-far {bs} screens {n} GPU-h {g} newfam {nf} chase {c} "
                         "lessons {l} history {h} ctxmax {cm} compactions {k} audit {au}".format(
                             round=x["round"], b=_f(x["best_d300"]), bs=_f(x["best_so_far"]), n=x["n_screens"],
                             g=x["gpu_h"], nf=x["new_families"], c=x["noise_chasing"], l=_f(x["lesson"], 2),
                             h=_f(x["history"], 2), cm=x["context_max"], k=x["compactions"], au=x["audit"]))
    for c in r["contrasts"]:
        lines.append(f"block {c['block']} {c['contrast']}: mean per-round best d300 diff {_f(c['mean'])} over "
                     f"{c['rounds']} rounds, CI {c['ci']}")
    return "\n".join(lines) or "no archived rounds"
