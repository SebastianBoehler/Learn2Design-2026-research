"""The four arms at equal evaluation budget.

- cold:      `keep` parallel random starts U(-1, 1) (PyTheus' initializer), budget split
             evenly, no audition (same construction as the O2 testbed).
- restarts:  M random starts -> prior rank (score) -> top K -> successive halving -> refine.
- library:   M archive donors (+ jitter) through the identical pipeline.
- shuffled:  the same donors with values permuted among same-type edges, identical pipeline.

restarts, library and shuffled differ only in where the M pool candidates come from.
Donors whose archive spec equals the test spec are excluded (no self-transfer).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

import numpy as np

from .objective import Vocabulary
from .optimize import Engine, Tracker, shuffle_same_type, successive_halving

ARMS = ("cold", "restarts", "library", "shuffled")


@dataclass
class PipelineConfig:
    budget: int = 200_000
    pool: int = 48          # M candidates prior-ranked by one value evaluation each
    audition: int = 16      # K candidates entering successive halving
    keep: int = 4           # survivors refined in parallel
    rounds: int = 2
    steps0: int = 100
    jitter: float = 0.02    # Gaussian noise added to every pool candidate (all pipeline arms)
    lr: float = 0.02
    threshold: float = 0.999
    stop_at: float | None = None


def load_library(path: str, vocab: Vocabulary, exclude_spec: str | None, min_fidelity: float) -> list[dict]:
    rows = []
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            if (r["n"], r["d"]) != (vocab.n, vocab.d) or r["spec"] == exclude_spec:
                continue
            if r["fidelity"] >= min_fidelity:
                rows.append(r)
    return rows


def build_pool(arm: str, vocab: Vocabulary, cfg: PipelineConfig, rng, donors: list[dict]) -> np.ndarray:
    if arm == "restarts":
        pool = rng.uniform(-1, 1, (cfg.pool, vocab.num_edges))
    elif arm in ("library", "shuffled"):
        if not donors:
            raise ValueError("library arms need a non-empty donor library")
        pick = rng.permutation(len(donors))[: cfg.pool]
        pool = np.array([donors[i]["weights"] for i in pick], dtype=float)
        if arm == "shuffled":
            pool = np.array([shuffle_same_type(vocab, w, rng) for w in pool])
    else:
        raise ValueError(f"no pool for arm {arm!r}")
    return np.clip(pool + cfg.jitter * rng.standard_normal(pool.shape), -1, 1)


def run_arm(arm: str, vocab: Vocabulary, target, cfg: PipelineConfig, seed: int,
            donors: list[dict] | None = None) -> dict:
    rng = np.random.default_rng(seed)
    engine = Engine(vocab, target, lr=cfg.lr)
    tracker = Tracker(cfg.budget, cfg.threshold)
    stages = {}
    if arm == "cold":
        starts = rng.uniform(-1, 1, (cfg.keep, vocab.num_edges))
        engine.adam(starts, cfg.budget // cfg.keep, tracker, cfg.stop_at)
    else:
        pool = build_pool(arm, vocab, cfg, rng, donors or [])
        losses = engine.score(pool, tracker)
        stages["prior_best_fidelity"] = 1.0 - float(losses.min())
        top = pool[np.argsort(losses)[: cfg.audition]]
        survivors = successive_halving(engine, top, tracker, cfg.rounds, cfg.steps0, cfg.keep, cfg.stop_at)
        stages["audition_end_evals"] = tracker.evals
        stages["audition_best_fidelity"] = tracker.best_fidelity
        if cfg.stop_at is None or tracker.best_fidelity < cfg.stop_at:
            engine.adam(survivors, tracker.remaining // len(survivors), tracker, cfg.stop_at)
    wall_s = tracker.finish()
    curve = [{"time_s": t, "evals": e, "best_fidelity": f} for t, e, f in tracker.curve]
    return {
        "arm": arm, "seed": seed, "n": vocab.n, "d": vocab.d,
        "best_fidelity": tracker.best_fidelity, "best_loss": 1.0 - tracker.best_fidelity,
        "evaluations": tracker.evals, "budget": cfg.budget, "locked": tracker.hit is not None,
        "time_to_threshold": tracker.hit,
        "threshold_hits": {str(k): v for k, v in sorted(tracker.hits.items())}, "wall_s": wall_s,
        "compile_s": engine.compile_s, "curve": curve, "stages": stages, "config": asdict(cfg),
        "library_size": len(donors or []),
        "best_weights": None if tracker.best_weights is None else tracker.best_weights.tolist(),
    }
