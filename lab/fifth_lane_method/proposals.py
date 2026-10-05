"""Public-property-balanced physical proposals; no derivative prediction."""
import numpy as np

from lab.final_round_sg.geometry import chart, names


def coordinates(properties, event, limit=12):
    groups = {}
    for index, prop in enumerate(properties):
        groups.setdefault(prop, []).append(index)
    chosen = []
    for round_number in range(limit):
        for prop in sorted(groups):
            indices = groups[prop]
            offset = event * 3 + round_number
            index = indices[offset % len(indices)]
            if index not in chosen:
                chosen.append(index)
            if len(chosen) == min(limit, len(properties)):
                return np.asarray(chosen, dtype=np.int32)
    return np.asarray(chosen, dtype=np.int32)


def propose(center, pairs, event):
    """Include the actual archive parent, then symmetric single-coordinate moves."""
    center = np.asarray(center, dtype=float)
    u, _ = chart(center)
    indices = coordinates(names(pairs), event)
    points, descriptors = [center.copy()], [dict(kind='archive_rescue', coordinate=None)]
    for index in indices:
        # Use the actual sigmoid sensitivity without SG's .001 chart floor.
        # Stay strictly inside the representable physical box at either edge.
        scale = max(float(u[index] * (1-u[index])), 1e-12)
        for direction in (-1, 1):
            moved = float(np.clip(u[index] + direction * .02 * scale, 1e-12, 1-1e-12))
            point = center.copy()
            point[index] = np.log(moved) - np.log1p(-moved)
            if np.array_equal(point, center) or any(np.array_equal(point, p) for p in points):
                continue
            points.append(point)
            descriptors.append(dict(kind='physical_coordinate', coordinate=int(index),
                                    direction=direction, normalized_before=float(u[index]),
                                    normalized_after=moved))
    return np.asarray(points), descriptors


def insertions(samples, best_merit, incumbent, parent, maximum=2):
    """Replace weak slots only with an actually evaluated feasible improvement."""
    targets = [int(i) for i in np.argsort(-np.asarray(best_merit), kind='stable')
               if i not in (incumbent, parent)]
    candidates = sorted((s for s in samples if s['admitted'] and s['feasible']
                         and np.all(s['utilization'] <= 1)), key=lambda s:(s['loss'], s['call']))
    chosen, used = [], []
    for target in targets:
        for sample in candidates:
            if any(np.array_equal(sample['x'], p) for p in used):
                continue
            if sample['loss'] < best_merit[target] - 1e-10:
                chosen.append((target, sample))
                used.append(sample['x'])
                break
        if len(chosen) == maximum:
            break
    return chosen
