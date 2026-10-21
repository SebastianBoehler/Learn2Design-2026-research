"""The four arms at equal evaluation budget (same construction as O3).

- cold:      `keep` parallel random starts, budget split evenly, no audition.
- restarts:  `pool` random starts -> prior rank (one value each) -> top `audition` ->
             successive halving -> refine `keep` survivors with the rest of the budget.
- library:   every archive donor (+ jitter) through the identical pipeline.
- shuffled:  the same donors with values permuted among same-type keys, identical pipeline.

restarts, library and shuffled differ only in where the pool comes from; the restarts pool
(48) matches the archive size, so prior-ranking costs agree to within a few evaluations.
Donors whose spec equals the test spec, or that fail the fidelity gate, are excluded.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

import numpy as np

from .objective import Template
from .optimize import Engine, Tracker, shuffle_same_type, successive_halving

ARMS = ("cold", "restarts", "library", "shuffled")


@dataclass
class PipelineConfig:
    budget: int = 24_000
    pool: int = 48          # restarts pool size; library arms use every donor instead
    audition: int = 16
    keep: int = 4
    rounds: int = 2
    steps0: int = 100
    jitter: float = 0.02
    lr: float = 0.03
    stop_at: float | None = None


def load_library(path: str, tpl: Template, exclude_spec: str | None, max_loss: float) -> list[dict]:
    rows = []
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r["template_dim"] != tpl.dim or r["spec"] == exclude_spec:
                continue
            if r["loss"] <= max_loss and r["inspection"]["faithful"]:
                rows.append(r)
    return rows


def build_pool(arm: str, tpl: Template, cfg: PipelineConfig, rng, donors: list[dict]) -> np.ndarray:
    if arm == "restarts":
        pool = tpl.random(rng, cfg.pool)
    elif arm in ("library", "shuffled"):
        if not donors:
            raise ValueError("library arms need a non-empty donor library")
        pool = np.array([d["x"] for d in donors], dtype=float)
        if arm == "shuffled":
            pool = np.array([shuffle_same_type(tpl, x, rng) for x in pool])
    else:
        raise ValueError(f"no pool for arm {arm!r}")
    return np.asarray(tpl.project(pool + cfg.jitter * rng.standard_normal(pool.shape)))


def run_arm(arm: str, tpl: Template, pattern, target, cfg: PipelineConfig, seed: int,
            donors: list[dict] | None = None) -> dict:
    rng = np.random.default_rng(seed)
    engine = Engine(tpl, pattern, target, lr=cfg.lr)
    tracker = Tracker(cfg.budget)
    stages = {}
    if arm == "cold":
        engine.adam(tpl.random(rng, cfg.keep), cfg.budget // cfg.keep, tracker, cfg.stop_at)
    else:
        pool = build_pool(arm, tpl, cfg, rng, donors or [])
        losses = engine.score(pool, tracker)
        order = np.argsort(losses)
        stages["prior_best_loss"] = float(losses.min())
        if donors and arm == "library":
            stages["prior_top_donors"] = [donors[i]["spec"] for i in order[:cfg.audition]]
        survivors = successive_halving(engine, pool[order[: cfg.audition]], tracker, cfg.rounds,
                                       cfg.steps0, cfg.keep, cfg.stop_at)
        stages["audition_end_evals"] = tracker.evals
        stages["audition_best_loss"] = tracker.best_loss
        if cfg.stop_at is None or tracker.best_loss > cfg.stop_at:
            engine.adam(survivors, tracker.remaining // len(survivors), tracker, cfg.stop_at)
    wall_s = tracker.finish()
    return {
        "arm": arm, "seed": seed, "best_loss": tracker.best_loss, "evaluations": tracker.evals,
        "budget": cfg.budget, "wall_s": wall_s, "compile_s": engine.compile_s,
        "curve": [{"time_s": t, "evals": e, "best_loss": l} for t, e, l in tracker.curve],
        "stages": stages, "config": asdict(cfg), "library_size": len(donors or []),
        "best_x": None if tracker.best_x is None else tracker.best_x.tolist(),
    }
