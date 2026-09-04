"""Exact public-role donor transfer for the prospective basin screen."""
from __future__ import annotations

import numpy as np

from lab.corpus_bounds import prepare_bounded_donor


def role_key(role):
    if isinstance(role, (list, tuple)) and len(role) == 2 and all(isinstance(x, str) for x in role):
        return ((role[0], role[1]),)
    if not isinstance(role, (list, tuple)) or not role:
        raise ValueError('role must contain component/property pairs')
    if any(not isinstance(p, (list, tuple)) or len(p) != 2
           or not all(isinstance(x, str) for x in p) for p in role):
        raise ValueError('role must contain component/property pairs')
    key = tuple(sorted(tuple(p) for p in role))
    if len(set(key)) != len(key):
        raise ValueError('duplicate pair inside role')
    return key


def _roles(roles, count):
    if len(roles) != count:
        raise ValueError('role count differs from parameter count')
    keys = [role_key(role) for role in roles]
    if len(set(keys)) != len(keys):
        raise ValueError('ambiguous duplicate parameter roles')
    return keys


def transfer_donor(donor_values, donor_bounds, donor_roles,
                   target_random_values, target_bounds, target_roles):
    donor, correction = prepare_bounded_donor(donor_values, donor_bounds)
    target, target_correction = prepare_bounded_donor(target_random_values, target_bounds)
    if target_correction['corrections']:
        raise ValueError('target random start must already lie within bounds')
    donor_bounds = np.asarray(donor_bounds, dtype=np.float64)
    target_bounds = np.asarray(target_bounds, dtype=np.float64)
    donor_keys = _roles(donor_roles, len(donor))
    target_keys = _roles(target_roles, len(target))
    indices = {key: i for i, key in enumerate(donor_keys)}
    unit = (donor - donor_bounds[0]) / (donor_bounds[1] - donor_bounds[0])
    matches = []
    for target_index, key in enumerate(target_keys):
        if key not in indices:
            continue
        donor_index = indices[key]
        # Equal bounds preserve exact bytes; changing units uses normalized position.
        if np.array_equal(donor_bounds[:, donor_index], target_bounds[:, target_index]):
            target[target_index] = donor[donor_index]
        else:
            target[target_index] = (target_bounds[0, target_index] + unit[donor_index]
                * (target_bounds[1, target_index] - target_bounds[0, target_index]))
        matches.append({'target_index': target_index, 'donor_index': donor_index})
    return target, {'matches': matches, 'matched_fraction': len(matches) / len(target),
                    'donor_boundary_correction': correction, 'feasibility_revalidated': False}
