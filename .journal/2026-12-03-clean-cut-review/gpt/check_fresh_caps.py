"""Fixed-optics common laser scaling with every cap and the homodyne LO."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from differometor.components import EPSILON_0C
from differometor.simulate import simulate
from differometor.utils import calculate_powers

jax.config.update("jax_enable_x64", True)
DATA = Path(".journal/2026-12-02-deeper-search/overnight/blind")
GROUPS = ("hard","soft","detector")


def all_crossings(a, b, relevant, caps):
    # Work in sqrt(W), so the intensity quadratic has physical units.
    p, q = np.abs(a)**2, 2*np.real(a*np.conj(b))
    u = np.abs(b)**2
    roots = [0.,1.]
    for ids, cap in zip(relevant,caps,strict=True):
        for i in np.ravel(ids):
            if p[i] == 0:
                continue
            d = q[i]**2 - 4*p[i]*(u[i]-cap)
            if d >= 0:
                # The root-product form avoids subtracting nearly equal numbers twice.
                n = -(q[i]+np.copysign(np.sqrt(d),q[i]))/2
                r = [n/p[i], (u[i]-cap)/n] if n else [0.]
                roots.extend(float(v) for v in r if 0 < v < 1)
    return sorted(set(roots))


def groups_np(power, det, mirrors, splitters, directional):
    two_sides = []
    for indices,width in [(mirrors,2), (splitters,4)]:
        powers = power[indices].reshape(-1,2,width).max(axis=2)
        two_sides.append(powers)
    sides = np.concatenate(two_sides)
    hard = sides.max(axis=1)
    soft = np.concatenate([sides.min(axis=1), power[directional].ravel()])
    return np.array([hard.max(initial=0),soft.max(initial=0),power[det].max(initial=0)])


def run(case):
    start_time = time.monotonic()
    pth = DATA / f"input-{case}.json"
    packet = json.loads(pth.read_bytes())
    row = packet["row"]
    x = np.asarray(row["best_bounded"])
    with redirect_stdout(sys.stderr):
        problem = UIFOProblem(size=3, topology_seed=row["topology_seed"])
    lasers = [i for i,p in enumerate(problem.optimization_pairs) if p[-1]=="power"]
    caps = np.array([problem.power_thresholds[k] for k in GROUPS])
    det, mirrors, splitters, directional, *_ = problem._q_metadata
    ports = [np.asarray(v) for v in [det,mirrors,splitters,directional]]
    if any(v.ndim != 1 for v in ports):
        ports = [v.ravel() for v in ports]
    progress = dict(topology_seed=row["topology_seed"], homodyne=bool(problem._homodyne),
                    n_lasers=len(lasers), original_loss=row["best"])
    work = jax.jit(lambda x: simulate(**{**problem._q_arrays,"optimized_parameters":x})[0])

    def set_scale(s):
        v=x.copy()
        v[lasers]=x[lasers]*s*s
        return v

    def e(s):
        return np.asarray(work(jnp.asarray(set_scale(s)))).ravel()*np.sqrt(0.5*EPSILON_0C)

    b=e(0.)
    a=e(1.)-b

    def fresh(s):
        val = e(s)
        gp = np.array([np.asarray(v).max(initial=0.) for v in
                       calculate_powers(work(jnp.asarray(set_scale(s))),*problem._q_metadata)])
        g2 = groups_np(np.abs(val)**2,*ports)
        assert np.allclose(gp,g2,rtol=1e-10,atol=1e-10)
        return gp

    ref_scale = np.sqrt(json.loads((DATA / "c8-cap-debug.json").read_bytes())[
        "one_step_projection"]["factor"]) if case=="c8" else 0.5
    scale_rows = {}
    errs = []
    for scale in (0.,0.005,0.02,ref_scale,0.19,0.52,0.79,1.):
        exact=fresh(scale)
        affine=groups_np(np.abs(a*scale+b)**2,*ports)
        errs.append(float(np.max(np.abs(exact-affine)/np.maximum(exact,1e-9))))
        scale_rows[scale]=dict(fresh=exact.tolist(),affine=affine.tolist(), scales_like_power=(fresh(1.)*scale**2).tolist())
    # Existing c8 recovery margin. Require every predicted cap after scale.
    target=.999*caps
    beam_ports=np.concatenate([ports[1],ports[2]])
    boundaries=all_crossings(a,b,[beam_ports,np.concatenate([beam_ports,ports[3]]),ports[0]],target)
    intervals=[]
    for lo,hi in zip(boundaries,boundaries[1:]):
        if np.all(groups_np(np.abs(a*(lo+hi)/2+b)**2,*ports)<=target):
            intervals.append((lo,hi))
    if intervals:
        lo,hi=intervals[-1]
        point=max(lo,hi-1e-6*(hi-lo))
        selected=fresh(point)
        assert np.all(selected<=target+1e-9)
        out=dict(amplitude_factor=point,power_factor=point**2,powers=selected.tolist())
    else:
        out=None
    return progress | dict(seconds=time.monotonic()-start_time,max_reproduction_error= max(errs),
                            group_order=GROUPS,scale_probes=scale_rows,feasible_intervals=intervals,
                            largest_scale=out)


if __name__ == "__main__":
    for c in sys.argv[1:] or ["c2","c8","c9"]:
        print(json.dumps(run(c)), flush=True)
