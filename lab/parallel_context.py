"""Public, zero-evaluation setup for future parallel/control comparisons."""
import hashlib
import json
import jax
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem


def prepare(topology_seed, optimizer_seed, proposal_seed, seconds, objective_factory=Objective):
    if not jax.config.jax_enable_x64:
        raise ValueError('parallel comparisons require float64')
    objective = objective_factory(UIFOProblem(topology_seed=topology_seed), max_time=seconds,
        save=['batched_loss', 'batched_is_feasible'], verbose=0, display_mode='log')
    objective.set_space_mode(True)
    objective.set_seed(optimizer_seed)
    # Draw the same maximum population even for the scalar control.
    population = np.asarray(objective.random_params_unbounded(
        16, rng_key=jax.random.PRNGKey(proposal_seed)))
    base = {'problem_spec': objective.problem_spec,
            'bounds': np.asarray(objective.bounds).tolist(),
            'optimization_pairs': [list(p) for p in objective.optimization_pairs]}
    identity = {
        'base_hash': hashlib.sha256(json.dumps(base, sort_keys=True, default=str).encode()).hexdigest(),
        'population_sha256': hashlib.sha256(population.tobytes()).hexdigest(),
        'fork_fingerprints': [hashlib.sha256(row.tobytes()).hexdigest() for row in population],
        'topology_seed': topology_seed, 'optimizer_seed': optimizer_seed, 'proposal_seed': proposal_seed,
    }
    if objective.eval_count != 0 or not np.isfinite(population).all():
        raise ValueError('invalid zero-evaluation preparation')
    return objective, population, identity
