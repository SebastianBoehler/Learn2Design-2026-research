"""Exact submitted candidate and a strict-clock plain Adam control."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import jax.numpy as jnp
import optax
from dfbench import Objective, OptimizationAlgorithm

from protocol import CANDIDATE, CONTROL, LEARNING_RATE


def _candidate_class():
    source = Path(__file__).resolve().parent.parent / "submission_candidate_archive20_archive60" / "submission.py"
    spec = importlib.util.spec_from_file_location("exp051_exact_submission", source)
    if spec is None or spec.loader is None:
        raise RuntimeError("exact submission source cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.MyAlgorithm


class PlainAdam(OptimizationAlgorithm):
    algorithm_str = "plain_strict_clock_adam_lr02"

    def __init__(self) -> None:
        self.reset_events: list[dict] = []

    def optimize(
        self,
        objective: Objective,
        init_params=None,
        random_seed: int | None = None,
        **_kwargs,
    ) -> None:
        _, key = self.prepare(objective, unbounded=True, random_seed=random_seed)
        transform = optax.chain(optax.clip_by_global_norm(1.0), optax.adam(LEARNING_RATE))
        objective.warmup_value_and_grad_aux()
        objective.start_logging()
        params = (
            jnp.asarray(init_params)
            if init_params is not None
            else objective.random_params_unbounded(rng_key=key)
        )
        state = transform.init(params)
        while not objective.budget_exceeded:
            _, grads, _ = objective.value_and_grad_aux(params)
            updates, state = transform.update(grads, state, params)
            params = optax.apply_updates(params, updates)


def make_algorithm(arm: str):
    if arm == CONTROL:
        return PlainAdam()
    if arm == CANDIDATE:
        return _candidate_class()()
    raise ValueError(f"unknown EXP-051 arm: {arm}")
