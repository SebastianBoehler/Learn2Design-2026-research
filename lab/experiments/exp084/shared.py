"""Documented zero-evaluation setup and scalar trace for EXP-084."""
import hashlib
import json
import math
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem
from lab.basin_proposals import paired_proposals
from lab.campaigns.runtime_provenance import collect_runtime_provenance, validate_runtime_provenance
from . import protocol


def prepare(topology, optimizer, proposal, donors):
    objective = Objective(UIFOProblem(topology_seed=topology), max_time=3600,
                          save=['batched_loss', 'batched_is_feasible'], verbose=0, display_mode='log')
    objective.set_seed(optimizer)
    random, corpus, proposals = paired_proposals(objective, proposal, donors)
    base = hashlib.sha256(json.dumps({'problem_spec': objective.problem_spec,
        'bounds': np.asarray(objective.bounds, dtype=np.float64).tolist(),
        'optimization_pairs': [list(p) for p in objective.optimization_pairs]},
        sort_keys=True, default=str).encode()).hexdigest()
    identity = {'base_hash': base, 'fork_state_fingerprint': proposals['proposals'][0]['random_hash'],
                'proposal_metadata': proposals}
    if objective.eval_count != 0:
        raise ValueError('preparation performed scored evaluations')
    return objective, random, corpus, identity


def runtime():
    row = collect_runtime_provenance()
    validate_runtime_provenance(row, expected_evaluator=protocol.EXPECTED_EVALUATOR)
    devices = row['jax']['devices']
    if row['jax']['default_backend'] != 'gpu' or len(devices) != 1 or devices[0]['device_kind'] != protocol.GPU_KIND:
        raise ValueError('EXP-084 requires one Galvani A100-PCIE-40GB')
    if row['jax']['enable_x64'] is not True:
        raise ValueError('EXP-084 requires float64')
    return row


def trace(objective):
    result, best = [], math.inf
    for index, (loss, feasible, elapsed) in enumerate(zip(objective.loss_history,
            objective.is_feasible_history, objective.time_steps, strict=True), 1):
        loss = float(np.asarray(loss).reshape(-1)[0])
        feasible = bool(np.asarray(feasible).reshape(-1)[0]) and math.isfinite(loss)
        if feasible:
            best = min(best, loss)
        result.append({'eval_count': index, 'loss': loss if math.isfinite(loss) else None,
            'feasible': feasible, 'elapsed_seconds': float(np.asarray(elapsed).reshape(-1)[-1]),
            'best_feasible_loss': best if math.isfinite(best) else None})
    if len(result) != objective.eval_count:
        raise ValueError('evaluation trace count mismatch')
    return result


def observe_warmup(objective, persist):
    """Persist the public warmup boundary before the scored clock starts."""
    from time import perf_counter
    original = objective.warmup_value_and_grad_aux

    def observed(*args, **kwargs):
        if objective.eval_count != 0:
            raise ValueError('warmup started after evaluation')
        started = perf_counter()
        result = original(*args, **kwargs)
        if objective.eval_count != 0:
            raise ValueError('warmup produced evaluations')
        persist({'method': 'warmup_value_and_grad_aux',
                 'wall_seconds': perf_counter() - started, 'objective_evaluations': 0})
        return result

    objective.warmup_value_and_grad_aux = observed
