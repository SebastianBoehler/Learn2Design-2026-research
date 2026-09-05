"""Fixed one-hour four-chain screen and continuation for prospective experiments."""
from dataclasses import dataclass
import math

import jax
import jax.numpy as jnp
import numpy as np
import optax

from lab.basin_selection import select_chain


@dataclass
class Chain:
    params: object
    optimizer_state: object
    best_feasible_loss: float | None = None
    best_finite_loss: float | None = None
    steps: int = 0

    def summary(self):
        return {'best_feasible_loss': self.best_feasible_loss,
                'best_finite_loss': self.best_finite_loss, 'steps': self.steps}


def advance_chain(objective, transform, chain, deadline):
    """Continue the same parameter/state pair up to an absolute scored deadline."""
    while not objective.budget_exceeded and objective.time_elapsed < deadline:
        before = objective.eval_count
        loss, grads, aux = objective.value_and_grad_aux(chain.params)
        accepted = objective.eval_count - before
        if accepted == 0 and objective.budget_exceeded:
            break
        if accepted != 1:
            raise ValueError('scalar evaluation did not advance exactly once')
        value = float(np.asarray(loss))
        if math.isfinite(value):
            chain.best_finite_loss = min(value, chain.best_finite_loss if chain.best_finite_loss is not None else math.inf)
            if bool(np.asarray(aux['is_feasible'])):
                chain.best_feasible_loss = min(value, chain.best_feasible_loss if chain.best_feasible_loss is not None else math.inf)
        if not np.isfinite(np.asarray(grads)).all():
            raise ValueError('nonfinite gradient in basin chain')
        updates, chain.optimizer_state = transform.update(grads, chain.optimizer_state, chain.params)
        chain.params = optax.apply_updates(chain.params, updates)
        chain.steps += 1
    return chain


def run_four_chains(objective, initial_unbounded):
    """Four eight-minute screens, then selected-state continuation to 60 minutes."""
    if not jax.config.jax_enable_x64:
        raise ValueError("basin screen requires JAX float64 enabled")
    initial = np.asarray(initial_unbounded, dtype=np.float64)
    if initial.ndim != 2 or initial.shape[0] != 4 or not np.isfinite(initial).all():
        raise ValueError('requires four finite initial parameter vectors')
    if initial.shape[1] != np.asarray(objective.bounds).shape[-1]:
        raise ValueError('proposal dimensions differ from objective')
    if objective.eval_count != 0 or float(objective.max_time) != 3600:
        raise ValueError('requires an unevaluated one-hour objective')
    objective.set_space_mode(True)
    transform = optax.chain(optax.clip_by_global_norm(1.), optax.adam(.2))
    chains = [Chain(jnp.asarray(row), transform.init(jnp.asarray(row))) for row in initial]
    objective.warmup_value_and_grad_aux()
    objective.start_logging()
    for index, chain in enumerate(chains):
        advance_chain(objective, transform, chain, 480 * (index + 1))
    screening = [chain.summary() for chain in chains]
    selected, selection = select_chain(screening)
    advance_chain(objective, transform, chains[selected], 3600)
    return {'selection': selection, 'screening': screening,
            'final_chains': [chain.summary() for chain in chains],
            'scored_seconds': float(objective.time_elapsed)}
