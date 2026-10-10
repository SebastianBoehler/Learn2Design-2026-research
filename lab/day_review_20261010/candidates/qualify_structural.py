"""Validate actual emitted structural traces; package/runtime binding is external."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path

import numpy as np

from .blocks import block_indices


def require(condition, message):
    if not condition:
        raise ValueError(message)


def numbers(record):
    """Decode truthful finite/nonfinite JSON records without inventing scores."""
    values = np.asarray(record['values'], dtype=object)
    status = np.asarray(record['status'])
    require(values.shape == status.shape, 'numeric status dimensions differ')
    result = np.empty(values.shape, dtype=np.float64)
    for position in np.ndindex(values.shape):
        value, state = values[position], status[position]
        if state == 'finite':
            require(isinstance(value, (int, float)) and not isinstance(value, bool)
                    and np.isfinite(value), 'finite status lacks a finite numeric value')
            result[position] = value
        else:
            require(value is None and state in ('nan', 'positive-infinity', 'negative-infinity'),
                    'nonfinite status lacks explicit null/type')
            result[position] = {'nan': np.nan, 'positive-infinity': np.inf,
                                'negative-infinity': -np.inf}[state]
    return result


def same_bits(left, right):
    return left.shape == right.shape and left.tobytes() == right.tobytes()


def validate_structural_trace(trace, variant):
    """Fail closed on unexercised mechanisms or corrupted producer receipts.

    This does not authenticate a trace or prove the final winning ancestry. The
    caller must bind its hash to the exact successful worker/package/runtime.
    """
    require(variant in ('C', 'R', 'CR'), 'unregistered structural variant')
    require(trace['schema'] == 'learn2design.structural-audition.v1'
            and trace['variant'] == variant, 'trace schema/variant differs')
    pool = trace['pool']
    require([item['candidate_id'] for item in pool] == list(range(len(pool))),
            'initial pool candidate IDs differ')
    Z = np.stack([numbers(item['parameters']) for item in pool])
    require(Z.ndim == 2 and np.isfinite(Z).all(), 'initial pool coordinates invalid')
    roles = [item['origin']['role'] for item in pool]
    tiers = {'native': 0, 'near': 1, 'public-corpus': 2, 'endpoint-library': 3, 'block-child': 4}
    require(all(role in tiers for role in roles), 'unknown candidate role')
    require([tiers[role] for role in roles] == sorted(tiers[role] for role in roles),
            'original pool segments are not retained in order')
    native = [i for i, role in enumerate(roles) if role == 'native']
    libraries = [i for i, role in enumerate(roles) if role == 'endpoint-library']
    children = [i for i, role in enumerate(roles) if role == 'block-child']
    require(len(native) == 16 and roles.count('near') == 32
            and 0 < roles.count('public-corpus') <= 64 and 0 < len(libraries) <= 145,
            'fixed original pool role counts differ')
    require((0 < len(children) <= 12) if variant != 'R' else not children,
            'required child branch absent or wrong count')
    for index in children:
        origin = pool[index]['origin']
        parent_indices = [origin['recipient_parent_index'], origin['donor_parent_index']]
        require(all(type(i) is int and 0 <= i < len(libraries) for i in parent_indices),
                'child library-parent indices differ')
        recipient, donor = [libraries[i] for i in parent_indices]
        for label, parent in (('recipient', recipient), ('donor', donor)):
            known = pool[parent]['origin']
            require(origin[f'{label}_entry'] == known['entry_sha256']
                    and origin[f'{label}_source'] == known['source'], 'child source/entry identity differs')
        require(origin['recipient_source'] != origin['donor_source'], 'child donor source equals recipient')
        mask = origin['copied_indices']
        require(mask and mask == sorted(set(mask)) and all(type(i) is int and 0 <= i < Z.shape[1] for i in mask),
                'child copy indices invalid')
        keys = origin['copied_pair_keys']
        require(len(keys) == len(mask), 'child copy key dimensions differ')
        pairs = [(ast.literal_eval(a), ast.literal_eval(b)) for a, b in (key.split('|', 1) for key in keys)]
        require(len(block_indices(pairs, frozenset(map(tuple, origin['block'])))) == len(mask),
                'child copied key lies outside complete interior block membership')
        remaining = np.setdiff1d(np.arange(Z.shape[1]), mask)
        require(same_bits(Z[index, remaining], Z[recipient, remaining]), 'child changed uncopied parent coordinates')
        require(same_bits(Z[index, mask], Z[donor, mask]), 'child copied coordinates differ from exact donor')
        require(not any(same_bits(Z[index], row) for row in Z[:index]), 'child duplicates an earlier unbounded parent')

    observations = []
    for rung_index, rung in enumerate(trace['rungs']):
        require(rung['index'] == rung_index, 'rung ordering differs')
        for name in ('pre', 'post'):
            item = rung[name]
            if item is None:
                continue
            ids = item['candidate_ids']
            require(len(ids) == len(set(ids)) and all(type(i) is int and 0 <= i < len(pool) for i in ids),
                    'rung candidate IDs invalid')
            parameters = numbers(item['parameters'])
            require(parameters.shape == (len(ids), Z.shape[1]) and np.isfinite(parameters).all(),
                    'evaluated rung coordinate dimensions/values invalid')
            loss, penalty, merit = [numbers(item[key]) for key in ('losses', 'penalty', 'merit')]
            feasible = item['feasible']
            require(all(type(value) is bool for value in feasible), 'feasibility is not boolean')
            require(all(value.shape == (len(ids),) for value in (loss, penalty, merit))
                    and len(feasible) == len(ids), 'rung score dimensions differ')
            expected = np.where(feasible, loss, 1000.0 + penalty)
            require(np.array_equal(expected, merit, equal_nan=True), 'raw merit does not match feasibility/loss/penalty')
            require(type(item['completed_updates']) is int and item['completed_updates'] >= 0,
                    'evaluated update count invalid')
            observations.append((item, parameters))

    first = trace['rungs'][0]
    require(first['completed'] is True and first['updates_completed'] == 20
            and first['pre']['completed_updates'] == 0 and first['post']['completed_updates'] == 19,
            'first twenty-update rung did not complete')
    require(first['pre']['candidate_ids'] == list(range(len(pool)))
            and same_bits(numbers(first['pre']['parameters']), Z), 'first evaluation differs from retained initial pool')
    step20 = [(item, parameters) for item, parameters in observations if item['completed_updates'] == 20]
    later = [(item, parameters) for item, parameters in observations if item['completed_updates'] >= 21]
    require(step20 and later, 'release boundary and subsequent update were not both evaluated')
    require(trace['updates_completed'] == max(item['completed_updates'] for item, _ in observations) + 1,
            'terminal completed update count differs')
    if variant in ('R', 'CR'):
        indices = trace['phase_mask_indices']
        require(indices == sorted(set(indices)) and indices
                and all(type(i) is int and 0 <= i < Z.shape[1] for i in indices), 'phase mask invalid')
        outside = np.setdiff1d(np.arange(Z.shape[1]), indices)
        require(len(outside), 'phase mask contains every coordinate')
        for item, parameters in [(first['post'], numbers(first['post']['parameters']))] + step20:
            require(same_bits(parameters[:, outside], Z[item['candidate_ids']][:, outside]),
                    'non-tuning coordinates changed during first twenty updates')
        boundary, parameters20 = step20[0]
        require(not same_bits(parameters20[:, indices], Z[boundary['candidate_ids']][:, indices]),
                'no tuning update was demonstrated')
        lookup = dict(zip(boundary['candidate_ids'], parameters20))
        released = any(candidate in lookup and not same_bits(row[outside], lookup[candidate][outside])
                       for item, parameters in later for candidate, row in zip(item['candidate_ids'], parameters))
        require(released, 'no released non-tuning update was demonstrated')
    admitted = trace['admitted']
    require(isinstance(admitted, dict), 'admitted starts were not emitted')
    ids = admitted['candidate_ids']
    require(len(ids) == len(set(ids)) == 16 and all(type(i) is int and 0 <= i < len(pool) for i in ids)
            and len(set(ids) & set(native)) >= 4, 'admitted candidate/native counts differ')
    admitted_parameters = numbers(admitted['parameters'])
    require(admitted_parameters.shape == (16, Z.shape[1]) and np.isfinite(admitted_parameters).all()
            and numbers(admitted['merit']).shape == (16,), 'admitted coordinate/merit dimensions differ')
    require(hashlib.sha256(admitted_parameters.tobytes()).hexdigest() == admitted['parameters_sha256'],
            'admitted parameter hash differs')
    return dict(status='qualified', scope='structural emitted mechanics; external identities still required',
                variant=variant, initial_pool=len(pool), children=len(children),
                admitted_children=sorted(set(ids) & set(children)), updates_completed=trace['updates_completed'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('trace', type=Path)
    parser.add_argument('--variant', choices=('C', 'R', 'CR'), required=True)
    args = parser.parse_args()
    print(json.dumps(validate_structural_trace(json.loads(args.trace.read_text()), args.variant), indent=2))


if __name__ == '__main__':
    main()
