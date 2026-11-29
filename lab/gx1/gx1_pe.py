"""GX1 pure helpers (numpy only): replicate-draw seeds, the power-efficiency (PE) term and PE-ordered picks.

PE term of a design = number of hard-side components whose carrier power is at or near the hard limit
(>= NEAR_FRAC x threshold, 3.5 MW officially), read from the Objective's own aux['power_values']['hard'] of a
full-fidelity call inside the budget. PE score = merit + lam * term; rows with merit >= 0 (unlocked) or non-finite
merit never gain from the term. Final selection is untouched: the run's best design is still its lowest loss.
"""
import numpy as np

NEAR_FRAC = 0.9
HARD_DEFAULT = 3.5e6
LINEAGE_MIN_U = 0.05  # s2ft_base.LINEAGE_MIN_U


def draw_seed(base, draw, half=0):
    """Seed for replicate `draw` (1, 2, ...) and SPLIT half (0 = A, 1 = B). Draw 1 half A returns `base` unchanged,
    so that draw is the official seeding (identical to GS1's global40)."""
    base, draw, half = int(base), int(draw), int(half)
    if draw < 1 or half not in (0, 1):
        raise ValueError("draw >= 1 and half in (0, 1)")
    if draw == 1 and half == 0:
        return base
    return int(np.random.SeedSequence([base, draw, half, 20261129]).generate_state(1, dtype=np.uint32)[0])


def near_limit_counts(power_hard, n_rows, threshold=HARD_DEFAULT, frac=NEAR_FRAC):
    """Per-row count of hard-side components with power >= frac * threshold. power_hard: any array whose first
    axis is the batch (n_rows, ...)."""
    P = np.asarray(power_hard, dtype=np.float64)
    if P.shape[0] != n_rows:
        raise ValueError(f"power batch {P.shape[0]} != {n_rows} rows")
    P = np.where(np.isfinite(P), P, 0.0).reshape(n_rows, -1)
    return np.sum(P >= frac * float(threshold), axis=1).astype(int)


def pe_score(merits, term, lam):
    m = np.asarray(merits, dtype=np.float64)
    t = np.asarray(term, dtype=np.float64)
    if m.shape != t.shape:
        raise ValueError("merits and term differ in shape")
    return np.where(np.isfinite(m) & (m < 0.0), m + float(lam) * t, m)


def sigmoid(z):
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(-np.abs(z))
    return np.where(z >= 0, 1.0 / (1.0 + e), e / (1.0 + e))


def distinct_by(order, z, k, min_u=LINEAGE_MIN_U, eligible=None):
    """Greedy: walk `order`, keep a row if it is eligible and at RMS u-distance >= min_u from every kept row."""
    u = sigmoid(z)
    keep = []
    for i in order:
        if len(keep) == k:
            break
        if eligible is not None and not eligible[i]:
            continue
        if all(np.sqrt(np.mean((u[i] - u[j]) ** 2)) >= min_u for j in keep):
            keep.append(int(i))
    return keep


def pe_pick(merits, term, z, lam, k, min_u=LINEAGE_MIN_U):
    """CT1 Tracker.pick with the PE score as the order: k distinct rows by score, then the next best (by score) to
    fill. lam = 0 gives exactly Tracker.pick's merit order (stable sort)."""
    score = pe_score(merits, term, lam)
    order = np.argsort(score, kind="stable")
    keep = distinct_by(order, z, k, min_u)
    n_distinct = len(keep)
    keep += [int(i) for i in order if int(i) not in keep][:k - len(keep)]
    return keep, n_distinct


def pe_rows(best, term, z, lam, k, min_u=LINEAGE_MIN_U):
    """s2ft_base.commit_rows with the PE score as the order: up to k locked rows (merit < 0), distinct by min_u.
    lam = 0 gives exactly commit_rows."""
    best = np.asarray(best, dtype=np.float64)
    order = np.argsort(pe_score(best, term, lam), kind="stable")
    return distinct_by(order, z, k, min_u, eligible=np.isfinite(best) & (best < 0.0))


def overlap(a, b):
    return len(set(map(int, a)) & set(map(int, b)))
