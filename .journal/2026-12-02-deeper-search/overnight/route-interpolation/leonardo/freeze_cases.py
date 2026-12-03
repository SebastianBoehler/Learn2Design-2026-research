"""Generate starts between two different high-quality power routes."""

import hashlib
import json
from pathlib import Path

import jax
import numpy as np
from scipy.special import expit, logit
from dfbench.problems import UIFOProblem
from lab.agentkit.paths import CAMPAIGN_DATA

HERE = Path(__file__).parent
FRACTIONS = (.02, .08, .20, .40, .65, .90)


def vectors(p, first, second, seed):
    lb, ub = np.asarray(p.bounds)
    a, b = np.asarray(first), np.asarray(second)
    props = [s[-1] if isinstance(s[-1], str) else s[-1][-1] for s in p.optimization_pairs]
    kind = np.array(props)
    mirror = (kind == "tuning") & np.array([str(s[0]).startswith("m") for s in p.optimization_pairs])
    log_k = np.isin(kind, ["mass", "length"])
    reflect = kind == "reflectivity"
    phase = (b[mirror] - a[mirror] + 90.) % 180. - 90.
    names = [(k, i) for i, k in enumerate(kind)]
    out = []
    for t in FRACTIONS:
        v = (1-t) * a + t*b
        v[mirror] = (a[mirror] + t * phase + 360.) % 720. - 360.
        v[log_k] = np.exp((1-t)*np.log(a[log_k]) + t*np.log(b[log_k]))
        v[reflect] = expit((1-t)*logit(np.clip(a[reflect],1e-12,1-1e-12))
                           + t*logit(np.clip(b[reflect],1e-12,1-1e-12)))
        out.append(np.clip(v,lb,ub))
    rng = np.random.default_rng(seed)
    jitter = np.asarray([{"tuning": 1e-6, "angle": 1e-6}.get(k,.0001)*(1 if k in {"tuning","angle"} else ub[i]-lb[i])
                         for k,i in names])
    baseline = []
    for x in (a,b):
        baseline.append(x)
        delta = rng.uniform(-1.,1.,size=len(x)) * jitter
        baseline.extend((np.clip(x+delta,lb,ub),np.clip(x-delta,lb,ub)))
    return baseline,out


if __name__ == "__main__":
    jax.config.update("jax_enable_x64", True)
    source = CAMPAIGN_DATA / "an1-20261201"
    map_file = (source/"map.json").read_bytes()
    point_file = (source/"points-r4.jsonl").read_bytes()
    points = {p["label"]: p for p in map(json.loads,point_file.splitlines())}
    for group in json.loads(map_file):
        if group["case"] not in {"r4-c2","r4-c8","r4-c9"}:
            continue
        case=group["case"].split("-")[1]
        rows = sorted((r for r in group["rows"] if r["kind"]=="final" and r["valley"]>=0),
                      key=lambda r:r["loss"])
        a=rows[0]; b=next(r for r in rows if r["valley"]!=a["valley"])
        pa,pb=(points[r["label"]] for r in (a,b))
        assert pa["topology_seed"]==pb["topology_seed"]==group["seed"]
        p=UIFOProblem(size=3,topology_seed=group["seed"])
        baseline,new=vectors(p,pa["x"],pb["x"],20261203)
        assert len(baseline)==len(new)==6
        assert np.isfinite(np.asarray([*baseline,*new])).all()
        def arm(xs):
            return {"rows":[{"vector":x.tolist()} for x in xs]}
        row=dict(case=case,topology=p.topology_string,topology_seed=group["seed"],
                 arms={"original":arm(baseline),"alternate":arm(new)}, fractions=FRACTIONS,
                 parents=[dict(label=r["label"],loss=r["loss"],power_route=r["valley"]) for r in (a,b)],
                 source_sha256={k:hashlib.sha256(v).hexdigest() for k,v in (("map",map_file),("points",point_file))})
        print(case,row["parents"],flush=True)
        with (HERE/f"{case}.json").open("x") as f:
            json.dump(row,f,sort_keys=True)
