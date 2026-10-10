"""Public tuning mask and truthful JSON-safe audition receipts; no evaluations."""
from __future__ import annotations

import hashlib

import numpy as np

from .blocks import entry_id


def phase_mask(pairs):
    """Mask public scalar tuning pairs only; no periodic alias is assumed."""
    return np.asarray([isinstance(pair[0], str) and pair[1] == 'tuning' for pair in pairs], bool)


def restrict_gradient(gradient, mask, completed_updates):
    gradient = np.asarray(gradient, dtype=np.float64)
    if mask.shape != (gradient.shape[-1],):
        raise ValueError('tuning mask dimension differs from gradient')
    return np.where(mask, gradient, 0.0) if completed_updates < 20 else gradient


def numeric(values):
    values = np.asarray(values)
    status = np.where(np.isnan(values), 'nan', np.where(np.isposinf(values), 'positive-infinity',
                      np.where(np.isneginf(values), 'negative-infinity', 'finite')))
    return dict(values=np.where(np.isfinite(values), values, None).tolist(), status=status.tolist())


def pool_trace(variant, Z, B, n_near, corpus_origins, library_entries, child_origins, clock):
    origins = [dict(role='native', native_slot=i) for i in range(B)]
    origins += [dict(role='near', near_slot=i) for i in range(n_near)]
    origins += corpus_origins
    origins += [dict(role='endpoint-library', entry_sha256=entry_id(entry), source=entry['source'],
                     donor_topology=entry['topology'], rotation=entry.get('rotation', 0))
                for entry in library_entries]
    origins += child_origins
    if len(origins) != len(Z):
        raise ValueError('candidate origins and audition pool lengths differ')
    return dict(schema='learn2design.structural-audition.v1', variant=variant,
                pool_clock_seconds=clock, coordinate_space='unbounded',
                pool=[dict(candidate_id=i, origin=origin, parameters=numeric(Z[i]))
                      for i, origin in enumerate(origins)], rungs=[], admitted=None,
                endpoint_parentage='not inferred after main-loop selection or kicks')


def observation(indices, parameters, losses, feasible, penalty, merit, clock):
    return dict(candidate_ids=np.asarray(indices, int).tolist(), parameters=numeric(parameters),
                losses=numeric(losses), feasible=np.asarray(feasible, bool).tolist(),
                penalty=numeric(penalty), merit=numeric(merit), objective_seconds=float(clock))


def admitted(indices, parameters, merit, clock):
    return dict(candidate_ids=np.asarray(indices, int).tolist(), parameters=numeric(parameters),
                merit=numeric(merit), objective_seconds=float(clock),
                parameters_sha256=hashlib.sha256(np.ascontiguousarray(parameters).tobytes()).hexdigest())
