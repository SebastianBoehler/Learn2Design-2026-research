"""Paired random and corpus starts using documented, zero-evaluation context."""
import hashlib

import jax
import numpy as np

from lab.active_trajectory.role_prior import bounded_to_unbounded, unbounded_to_bounded
from lab.corpus_selection import select_donors
from lab.corpus_transfer import transfer_donor


def _hash(values):
    return hashlib.sha256(np.ascontiguousarray(values, dtype='<f8').tobytes()).hexdigest()


def paired_proposals(objective, proposal_seed, artifact):
    if objective.eval_count != 0 or not jax.config.jax_enable_x64:
        raise ValueError('proposal preparation requires unevaluated float64 context')
    objective.set_space_mode(True)
    keys = jax.random.split(jax.random.PRNGKey(proposal_seed), 4)
    random = np.asarray([objective.random_params_unbounded(rng_key=key) for key in keys], dtype=np.float64)
    bounds = np.asarray(objective.bounds, dtype=np.float64)
    roles = objective.optimization_pairs
    selected = select_donors(artifact, unbounded_to_bounded(random[0], bounds), bounds, roles)
    lookup = {row['hash']: row for row in artifact['donors']}
    corpus = random.copy()
    records = []
    for index, choice in enumerate(selected):
        donor = lookup[choice['donor_hash']]
        topology = artifact['topologies'][donor['topology_id']]
        bounded, mapping = transfer_donor(donor['bounded_values'], topology['bounds'], topology['roles'],
                                          unbounded_to_bounded(random[index], bounds), bounds, roles)
        matched = [row['target_index'] for row in mapping['matches']]
        # Avoid even round-trip changes to the paired unmatched random coordinates.
        corpus[index, matched] = bounded_to_unbounded(bounded[matched], bounds[:, matched])
        records.append({'donor_hash': donor['hash'], 'root': donor['root'],
                        'mapping': mapping, 'original_donor_correction': donor['correction'],
                        'random_hash': _hash(random[index]), 'corpus_hash': _hash(corpus[index])})
    if objective.eval_count != 0:
        raise ValueError('proposal construction unexpectedly evaluated the objective')
    return random, corpus, {'proposal_seed': proposal_seed, 'objective_evaluations': 0, 'proposals': records}
