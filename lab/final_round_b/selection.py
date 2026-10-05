"""Generalize the native initial merit/diversity selection to32 retained starts."""
import numpy as np


def select_starts(candidates, merits, fingerprints, bounds, shortlist, metric):
    candidates, merits = np.asarray(candidates), np.asarray(merits)
    if len(candidates) != 1024 or merits.shape != (1024,) or shortlist < 32:
        raise ValueError('B requires the declared1024-screen and32-start shortlist')
    ranked = np.argsort(merits, kind='stable')[:shortlist]
    lower, upper = np.asarray(bounds[0]), np.asarray(bounds[1])
    values = (candidates[ranked] - lower[None, :]) / (upper - lower)[None, :]
    if fingerprints is not None:
        fp = np.asarray(fingerprints)[ranked]
        deviation = fp.std(axis=0)
        deviation[deviation < 1e-12] = 1.
        fp = (fp - fp.mean(axis=0)) / deviation
        if metric == 'pure':
            values = fp
        elif metric == 'hybrid':
            deviation = values.std(axis=0)
            deviation[deviation < 1e-12] = 1.
            values = np.concatenate(((values-values.mean(axis=0))/deviation, fp), axis=1)
    if not np.isfinite(values).all():
        raise ValueError('B screening metric contains nonfinite values')
    chosen = [0]
    distance = np.linalg.norm(values - values[0], axis=1)
    distance[0] = -np.inf
    while len(chosen) < 32:
        index = int(np.argmax(distance))
        chosen.append(index)
        distance = np.minimum(distance, np.linalg.norm(values - values[index], axis=1))
        distance[chosen] = -np.inf
    return ranked[np.asarray(chosen)]
