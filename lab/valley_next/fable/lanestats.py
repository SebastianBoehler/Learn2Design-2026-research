"""What the 4-h VALLEY-inspired query logs say about the step regime, stalls and allocation.

Per run (one topology of a batch) this reports
  * regime by lane-query bin: acceptance, the rho distribution, radius quantiles, boundary flips,
    and the gain in best feasible loss made inside the bin;
  * finalists: where their queries go (share spent after the lane is within 1e-3 of its final best);
  * selection: Spearman rank correlation between a lane's best at an early query count and later,
    the early rank of the lane that ends best, and the loss from keeping only the top k;
  * width: the spread of lane endpoints and the expected best of k random lanes.

  .venv/bin/python -m lab.valley_next.fable.lanestats --cache CACHE --out OUT.json BATCH_DIR [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog

BINS = (0, 100, 500, 2000, 4000, 8000, 16000, 32000, 64000, 128000, 256000, 10 ** 9)
CHECKS = (100, 250, 500, 1000, 2000, 4000, 8000, 16000)
TOL = 1e-3


def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 4:
        return None
    ra, rb = (np.argsort(np.argsort(np.nan_to_num(v, posinf=1e9))) for v in (a, b))
    return float(np.corrcoef(ra, rb)[0, 1])


def quantiles(values, ps=(.1, .5, .9)):
    values = np.asarray(values, float)
    values = values[np.isfinite(values)]
    return [float(np.quantile(values, p)) for p in ps] if len(values) else None


def regime(log, lanes):
    """Step statistics per lane-query bin, pooled over the given lanes."""
    out = []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        rho, radius, acc, flips, probes, gains, rows = [], [], [], [], 0, [], 0
        for k in lanes:
            lane = log.lane(k)
            m = (lane["n"] > lo) & (lane["n"] <= hi)
            if m.sum() < 20:
                continue
            trial = m & (lane["kind"] == 1)
            rows += int(m.sum())
            probes += int((m & (lane["kind"] == 2)).sum())
            rho.append(lane["rho"][trial])
            radius.append(lane["radius"][trial])
            acc.append(float(np.mean(lane["acc"][trial] == 1)))
            feas = lane["feas"][trial]
            flips.append(float(np.mean(feas[1:] != feas[:-1])))
            n, best = log.best_curve(k)
            a, b = np.searchsorted(n, [lo, min(hi, n[-1])], side="right") - 1
            if a >= 0 and np.isfinite(best[a]):
                gains.append(float(best[a] - best[b]))
        if not rho:
            continue
        rho, radius = np.concatenate(rho), np.concatenate(radius)
        rho = np.where(np.isnan(rho), -np.inf, rho)
        out.append(dict(lane_queries=[lo, hi], lanes=len(acc), accepted=float(np.mean(acc)),
                        rho_negative=float(np.mean(rho <= 0)), rho_poor=float(np.mean((rho > 0) & (rho < .25))),
                        rho_good=float(np.mean(rho > .75)), rho_q50=float(np.median(rho[np.isfinite(rho)])),
                        radius_q10_50_90=quantiles(radius), radius_below_1e6=float(np.mean(radius < 1e-6)),
                        radius_below_1e12=float(np.mean(radius < 1e-12)), flip_rate=float(np.mean(flips)),
                        probe_share=probes / rows, gain_in_bin_q50_90=quantiles(gains, (.5, .9)),
                        gain_in_bin_mean=float(np.mean(gains)) if gains else None))
    return out


def finalists(log, lanes):
    rows = []
    for k in lanes:
        n, best = log.best_curve(k)
        if not np.isfinite(best[-1]):
            continue
        settled = int(n[np.argmax(best <= best[-1] + TOL)])
        rows.append(dict(lane=k, queries=int(n[-1]), best=float(best[-1]), settled_at=settled,
                         idle_share=1 - settled / int(n[-1]),
                         radius_final=float(log.lane(k)["radius"][-1])))
    return rows


def selection(log):
    """Rank stability and the price of keeping only the top k, read from the lanes that ran longest."""
    lanes = sorted(log.bounds)
    length = {k: int(log.lane(k)["n"][-1]) for k in lanes}
    final = {k: log.best_at(k, 10 ** 9) for k in lanes}
    long_lanes = [k for k in lanes if length[k] >= .5 * max(length.values())]
    winner = min(long_lanes, key=final.get)
    out = dict(lanes=len(lanes), long_lanes=len(long_lanes), long_queries_median=float(np.median([length[k] for k in long_lanes])),
               winner=winner, best=final[winner], checks=[])
    for q in CHECKS:
        pool = [k for k in lanes if length[k] >= q]
        at = {k: log.best_at(k, q) for k in pool}
        survivors = [k for k in long_lanes if k in at]
        order = sorted(pool, key=lambda k: (at[k], k))
        keep = {}
        for count in (4, 12, 24, 48, 96):
            kept = [k for k in order[:count] if k in survivors]
            if count <= len(order) and kept:
                keep[str(count)] = float(min(final[k] for k in kept) - final[winner])
        out["checks"].append(dict(queries=q, pool=len(pool), winner_rank=order.index(winner) + 1 if winner in order else None,
                                  spearman_long=spearman([at[k] for k in survivors], [final[k] for k in survivors]),
                                  winner_value=at.get(winner), pool_best=at[order[0]], regret_top_k=keep))
    values = np.array([final[k] for k in long_lanes])
    values = values[np.isfinite(values)]
    rng = np.random.default_rng(0)
    out["endpoints"] = dict(count=len(values), mean=float(values.mean()), sd=float(values.std(ddof=1)),
                            q10_50_90=quantiles(values), best=float(values.min()),
                            expected_best_of_k={str(k): float(np.mean([rng.choice(values, k, replace=False).min()
                                                                      for _ in range(2000)]))
                                                for k in (1, 2, 4, 8, 16, 32, 64) if k <= len(values)})
    return out


def analyse(run, cache):
    log = RunLog(run, cache)
    final_events = log.events("finalists")
    final_lanes = final_events[0]["lanes"] if final_events else sorted(log.bounds)
    t, best = np.array(log.result["curve"]).T if log.result["curve"] else (np.array([0.]), np.array([np.inf]))
    at_time = {str(s): float(best[np.searchsorted(t, s, side="right") - 1]) if (t <= s).any() else None
               for s in (900, 1800, 3600, 7200, 14400)}
    return dict(run=f"{log.run.parent.name}/{log.run.name}", best=log.result["best"], queries=log.result["eval_count"],
                config={k: log.result["config"][k] for k in ("lanes", "rungs", "core", "roughness_scatter")},
                finalist_start_s=final_events[0]["t"] if final_events else None, best_at_seconds=at_time,
                replacements=len(log.events("replacement")), regime_all=regime(log, sorted(log.bounds)),
                regime_finalists=regime(log, final_lanes), finalists=finalists(log, final_lanes),
                selection=selection(log))


def summarise(rows):
    """Batch-level means of the per-run reads that the note cites."""
    fin = [f for r in rows for f in r["finalists"]]
    out = dict(runs=len(rows), mean_best=float(np.mean([r["best"] for r in rows])),
               finalists=len(fin), finalist_idle_share_q50=float(np.median([f["idle_share"] for f in fin])),
               finalist_queries_q50=float(np.median([f["queries"] for f in fin])),
               finalist_settled_at_q50=float(np.median([f["settled_at"] for f in fin])),
               finalists_radius_below_1e12=float(np.mean([f["radius_final"] < 1e-12 for f in fin])),
               replacements=sum(r["replacements"] for r in rows),
               endpoint_sd_mean=float(np.mean([r["selection"]["endpoints"]["sd"] for r in rows])), checks=[])
    for i, q in enumerate(CHECKS):
        c = [r["selection"]["checks"][i] for r in rows]
        sp = [x["spearman_long"] for x in c if x["spearman_long"] is not None]
        ranks = [x["winner_rank"] for x in c if x["winner_rank"]]
        regret = {k: float(np.mean([x["regret_top_k"][k] for x in c if k in x["regret_top_k"]]))
                  for k in ("4", "12", "24", "48", "96") if any(k in x["regret_top_k"] for x in c)}
        out["checks"].append(dict(queries=q, spearman_mean=float(np.mean(sp)) if sp else None,
                                  winner_rank_q50_max=[float(np.median(ranks)), int(max(ranks))] if ranks else None,
                                  mean_regret_top_k=regret))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("batches", nargs="+", type=Path)
    a = p.parse_args(argv)
    out = {}
    for batch in a.batches:
        runs = sorted(d for d in batch.iterdir() if (d / "result.json").exists())
        rows = [analyse(run, a.cache) for run in runs]
        out[batch.name] = dict(summary=summarise(rows), runs=rows)
        print(batch.name, json.dumps(out[batch.name]["summary"]), flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
