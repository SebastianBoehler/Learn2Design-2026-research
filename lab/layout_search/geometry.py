"""Public-metadata initialization and component-wise layout interventions."""
import numpy as np


def properties(pairs):
    return [p[1] if isinstance(p[0], str) else p[0][1] for p in pairs]


def step_sizes(names, widths):
    # Physical increments, including 0.02 degrees for resonant phase coordinates.
    physical = {'tuning': 0.02, 'angle': 0.1, 'reflectivity': 0.01,
                'power': 0.5, 'db': 0.1, 'mass': 0.5, 'length': 1.0}
    return np.asarray([physical[n] for n in names]) / widths


def initialize(rng, names, lb, ub, count=8):
    u = rng.uniform(0.02, 0.98, (count, len(names)))
    for j, name in enumerate(names):
        if name == 'tuning':
            # Half resonant, half unrestricted. No foreign design is transplanted.
            u[:count // 2, j] = np.clip((0.0 - lb[j]) / (ub[j] - lb[j]), 0, 1)
        elif name == 'power':
            u[:, j] = rng.uniform(0.001, 0.05, count)
        elif name == 'length':
            u[:, j] = rng.choice([0.01, 0.1, 0.5, 0.99], count)
        elif name == 'db':
            u[:, j] = np.tile([0.0, 1.0], (count + 1) // 2)[:count]
    return u


def mutate_layout(rng, parents, pairs, lb, ub):
    """Change one optical component per child; retains all unselected values."""
    names = properties(pairs)
    components = [p[0] if isinstance(p[0], str) else p[0][0] for p in pairs]
    eligible = sorted({components[j] for j, n in enumerate(names)
                       if n in ('reflectivity', 'db')})
    if not eligible:
        raise ValueError('layout search requires mirror or squeezer metadata')
    children = parents.copy()
    for row in children:
        component = rng.choice(eligible)
        for j, (c, name) in enumerate(zip(components, names)):
            if c != component:
                continue
            if name == 'reflectivity':
                row[j] = rng.choice([0.0, 0.02, 0.5, 0.98, 1.0])
            elif name == 'db':
                row[j] = rng.choice([0.0, 0.5, 1.0])
            elif name == 'angle':
                row[j] = rng.uniform(0.0, 1.0)
            elif name == 'tuning':
                row[j] = np.clip((rng.choice([0.0, 90.0, -90.0]) - lb[j]) /
                                 (ub[j] - lb[j]), 0.0, 1.0)
    return children
