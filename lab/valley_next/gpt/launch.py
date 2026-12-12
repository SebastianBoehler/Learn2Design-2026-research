"""Generate the matched concentration × orientation experiment. No evaluator or donor inputs."""
import json

import numpy as np

from lab.valley_next.gpt.faces import BOUNDS, discarded
from lab.valley_next.gpt.passages import OUT, PANELS, panel_paths
from lab.valley_next.gpt.transport import recombine

EDGE = .01
INSET = .001


def matched(cut, lo, hi, logs, rng):
    """Return bounded physical nonperiodic columns. The runner must share angles across all cells."""
    if cut.ndim != 2 or not (np.all(lo < hi) and np.all(lo[logs] > 0)):
        raise ValueError("Invalid bounds for nonperiodic launch coordinates")
    cooled = lo + recombine((cut - lo) / (hi - lo), rng) * (hi - lo)
    u = (cooled - lo) / (hi - lo)
    u[:, logs] = np.log(cooled[:, logs] / lo[logs]) / np.log(hi[logs] / lo[logs])
    rate = (np.minimum(u, 1 - u) < EDGE).mean(axis=0)
    # Share every draw except for the factor being varied. Interior uniform in a truncated scalar chart.
    assign = rng.random(u.shape)
    interior = np.sin(rng.uniform(np.arcsin(np.sqrt(EDGE)), np.pi / 4, u.shape))**2
    sides = {"learned": u > .5, "coin": rng.random(u.shape) < .5}
    out = {}
    for density, prob in (("observed", rate), ("high", .8)):
        slack = np.where(assign < prob, INSET, interior)
        for orientation, upper in sides.items():
            fraction = np.where(upper, 1 - slack, slack)
            x = lo + (hi - lo) * fraction
            x[:, logs] = lo[logs] * (hi[logs] / lo[logs])**fraction[:, logs]
            out[density, orientation] = x
    return out


def audit(path):
    u = json.loads(path.read_bytes())
    cut, props = discarded(u)
    ids = [i for i, prop in enumerate(props) if prop in BOUNDS]
    lo, hi = np.array([BOUNDS[props[i]] for i in ids]).T
    logs = np.array([props[i] in ("length", "mass") for i in ids])
    rng = np.random.default_rng([u["optimizer_seed"], 0xFACE])
    launches = matched(np.asarray(cut)[:, ids], lo, hi, logs, rng)
    proximity, sides = {}, {}
    for key, x in launches.items():
        assert ((x > lo) & (x < hi)).all()
        f = (x - lo) / (hi - lo)
        f[:, logs] = (np.log(x[:, logs]) - np.log(lo[logs])) / (np.log(hi[logs]) - np.log(lo[logs]))
        proximity[key] = np.minimum(f, 1 - f)
        sides[key] = f > .5
    for density in ("observed", "high"):
        np.testing.assert_allclose(proximity[density, "coin"], proximity[density, "learned"], atol=1e-14)
    for orientation in ("coin", "learned"):
        np.testing.assert_array_equal(sides["observed", orientation], sides["high", orientation])
    return dict(path=str(path), shape=list(x.shape),
                fraction_on_face={k: float((proximity[k, "learned"] < EDGE).mean()) for k in ("observed", "high")})


if __name__ == "__main__":
    rows = [audit(p) for panel in PANELS for p in list(panel_paths(panel))[::2]]
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "launch.json").write_text(json.dumps(rows, indent=2, allow_nan=False) + "\n")
    for key in ("observed", "high"):
        v = np.array([r["fraction_on_face"][key] for r in rows])
        print(key, v, v.mean(), v.std(ddof=1)/np.sqrt(len(v)))
