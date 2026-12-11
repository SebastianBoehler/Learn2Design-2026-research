"""Does a learned first-rung predictor beat rank? (the cheap check for learned allocation)

Features of each lane at a fixed number of lane queries, all from the query log: best feasible loss,
lowest and current penalised loss, penalty, infeasible share, feasibility flips, acceptance, radius,
improvement slope, queries since the last record. Features and targets are rank-normalised within a
run, a ridge model is fitted on nine topologies and scored on the tenth (leave-one-topology-out).
Reads: held-out Spearman with the target, and the final-loss regret of keeping the top half or
quarter by the model against keeping them by best feasible loss (what successive halving does).

  .venv/bin/python -m lab.valley_next.fable.learned --cache CACHE --out OUT.json BATCH_DIR
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog
from lab.valley_next.fable.lanestats import spearman

CAP = 5.
NAMES = ("best_feasible", "best_penalised", "incumbent_penalised", "incumbent_penalty", "infeasible_share", "flip_rate",
         "acceptance_all", "acceptance_recent", "log_radius", "gain_second_half", "queries_since_record", "start_loss")


def features(lane, q):
    m = lane["n"] <= q
    n = lane["n"][m]
    loss = np.where(np.isfinite(lane["loss"][m]), np.minimum(lane["loss"][m], CAP), CAP)
    feasible = np.where(lane["feas"][m] & np.isfinite(lane["sens"][m]), np.minimum(lane["sens"][m], CAP), CAP)
    best = np.minimum.accumulate(feasible)
    trial = lane["kind"][m] == 1
    moved = (lane["kind"][m] == 0) | (lane["acc"][m] == 1)
    last = np.flatnonzero(moved)[-1]
    acc = lane["acc"][m][trial] == 1
    feas = lane["feas"][m][trial]
    record = np.flatnonzero(np.diff(best) < 0)
    return [best[-1], loss.min(), loss[last], min(float(np.nan_to_num(lane["pen"][m][last], nan=CAP)), CAP),
            1 - feas.mean(), float(np.mean(feas[1:] != feas[:-1])), acc.mean(), acc[-100:].mean(),
            np.log10(max(lane["radius"][m][-1], 1e-300)), best[np.searchsorted(n, q // 2)] - best[-1],
            (n[-1] - n[record[-1] + 1]) if len(record) else q, loss[0]]


def ranks(values):
    values = np.asarray(values, dtype=float)
    return (np.argsort(np.argsort(values, kind="stable"), kind="stable") + .5) / len(values) - .5


def ridge(X, y, alpha):
    return np.linalg.solve(X.T @ X + alpha * np.eye(X.shape[1]), X.T @ y)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--alpha", type=float, default=1.)
    p.add_argument("batch", type=Path)
    a = p.parse_args(argv)
    logs = [RunLog(run, a.cache) for run in sorted(a.batch.iterdir()) if (run / "result.json").exists()]
    out = dict(batch=a.batch.name, features=NAMES, results=[])
    for q, horizon in ((500, 2000), (500, None), (1000, None), (2000, None)):
        data = []
        for log in logs:
            lanes = sorted(log.bounds)
            length = {k: int(log.lane(k)["n"][-1]) for k in lanes}
            if horizon is None:  # final best: only lanes that ran long have one
                lanes = [k for k in lanes if length[k] >= .5 * max(length.values())]
            target = np.array([min(log.best_at(k, horizon or 10 ** 9), CAP) for k in lanes])
            raw = np.array([features(log.lane(k), q) for k in lanes], dtype=float)
            X = np.column_stack([ranks(raw[:, j]) for j in range(raw.shape[1])])
            data.append(dict(X=X, y=ranks(target), target=target, baseline=raw[:, 0]))
        rows = []
        for i, held in enumerate(data):
            train = [d for j, d in enumerate(data) if j != i]
            w = ridge(np.vstack([d["X"] for d in train]), np.concatenate([d["y"] for d in train]), a.alpha)
            score = held["X"] @ w
            row = dict(spearman_model=spearman(score, held["target"]), spearman_rank=spearman(held["baseline"], held["target"]))
            for share in (.5, .25):
                keep = max(1, int(len(score) * share))
                best = held["target"].min()
                row[f"regret_model_top{int(share * 100)}"] = float(held["target"][np.argsort(score, kind="stable")[:keep]].min() - best)
                row[f"regret_rank_top{int(share * 100)}"] = float(held["target"][np.argsort(held["baseline"], kind="stable")[:keep]].min() - best)
            rows.append(row)
        w = ridge(np.vstack([d["X"] for d in data]), np.concatenate([d["y"] for d in data]), a.alpha)
        summary = dict(features_at=q, target="best feasible at %d queries" % horizon if horizon else "final best feasible (lanes that ran long)",
                       lanes_per_run=len(data[0]["target"]), **{k: float(np.mean([r[k] for r in rows])) for k in rows[0]},
                       model_wins=int(sum(r["spearman_model"] > r["spearman_rank"] for r in rows)), runs=len(rows),
                       weights={n: round(float(v), 3) for n, v in zip(NAMES, w)})
        out["results"].append(dict(summary=summary, runs=rows))
        print(json.dumps(summary), flush=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
