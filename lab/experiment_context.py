"""Public UIFO context for future experiments, independent of any search method."""
import hashlib
import json
import math
from operator import index

import numpy as np


def public_context(objective):
    """Describe public parameters without evaluating or configuring the Objective.

    Source-power count is descriptive: zero and large counts are valid. A method
    using a particular subspace decides what to do when that subspace is empty.
    """
    pairs = objective.optimization_pairs
    base = dict(problem_spec=objective.problem_spec,
                bounds=np.asarray(objective.bounds).tolist(),
                optimization_pairs=[list(pair) for pair in pairs])
    powers = []
    for i, pair in enumerate(pairs):
        roles = [pair] if isinstance(pair[0], str) else pair
        if roles and all(prop == 'power' for _, prop in roles):
            powers.append(i)
    # Keep the existing physical-base identity, without hashing incidental draws.
    base_hash = hashlib.sha256(json.dumps(base, sort_keys=True,
                                         allow_nan=False).encode()).hexdigest()
    return dict(base, base_hash=base_hash, n_params=int(objective.n_params),
                source_power_indices=powers, source_power_count=len(powers))


def prepare(topology_seed, optimizer_seed, seconds, *, objective_factory=None,
            checkpoint_dir=None):
    """Construct an unscored public 3x3 case; the method owns all search choices."""
    from dfbench import Objective
    from dfbench.problems import UIFOProblem

    topology_seed, optimizer_seed = index(topology_seed), index(optimizer_seed)
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('seconds must be finite and positive')
    factory = Objective if objective_factory is None else objective_factory
    kwargs = dict(max_time=seconds, save_params_history=False,
                  save=['is_feasible', 'batched_loss', 'batched_is_feasible'],
                  verbose=0, display_mode='log')
    if checkpoint_dir is not None:
        kwargs['checkpoint_dir'] = checkpoint_dir
    objective = factory(UIFOProblem(size=3, topology_seed=topology_seed), **kwargs)
    objective.set_seed(optimizer_seed)
    identity = dict(public_context(objective), topology_seed=topology_seed,
                    optimizer_seed=optimizer_seed)
    if objective.eval_count != 0:
        raise ValueError('context preparation performed Objective evaluations')
    return objective, identity


def sample_panel(seed_pairs):
    """Describe explicit (topology, optimizer) seeds without scoring or filtering.

    Order and repeated cases are preserved. Corpus/history overlap and stress
    selection belong in the experiment's evidence description, not eligibility.
    """
    return [prepare(topology, optimizer, 14400)[1]
            for topology, optimizer in seed_pairs]
