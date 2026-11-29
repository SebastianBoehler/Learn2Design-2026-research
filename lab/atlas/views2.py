"""Atlas views: frequency bands, timing, chains and cross-topology regularities (see views.py for units)."""
import numpy as np

from . import stats as S
from .views import _where, topologies


def _lf(con):
    """{topology_seed: [(design, loss, basin, lf[50], hz[50])]} feasible designs with per-frequency loss."""
    out = {}
    q = """select d.design, d.topology_seed, d.loss, d.basin, f.k, f.hz, f.lf from designs d join freq f using(design)
           where d.feasible = 1 order by d.design, f.k"""
    cur = {}
    for design, t, loss, basin, k, hz, lf in con.execute(q):
        c = cur.setdefault(design, dict(t=t, loss=loss, basin=basin, lf=[], hz=[]))
        c["lf"].append(lf)
        c["hz"].append(hz)
    for d, c in cur.items():
        out.setdefault(c["t"], []).append((d, c["loss"], c["basin"], np.asarray(c["lf"]), np.asarray(c["hz"])))
    return out


def bands(con, nbands=5):
    """Per band: (a) share of within-topology endpoint-loss variance it carries (exact: loss = mean_f l_f, so shares
    over bands sum to 1); (b) deepest-basin minus other-basin per-band loss (negative = the deep basin is better there),
    and its share of the total gap; (c) between-basin share of the band's variance (eta squared)."""
    data = _lf(con)
    edges = np.linspace(0, 50, nbands + 1).astype(int)
    hz = next(iter(data.values()))[0][4] if data else np.zeros(50)
    labels = [f"{hz[a]:.0f}-{hz[b - 1]:.0f} Hz" for a, b in zip(edges[:-1], edges[1:])]
    var_share, gap, gap_share, eta = ([[] for _ in range(nbands)] for _ in range(4))
    for t, ds in data.items():
        if len(ds) < 3:
            continue
        L = np.stack([d[3] for d in ds])  # designs x 50
        Lb = np.stack([L[:, a:b].mean(1) for a, b in zip(edges[:-1], edges[1:])], 1)  # designs x bands
        w = np.diff(edges) / 50.0
        T = L.mean(1)
        vt = T.var()
        if vt > 1e-12:
            for j in range(nbands):
                var_share[j].append(w[j] * np.mean((Lb[:, j] - Lb[:, j].mean()) * (T - T.mean())) / vt)
        bas = [d[2] for d in ds]
        if "B0" in bas and len(set(b for b in bas if b)) > 1:
            best = {}
            for i, (d, loss, b, *_r) in enumerate(ds):
                if b and (b not in best or loss < ds[best[b]][1]):
                    best[b] = i
            others = [best[b] for b in best if b != "B0"]
            dlt = Lb[best["B0"]] - np.median(Lb[others], 0)
            tot = (w * dlt).sum()
            for j in range(nbands):
                gap[j].append(dlt[j])
                if abs(tot) > 1e-9:
                    gap_share[j].append(w[j] * dlt[j] / tot)
            for j in range(nbands):
                y = np.asarray([Lb[i, j] for i, b in enumerate(bas) if b])
                g = [b for b in bas if b]
                if y.var() > 1e-12:
                    between = sum((np.asarray(g) == k).sum() * (y[np.asarray(g) == k].mean() - y.mean()) ** 2
                                  for k in set(g)) / len(y)
                    eta[j].append(between / y.var())
    rows = [dict(band=labels[j], var_share=S.boot_mean(var_share[j]), deep_minus_other=S.boot_mean(gap[j]),
                 gap_share=S.boot_mean(gap_share[j]), eta2=S.boot_mean(eta[j])) for j in range(nbands)]
    return dict(nbands=nbands, topologies=len(data), rows=rows)


def text_bands(r):
    lines = [f"frequency bands ({r['nbands']} equal log-width bands of the 50-point grid; {r['topologies']} topologies "
             "with per-frequency loss; mean over topologies [95% CI])"]
    for x in r["rows"]:
        lines += [f"  {x['band']:<16} variance share {S.ci(x['var_share'], fmt='{:+.2f}')}",
                  f"  {'':<16} deep-basin minus other basins {S.ci(x['deep_minus_other'])}; share of the gap "
                  f"{S.ci(x['gap_share'], fmt='{:+.2f}')}; between-basin eta2 {S.ci(x['eta2'], fmt='{:.2f}')}"]
    lines.append("variance share: fraction of within-topology endpoint-loss variance the band carries (sums to 1). "
                 "deep minus other: per-band loss of the deepest basin's best design minus the median of the other "
                 "basins' best designs (negative = deep basin is better in that band).")
    return "\n".join(lines)


def timing(con, min_budget=0, campaign=None):
    """Time (objective s) to come within delta of the run's own endpoint and of the topology's best-known loss, by
    budget class. Fractions of the budget too, since budgets differ."""
    w, a = _where(min_budget, campaign)
    q = f"""select r.budget, tm.delta, tm.t_own, tm.t_top, r.topology_seed from timing tm join runs r using(run)
            where {w}"""
    by = {}
    for bud, d, to, tt, seed in con.execute(q, a):
        by.setdefault((bud, d), []).append((to, tt, seed))
    out = []
    for (bud, d), v in sorted(by.items()):
        own = [x[0] for x in v if x[0] is not None]
        hit = [x[1] is not None for x in v]
        per_topo = {}
        for to, tt, seed in v:
            per_topo.setdefault(seed, []).append(tt is not None)
        out.append(dict(budget=bud, delta=d, runs=len(v), t_own=S.boot_median(own),
                        own_frac=float(np.median(own) / bud) if own else None,
                        hit_top=S.boot_mean([np.mean(h) for h in per_topo.values()], b=1000),
                        t_top=S.boot_median([x[1] for x in v if x[1] is not None]), hit_runs=float(np.mean(hit))))
    return out


def text_timing(rows):
    lines = ["time to depth (objective s; median [95% CI]); hit = share of runs reaching within delta of the "
             "topology's best-known loss (mean over topologies)"]
    for r in rows:
        if r["runs"] < 3:
            continue
        lines.append(f"  budget {r['budget']:>6.0f} delta {r['delta']:<4} runs {r['runs']:>3}: own endpoint "
                     f"{S.ci(r['t_own'], 'median', '{:.0f}')} ({r['own_frac'] or 0:.2f} of budget); "
                     f"best-known hit {S.ci(r['hit_top'], fmt='{:.2f}')} at {S.ci(r['t_top'], 'median', '{:.0f}')}")
    return "\n".join(lines)


def chains(con, min_budget=0, campaign=None):
    """Parallel rows (chains) at run end: how far below the run's best each row ends, and how many rows end within
    delta of the run's best (several rows in one basin vs one lucky row)."""
    w, a = _where(min_budget, campaign)
    q = f"""select c.run, c.loss, r.best, r.topology_seed from chains c join runs r using(run)
            where c.kind = 'row_end' and {w}"""
    by = {}
    for run, loss, best, seed in con.execute(q, a):
        by.setdefault(run, dict(seed=seed, best=best, rows=[]))["rows"].append(loss)
    per_topo = {}
    for run, v in by.items():
        g = np.asarray(v["rows"]) - min(v["best"], min(v["rows"]))
        per_topo.setdefault(v["seed"], []).append((np.median(g), np.mean(g <= 0.02), len(g)))
    return dict(runs=len(by), median_gap=S.boot_mean([np.mean([x[0] for x in p]) for p in per_topo.values()]),
                within_02=S.boot_mean([np.mean([x[1] for x in p]) for p in per_topo.values()]),
                rows_per_run=float(np.median([x[2] for p in per_topo.values() for x in p])) if per_topo else None)


def text_chains(r):
    return (f"chains (parallel rows at run end, {r['runs']} runs, median {r['rows_per_run']} rows per run):\n"
            f"  median row gap to the run's best, mean over topologies {S.ci(r['median_gap'])}\n"
            f"  share of rows ending within 0.02 of the run's best {S.ci(r['within_02'], fmt='{:.2f}')}")


FEATURES = ("n_params", "n_dirbs", "n_squeezers", "n_homodyne", "evals_per_s")
OUTCOMES = ("best", "median_end", "spread", "basins_per_run", "top_share", "t_own_02_median")


def cross(con, min_budget=0, campaign=None, min_runs=5):
    """Spearman rho across topologies (with >= min_runs runs) between topology features and landscape outcomes."""
    rows = [r for r in topologies(con, min_budget, campaign) if r["runs"] >= min_runs]
    for r in rows:
        r["basins_per_run"] = r["basins"] / r["diagnosed"] if r["basins"] and r["diagnosed"] else None
    res = {f: {o: S.spearman([r[f] for r in rows], [r[o] for r in rows], b=1000) for o in OUTCOMES} for f in FEATURES}
    res["_outcomes"] = {o: S.spearman([r["best"] for r in rows], [r[o] for r in rows], b=1000) for o in OUTCOMES[1:]}
    return dict(topologies=len(rows), min_runs=min_runs, rho=res)


def text_cross(r):
    lines = [f"cross-topology Spearman rho [95% CI] ({r['topologies']} topologies with >= {r['min_runs']} runs)"]
    for f, os_ in r["rho"].items():
        name = "best depth" if f == "_outcomes" else f
        lines.append(f"  {name}:")
        for o, v in os_.items():
            lines.append(f"    vs {o:<16} {S.ci(v, 'rho', '{:+.2f}')}")
    lines.append("best/median_end: lower = deeper; spread = SD of run endpoints; basins_per_run = distinct power-route "
                 "basins / diagnosed runs; top_share = runs in the deepest basin; t_own_02_median = slowness.")
    return "\n".join(lines)
