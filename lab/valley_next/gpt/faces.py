"""Can discarded trajectories predict the bounded coordinates of a *different* winning lane?"""
import json

import numpy as np

from lab.valley_next.fable.lanestats import spearman
from lab.valley_next.gpt.passages import OUT, PANELS, panel_paths

# dfbench 0.3.3, uifo_problem.py:377-385 and base_problem.py:261-266. Angular partners remain free in the chart.
BOUNDS = {"reflectivity": (1e-12, 1 - 1e-12), "db": (0., 10.), "mass": (.01, 200.),
          "power": (0., 200.), "length": (.1, 4000.)}


def signature(u):
    """Signed log proximity, positive on the upper side. Clamp only at machine precision."""
    assert np.isfinite(u).all() and u.min() >= -1e-12 and u.max() <= 1 + 1e-12
    z = -np.log(np.maximum(2 * np.minimum(u, 1 - u), np.finfo(float).eps))
    return np.where(u > .5, z, -z)


def fit(x):
    """One uniform pseudo-observation split equally between the two sides."""
    high = x > 0
    p = (high.sum(axis=0) + .5) / (len(x) + 1)
    right = (np.maximum(x, 0).sum(axis=0) + .5) / (high.sum(axis=0) + .5)
    left = (np.maximum(-x, 0).sum(axis=0) + .5) / ((~high).sum(axis=0) + .5)
    return p, left, right


def exponential_score(model, y):
    """Integral squared CDF error on R, split at zero and the target y."""
    p, left, right = model
    a = np.where(y > 0, p, 1 - p)
    scale = np.where(y > 0, right, left)
    crps = (p**2 * right + (1 - p)**2 * left) / 2 + np.abs(y)
    crps -= 2 * a * scale * (-np.expm1(-np.abs(y) / scale))
    return crps, (p - (y > 0))**2


def empirical_score(x, y):
    """E|X-y| - E|X-X'|/2, plus Brier score of the side."""
    n = len(x)
    weights = (2 * np.arange(n) + 1 - n) / n**2
    crps = np.abs(x - y).mean(axis=0) - (weights[:, None] * np.sort(x, axis=0)).sum(axis=0)
    return crps, ((x > 0).mean(axis=0) - (y > 0))**2


def chart_quantiles(prop):
    """Midpoint quadrature over canonical radii and scalar branches in chart_uniform."""
    a = np.sin(np.pi / 2 * (np.arange(16384) + .5) / 16384)
    u = a if prop == "db" else a**2
    if prop in ("mass", "length"):
        lo, hi = BOUNDS[prop]
        u = lo * np.expm1(np.log(hi / lo) * u) / (hi - lo)
    return signature(u[:, None])


def discarded(u):
    cut = [lane["final_bounded"] for lane in u["lanes"] if lane["queries"] == 500]
    assert len(cut) == 96
    assert all(lane["queries"] > 500 for lane in u["lanes"] if lane["best_loss"] == u["best"])
    props = ["length" if key.startswith("[") else key.split("|")[-1].strip("'")
             for key in u["optimization_keys"]]
    assert set(props) == set(BOUNDS) | {"angle", "tuning"}
    return cut, props


def compare(path, donor_path):
    u, d = (json.loads(p.read_bytes()) for p in (path, donor_path))
    assert u["optimization_keys"] == d["optimization_keys"]
    assert u["core"]["dfbench_version"] == "0.3.3"
    cut, props = discarded(u)
    long = [e for e in u["lanes"] if e["queries"] >= 16000 and e["best_loss"] is not None]
    long_targets = np.array([e["best_bounded"] for e in long])
    deltas = []
    rows = {}
    for prop, (lo, hi) in BOUNDS.items():
        cols = np.array(props) == prop
        x = signature((np.array(cut)[:, cols] - lo) / (hi - lo))
        chart = chart_quantiles(prop)
        model = fit(x)
        rows[prop] = {}
        z = signature((long_targets[:, cols] - lo) / (hi - lo))
        deltas.append(exponential_score(model, z)[0] - exponential_score((.5, 1., 1.), z)[0])
        for label, run in (("uniform", u), ("donor", d)):
            y = signature((np.array(run["best_bounded"])[cols] - lo) / (hi - lo))
            scores = dict(box=exponential_score((.5, 1., 1.), y), chart=empirical_score(chart, y),
                          fitted=exponential_score(model, y), shuffled=empirical_score(x, y),
                          pooled=exponential_score(fit(x.reshape(-1, 1)), y))
            rows[prop][label] = {key: np.array(val).tolist() for key, val in scores.items()}
    score_diff = np.hstack(deltas).mean(axis=1)
    rho = spearman(score_diff, np.array([e["best_loss"] for e in long]))
    return dict(path=str(path), donor_path=str(donor_path), scores=rows, long=len(long), rho=rho)


def report(rows, target, prop=None):
    stats = {}
    for row in rows:
        scores = [group[target] for name, group in row["scores"].items() if prop in (name, None)]
        for method in scores[0]:
            stats.setdefault(method, []).append(np.hstack([s[method] for s in scores]).mean(axis=1))
    print(target, prop, {k: np.mean(v, axis=0).round(3).tolist() for k, v in stats.items()})
    if not prop:
        for alt in ["box", "chart", "shuffled", "pooled"]:
            delta = np.subtract(stats["fitted"], stats[alt])
            print(alt, delta[:, 0].round(3), delta.mean(axis=0), delta.std(axis=0, ddof=1)/np.sqrt(len(rows)))


if __name__ == "__main__":
    pairs = [p for panel in PANELS for p in panel_paths(panel)]
    rows = [compare(a, b) for a, b in zip(pairs[::2], pairs[1::2], strict=True)]
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "faces.json").write_text(json.dumps(rows, allow_nan=False) + "\n")
    print("Within-run relative score vs loss", [(r["long"], r["rho"]) for r in rows])
    for label in ("uniform", "donor"):
        for prop in [None, *BOUNDS]:
            report(rows, label, prop)
