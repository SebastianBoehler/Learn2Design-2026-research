"""One extrapolation in signed log-slack quantiles, plus a matched set of controls."""
import json

import numpy as np

from lab.valley_next.gpt.faces import BOUNDS, discarded, empirical_score, signature
from lab.valley_next.gpt.passages import OUT, PANELS, panel_paths


def quantiles(n):
    # Physical uniform_starts uses a 0.1% margin on both sides.
    return signature(.001 + .998 * (np.arange(n)[:, None] + .5) / n)


def bounded(z):
    slack = .5 * np.exp(-np.abs(z))
    return np.where(z > 0, 1 - slack, slack)


def extrapolate(cut):
    """cut has one row per paused lane, normalized to the unit box. O(d n log n)."""
    z = np.sort(signature(cut), axis=0)
    return bounded(2 * z - quantiles(len(cut)))


def cool(cut):
    """Double the distance in signed log-slack space and keep results inside the box."""
    if not np.isfinite(cut).all() or np.any((cut < 0) | (cut > 1)):
        raise ValueError("Expected finite normalized coordinates in [0, 1]")
    eps = np.finfo(float).eps
    slack = 2 * np.minimum(cut, 1 - cut)**2
    return np.clip(np.where(cut > .5, 1 - slack, slack), eps, 1 - eps)


def recombine(cut, rng):
    """One randomly permuted block of launches, excluding periodic angles."""
    return rng.permuted(cool(cut), axis=0)


def compare(path, donor_path):
    u, d = (json.loads(p.read_bytes()) for p in (path, donor_path))
    assert u["optimization_keys"] == d["optimization_keys"]
    cut, props = discarded(u)
    initial = quantiles(len(cut))
    rows = {}
    for prop, (lo, hi) in BOUNDS.items():
        cols = np.array(props) == prop
        a = (np.array(cut)[:, cols] - lo) / (hi - lo)
        x = signature(a)
        cooled = signature(cool(a))
        samples = dict(extrapolated=signature(extrapolate(a)), shuffled=x, sharp_box=2 * initial,
                       sharp_cut=cooled, pooled=cooled.reshape(-1, 1), box=initial,
                       coin=np.vstack((cooled, -cooled)))
        rows[prop] = {}
        for label, run in (("uniform", u), ("donor", d)):
            y = signature((np.array(run["best_bounded"])[cols] - lo) / (hi - lo))
            rows[prop][label] = {k: empirical_score(v, y)[0].tolist() for k, v in samples.items()}
    return dict(path=str(path), donor_path=str(donor_path), scores=rows)


def report(rows, target):
    for prop in [None, *BOUNDS]:
        scores = []
        for row in rows:
            groups = [v[target] for k, v in row["scores"].items() if prop in (None, k)]
            scores.append({key: np.mean(np.concatenate([g[key] for g in groups])) for key in groups[0]})
        print(target, prop, {k: round(float(np.mean([s[k] for s in scores])), 4) for k in scores[0]})
        if prop is None:
            for k in scores[0]:
                v = np.array([s["sharp_cut"] - s[k] for s in scores])
                print(k, v.round(3), v.mean(), v.std(ddof=1)/np.sqrt(len(v)))


if __name__ == "__main__":
    pairs = [p for panel in PANELS for p in panel_paths(panel)]
    rows = [compare(a, b) for a, b in zip(pairs[::2], pairs[1::2], strict=True)]
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "transport.json").write_text(json.dumps(rows, allow_nan=False) + "\n")
    for label in ("uniform", "donor"):
        report(rows, label)
