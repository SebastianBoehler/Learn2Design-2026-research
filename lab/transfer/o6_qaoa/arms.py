"""The six O6 arms at equal evaluation budget (pipeline as O3/O4; two literature warm starts).

- cold:      `keep` random starts (uniform over the period box), budget split evenly, no audition.
- restarts:  `pool` random starts -> prior rank (one value each) -> top `audition` ->
             successive halving -> refine `keep` survivors with the rest of the budget.
- library:   every archive donor at this depth (other graphs and sizes, + jitter), same pipeline.
- shuffled:  the same donors with gammas permuted among layers and betas among layers, same pipeline.
- interp:    INTERP (Zhou et al. 2020): `keep` random depth-1 starts, `ladder_steps` Adam steps per depth,
             interpolate to depth q + 1, ..., then the target depth with the rest of the budget.
             A depth-q evaluation costs q/p budget units.
- median:    fixed transferred angles (Galda et al. 2021 style): the element-wise median of the
             canonicalised archive donors, `keep` jittered copies refined with the whole budget.

Donors are canonicalised (family symmetries, `qaoa.canonical`) on load; this changes no donor's
value on any graph and makes medians and shuffles compare like with like.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

import numpy as np

from .optimize import Engine, Tracker, successive_halving
from .qaoa import canonical, interp_up, random_angles, shuffle_layers, wrap

ARMS = ("cold", "restarts", "library", "shuffled", "interp", "median")
POOL_ARMS = ("restarts", "library", "shuffled")


@dataclass
class PipelineConfig:
    budget: int = 16_000
    pool: int = 48          # restarts pool size; library arms use every donor instead
    audition: int = 16
    keep: int = 4
    rounds: int = 2
    steps0: int = 100
    jitter: float = 0.02
    lr: float = 0.01
    ladder_steps: int = 300  # INTERP: Adam steps per intermediate depth


def load_library(path: str, p: int, exclude_spec: str | None = None) -> list[dict]:
    """Archive rows at depth p (every stored design; no quality filter: the factory solves every graph)."""
    rows = []
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r["depth"] != p or r["spec"] == exclude_spec:
                continue
            r["x"] = canonical(np.asarray(r["x"], float), p).tolist()
            rows.append(r)
    return rows


def median_angles(donors: list[dict]) -> np.ndarray:
    return np.median(np.array([d["x"] for d in donors]), axis=0)


def build_pool(arm: str, p: int, cfg: PipelineConfig, rng, donors: list[dict]) -> np.ndarray:
    if arm == "restarts":
        return random_angles(rng, cfg.pool, p)
    if not donors:
        raise ValueError(f"arm {arm!r} needs a non-empty donor library")
    pool = np.array([d["x"] for d in donors], dtype=float)
    if arm == "shuffled":
        pool = np.array([shuffle_layers(x, p, rng) for x in pool])
    return wrap(pool + cfg.jitter * rng.standard_normal(pool.shape), p)


def run_interp(inst: dict, p: int, cfg: PipelineConfig, rng, tracker: Tracker) -> tuple[dict, float]:
    x = random_angles(rng, cfg.keep, 1)
    ladder, compile_s = [], 0.0
    tracker.budget -= cfg.keep  # reserve the target-depth scoring of the interpolated starts
    for q in range(1, p):
        eng = Engine(inst, q, lr=cfg.lr, weight=q / p)
        x, _, best, best_x = eng.adam(x, cfg.ladder_steps, tracker)
        ladder.append({"depth": q, "best_loss": float(best.min()), "evals": tracker.evals})
        compile_s += eng.compile_s
        x = np.array([interp_up(b, q) for b in best_x])
    tracker.budget += cfg.keep
    eng = Engine(inst, p, lr=cfg.lr)
    eng.score(x, tracker)
    stages = {"ladder": ladder, "interp_start_loss": tracker.best_loss, "ladder_end_evals": tracker.evals}
    eng.adam(x, int(tracker.remaining // len(x)), tracker)
    return stages, compile_s + eng.compile_s


def run_arm(arm: str, inst: dict, p: int, cfg: PipelineConfig, seed: int,
            donors: list[dict] | None = None) -> dict:
    rng = np.random.default_rng(seed)
    tracker = Tracker(cfg.budget)
    stages, compile_s = {}, 0.0
    if arm == "interp":
        stages, compile_s = run_interp(inst, p, cfg, rng, tracker)
    else:
        engine = Engine(inst, p, lr=cfg.lr)
        if arm == "cold":
            engine.adam(random_angles(rng, cfg.keep, p), cfg.budget // cfg.keep, tracker)
        elif arm == "median":
            if not donors:
                raise ValueError("arm 'median' needs a non-empty donor library")
            med = median_angles(donors)
            stages["median_x"] = med.tolist()
            stages["median_loss"] = float(engine.value(med[None])[0])  # the fixed-angle baseline, unrefined
            x = wrap(med[None] + cfg.jitter * rng.standard_normal((cfg.keep, 2 * p)), p)
            engine.adam(x, int(tracker.remaining // cfg.keep), tracker)
        else:
            pool = build_pool(arm, p, cfg, rng, donors or [])
            losses = engine.score(pool, tracker)
            order = np.argsort(losses)
            stages["prior_best_loss"] = float(losses.min())
            if arm == "library":
                stages["prior_top_donors"] = [donors[i]["spec"] for i in order[:cfg.audition]]
            survivors = successive_halving(engine, pool[order[: cfg.audition]], tracker, cfg.rounds,
                                           cfg.steps0, cfg.keep)
            stages["audition_end_evals"] = tracker.evals
            stages["audition_best_loss"] = tracker.best_loss
            engine.adam(survivors, int(tracker.remaining // len(survivors)), tracker)
        compile_s = engine.compile_s
    wall_s = tracker.finish()
    return {
        "arm": arm, "seed": seed, "best_loss": tracker.best_loss, "best_ratio": 1.0 - tracker.best_loss,
        "evaluations": tracker.evals, "budget": cfg.budget, "wall_s": wall_s, "compile_s": compile_s,
        "curve": [{"time_s": t, "evals": e, "best_loss": l} for t, e, l in tracker.curve],
        "stages": stages, "config": asdict(cfg), "library_size": len(donors or []),
        "best_x": None if tracker.best_x is None else tracker.best_x.tolist(),
    }
