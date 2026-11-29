"""Canned atlas views (plain text for agents; dicts for --json). Every view reads <atlas>/atlas.sqlite.

Units: loss = official loss (lower is deeper); basin = ST1 power-route basin; visits = our runs whose endpoint is in it
(method-mixed: the atlas pools every campaign, so visit shares describe where our methods ended, not a uniform start
distribution). Uncertainty: 95 % bootstrap over topologies.
"""
import sqlite3
from pathlib import Path

import numpy as np

from . import stats as S


def connect(atlas_dir):
    p = Path(atlas_dir) / "atlas.sqlite"
    if not p.exists():
        raise SystemExit(f"no atlas at {p}; run `lab atlas build`")
    return sqlite3.connect(p)


def _where(min_budget=0, campaign=None):
    w, a = ["r.objective = 'standard'", "r.budget >= ?"], [min_budget]
    if campaign:
        w.append("r.campaign = ?")
        a.append(campaign)
    return " and ".join(w), a


def topologies(con, min_budget=0, campaign=None):
    w, a = _where(min_budget, campaign)
    q = f"""select r.topology_seed, r."case", count(*), count(distinct r.design), min(r.best), avg(r.evals_per_second),
              t.n_params, t.n_dirbs, t.n_squeezers, t.n_homodyne, t.topology
            from runs r left join topologies t using(topology_seed) where {w} group by r.topology_seed order by 3 desc"""
    out = []
    for seed, case, n, nd, best, eps, npar, ndb, nsq, nh, topo in con.execute(q, a):
        b = con.execute("""select basin, count(*) from runs r join designs d using(design)
                           where r.topology_seed=? and d.basin is not null and """ + w + " group by basin",
                        [seed, *a]).fetchall()
        visits = dict(b)
        nb = len(visits)
        tot = sum(visits.values())
        t02 = [x for (x,) in con.execute("""select tm.t_own from timing tm join runs r using(run) where
                    r.topology_seed=? and tm.delta=0.02 and """ + w, [seed, *a]) if x is not None]
        ends = [x for (x,) in con.execute(f"select best from runs r where r.topology_seed=? and {w}", [seed, *a])]
        out.append(dict(topology_seed=seed, case=case, runs=n, designs=nd, best=best, median_end=float(np.median(ends)),
                        spread=float(np.std(ends)), basins=nb or None, diagnosed=tot,
                        top_share=(visits.get("B0", 0) / tot) if tot else None,
                        t_own_02_median=float(np.median(t02)) if t02 else None, evals_per_s=eps, n_params=npar,
                        n_dirbs=ndb, n_squeezers=nsq, n_homodyne=nh, topology=topo))
    return out


def text_topologies(rows):
    h = ("case            runs designs basins  best    median  sd     B0-share t02(s)  evals/s params circ sq hom")
    lines = [h]
    for r in rows:
        f = lambda v, s: (s.format(v) if v is not None else "  -  ")  # noqa: E731
        lines.append(f"{r['case']:<15} {r['runs']:>4} {r['designs']:>7} {f(r['basins'], '{:>6}')} "
                     f"{r['best']:+.3f}  {r['median_end']:+.3f}  {r['spread']:.3f}  {f(r['top_share'], '{:>7.2f}')}  "
                     f"{f(r['t_own_02_median'], '{:>6.0f}')}  {f(r['evals_per_s'], '{:>6.0f}')} "
                     f"{f(r['n_params'], '{:>6}')} {f(r['n_dirbs'], '{:>4}')} {f(r['n_squeezers'], '{:>2}')} "
                     f"{f(r['n_homodyne'], '{:>3}')}")
    lines.append("B0 = deepest power-route basin; B0-share = share of this topology's diagnosed runs ending in it; "
                 "t02 = median objective seconds to come within 0.02 of the run's own endpoint.")
    return "\n".join(lines)


def basins(con, case=None, min_budget=0, campaign=None):
    w, a = _where(min_budget, campaign)
    q = """select b.topology_seed, t."case", b.basin, b.family, b.route, b.n_designs, b.n_runs, b.best, b.median,
              b.gap_to_best from basins b left join topologies t using(topology_seed)"""
    rows = [dict(zip(("topology_seed", "case", "basin", "family", "route", "designs", "runs", "best", "median", "gap"),
                     r)) for r in con.execute(q + (' where t."case" = ?' if case else "") + " order by 1, b.rank",
                                              [case] if case else [])]
    by = {}
    for r in rows:
        by.setdefault(r["topology_seed"], []).append(r)
    per_topo = []
    for seed, bs in by.items():
        tot = sum(b["runs"] for b in bs)
        gaps = [b["gap"] for b in bs[1:]]
        per_topo.append(dict(n_basins=len(bs), top_share=bs[0]["runs"] / tot if tot else None,
                             second_gap=gaps[0] if gaps else None, singletons=sum(b["runs"] == 1 for b in bs) / len(bs)))
    summary = dict(
        n_basins=S.boot_mean([p["n_basins"] for p in per_topo]),
        top_share=S.boot_mean([p["top_share"] for p in per_topo]),
        second_gap=S.boot_mean([p["second_gap"] for p in per_topo]),
        singleton_frac=S.boot_mean([p["singletons"] for p in per_topo]),
        gaps_pooled=np.percentile([b["gap"] for b in rows if b["gap"] > 0], [10, 25, 50, 75, 90]).tolist()
        if any(b["gap"] > 0 for b in rows) else None,
        depth_vs_visits=S.spearman([b["gap"] for b in rows if b["basin"] != "B0"],
                                   [b["runs"] for b in rows if b["basin"] != "B0"]))
    return dict(rows=rows, summary=summary)


def text_basins(r, limit=8):
    lines, last = [], None
    for b in r["rows"]:
        if b["topology_seed"] != last:
            last, k = b["topology_seed"], 0
            lines.append(f"{b['case']}:")
        k += 1
        if k <= limit:
            lines.append(f"  {b['basin']:<4} best {b['best']:+.3f} median {b['median']:+.3f} gap {b['gap']:+.3f} "
                         f"runs {b['runs']:>3} designs {b['designs']:>3}  family {b['family']} route {b['route']}")
        elif k == limit + 1:
            lines.append("  ...")
    s = r["summary"]
    lines += ["summary over topologies (mean [95% bootstrap CI]):",
              f"  basins per topology {S.ci(s['n_basins'], fmt='{:.1f}')}",
              f"  share of runs ending in the deepest basin {S.ci(s['top_share'], fmt='{:.2f}')}",
              f"  gap from deepest to second basin {S.ci(s['second_gap'])}",
              f"  share of basins visited by a single run {S.ci(s['singleton_frac'], fmt='{:.2f}')}",
              f"  pooled basin gaps (p10/p25/p50/p75/p90): "
              + (" ".join(f"{g:.3f}" for g in s["gaps_pooled"]) if s["gaps_pooled"] else "n/a"),
              f"  Spearman(gap to best, runs) over non-deepest basins: rho {S.ci(s['depth_vs_visits'], 'rho')}"]
    return "\n".join(lines)
