"""HX4 paired score: candidate minus rep2-long(lib-v5) on the same topologies and optimizer seeds.

Runs are keyed "<case>-s<opt seed>". Per topology the seeds' differences are averaged; the score is the mean over
topologies, with a percentile bootstrap over topologies (4,000 resamples, seed 20261128). Negative = candidate deeper.
A candidate value missing on a pair whose reference exists makes the score None (not eligible); a missing reference
drops that pair (n is reported).
"""
import numpy as np

BOOT_N, BOOT_SEED = 4000, 20261128


def boot_ci(x, n=BOOT_N, seed=BOOT_SEED):
    x = np.asarray(x, float)
    if len(x) < 2:
        return None, None
    rng = np.random.default_rng(seed)
    means = x[rng.integers(0, len(x), (n, len(x)))].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def split(key):
    case, s = key.rsplit("-s", 1)
    return case, int(s)


def paired(cand, ref, mark="600"):
    """cand/ref: {"<case>-s<seed>": best_at dict or None}. Returns a dict with score, CI, per-topology diffs."""
    per, missing, dropped = {}, [], []
    for key, rb in ref.items():
        r = (rb or {}).get(mark)
        if r is None:
            dropped.append(key)
            continue
        c = ((cand.get(key) or {}) or {}).get(mark)
        if c is None:
            missing.append(key)
            continue
        per.setdefault(split(key)[0], []).append(c - r)
    topo = {k: float(np.mean(v)) for k, v in sorted(per.items())}
    vals = list(topo.values())
    ok = not missing and len(vals) > 0
    lo, hi = boot_ci(vals) if ok else (None, None)
    return dict(score=float(np.mean(vals)) if ok else None, ci=[lo, hi], n_topologies=len(vals),
                n_pairs=sum(len(v) for v in per.values()), deeper=sum(1 for x in vals if x < 0),
                per_topology=topo, missing=missing, dropped_ref=dropped, mark=mark)


def fmt(p):
    if p["score"] is None:
        return f"none (no value on {len(p['missing'])} pair(s): {', '.join(p['missing'][:4])})"
    lo, hi = p["ci"]
    ci = f"CI {lo:+.3f} to {hi:+.3f}" if lo is not None else "no CI"
    return f"{p['score']:+.4f} ({ci}; deeper on {p['deeper']}/{p['n_topologies']} topologies)"


def fails_holdout(p):
    """Pre-registered stop-rule test: the candidate fails to beat the reference when the CI's upper end is >= 0
    (or there is no score)."""
    return p["score"] is None or p["ci"][1] is None or p["ci"][1] >= 0
