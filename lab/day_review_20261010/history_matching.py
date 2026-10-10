"""Match producer batches to successive exact Objective history occurrences."""
import numpy as np


def observed_in_order(observation, histories, index, decode, matched_call):
    params = decode(observation['parameters'])
    losses = decode(observation['losses'])
    feasible = np.asarray(observation['feasible'], bool)
    ids = observation['candidate_ids']
    if not len(params) == len(ids) == len(losses) == len(feasible):
        raise ValueError('observation cardinality mismatch')
    previous = -1
    for offset in range(0, len(ids), 8):
        remaining = {key: [position for position in positions if position > previous]
                     for key, positions in index.items()}
        previous = matched_call(params[offset:offset+8], losses[offset:offset+8],
            feasible[offset:offset+8], histories, remaining,
            end=observation['objective_seconds'])
    return {candidate: params[i] for i, candidate in enumerate(ids)}
