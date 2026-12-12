"""Diagnostic of pairwise side coupling on untouched winners, relative to independent marginals."""
import json

import numpy as np

from lab.valley_next.gpt.faces import BOUNDS, discarded
from lab.valley_next.gpt.passages import OUT, PANELS, panel_paths


def log_ratio(x, y):
    """Log likelihood ratio of a Chow–Liu tree to its product marginals, in nats per target."""
    n, m = x.shape
    # A single uniform pseudo-observation split over all four outcomes keeps marginals consistent.
    indicators = np.stack((1. - x, x.astype(float)))
    pair = (np.einsum("ani,bnj->abij", indicators, indicators) + .25) / (n + 1)
    prob = (indicators.sum(axis=1) + .5) / (n + 1)
    log_lift = np.log(pair / (prob[:, None, :, None] * prob[None, :, None, :]))
    mutual = (pair * log_lift).sum(axis=(0, 1))
    # Prim's maximum spanning tree. Row-major indices break ties.
    seen = np.zeros(m, bool)
    seen[0] = True
    result = np.zeros(len(y))
    for _ in range(m - 1):
        choices = np.where(seen[:, None] & ~seen[None, :], mutual, -np.inf)
        i, j = np.unravel_index(choices.argmax(), choices.shape)
        seen[j] = True
        result += log_lift[y[:, i], y[:, j], i, j]
    return result


def compare(path, donor_path):
    u, d = (json.loads(p.read_bytes()) for p in (path, donor_path))
    assert u["optimization_keys"] == d["optimization_keys"]
    cut, props = discarded(u)
    result = {"path": str(path), "donor": str(donor_path)}
    for group in ("all", "reflectivity"):
        cols = [i for i, prop in enumerate(props) if prop in BOUNDS and group in ("all", prop)]
        mids = np.mean([BOUNDS[props[i]] for i in cols], axis=1)
        x = np.array(cut)[:, cols] > mids
        y = (np.array([u["best_bounded"], d["best_bounded"]])[:, cols] > mids).astype(int)
        result[group] = log_ratio(x, y).tolist()
    return result


if __name__ == "__main__":
    pairs = [p for panel in PANELS for p in panel_paths(panel)]
    rows = [compare(a, b) for a, b in zip(pairs[::2], pairs[1::2], strict=True)]
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "dependence.json").write_text(json.dumps(rows, allow_nan=False, indent=2) + "\n")
    for group in ("all", "reflectivity"):
        gains = np.array([r[group] for r in rows])
        print(group, gains, gains.mean(axis=0), gains.std(axis=0, ddof=1)/np.sqrt(len(rows)))
