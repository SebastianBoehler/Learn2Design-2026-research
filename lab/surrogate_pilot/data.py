"""Stored physical labels, explicit role alignment and provenance-group splits."""
import numpy as np


def power_ratios(values, metadata, thresholds):
    detector, mirror, splitter, isolator = [np.asarray(x, dtype=int) for x in metadata[:4]]
    values = np.asarray(values)
    hard, soft = [], []
    for indices, width in [(splitter, 8), (mirror, 4)]:
        ports = values[indices].reshape(-1, width)
        sides = np.stack([ports[:, :width // 2].max(1), ports[:, width // 2:].max(1)])
        hard.extend(sides.max(0)); soft.extend(sides.min(0))
    soft.extend(values[isolator].ravel())
    return np.array([max(hard) / thresholds['hard'], max(soft) / thresholds['soft'],
                     values[detector].max() / thresholds['detector']])
