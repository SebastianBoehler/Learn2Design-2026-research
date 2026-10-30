"""Routing-phase follow-up to resonance stage 0: coordinate descent over non-resonance phases (Oct 25).

    nice ../../../.venv/bin/python -m lab.mechanism.resonance_routing --library LIB --exclude TOPOS \
        --stage0 DIR --shard 0/2 --out DIR

For each stage-0 design, draw 0 is rebuilt exactly (same RNG): C2 = scrambled tunings, true cavity phases,
lock to the true states, lasers rescaled to the true load. Then two arms, two Gauss-Seidel sweeps each:
  CDR  from C2, coordinates = every tuning that is not a cavity end + each cavity's common mode
       (both ends moved so that psi stays fixed); cavities re-locked after each sweep
  CDA  from C0p (scrambled, power rescaled), coordinates = every tuning on its own (no cavity knowledge)
Each coordinate: 90-point full-period (180 deg) grid on the objective (loss + penalty), then two log-grid
refinements around the best point; the move is kept only if the objective improves.
See docs/research/2026-10-25-resonance-stage0-result.md (follow-up section).
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from lab.mechanism import resonance_lock as RL
from lab.mechanism.resonance_stage0 import SEED, Env, library_designs

COARSE, REFINE_POINTS, REFINE_PASSES, SWEEPS = 90, 15, 2, 2


def wrap_into(y, j, lb, ub):
    while y[j] > ub[j]:
        y[j] -= 180.0
    while y[j] < lb[j]:
        y[j] += 180.0


def moved(x, d, t, lb, ub):
    y = x + t * d
    for j in np.flatnonzero(d):
        wrap_into(y, j, lb, ub)
    return y


def coords(env, cavs, routing_only):
    ends = {e["tuning"] for c in cavs for e in c["ends"]}
    out = []
    for j in env.tunings:
        if routing_only and j in ends:
            continue
        d = np.zeros(len(env.lb))
        d[j] = 1.0
        out.append(d)
    if routing_only:
        for c in cavs:
            (a, b) = c["ends"]
            d = np.zeros(len(env.lb))
            d[a["tuning"]] = a["sign"]
            d[b["tuning"]] = -b["sign"]
            out.append(d)  # psi = s_a phi_a + s_b phi_b unchanged; period 180 in t
    return out


def scan(env, x, d, f0):
    t = np.linspace(-90.0, 90.0, COARSE, endpoint=False)
    f = env.value(np.array([moved(x, d, s, env.lb, env.ub) for s in t]))[0]
    best_t, best_f = float(t[np.argmin(f)]), float(np.min(f))
    gap = 180.0 / COARSE
    for _ in range(REFINE_PASSES):
        g = np.logspace(-6, np.log10(gap), REFINE_POINTS)
        tt = best_t + np.concatenate([-g, g])
        ff = env.value(np.array([moved(x, d, s, env.lb, env.ub) for s in tt]))[0]
        if np.min(ff) < best_f:
            best_t, best_f = float(tt[np.argmin(ff)]), float(np.min(ff))
        gap /= 10.0
    if best_f < f0:
        return moved(x, d, best_t, env.lb, env.ub), best_f
    return x, f0


def descend(env, x, cs, relock=None):
    f = float(env.value(x)[0][0])
    trace = [f]
    for _ in range(SWEEPS):
        for d in cs:
            x, f = scan(env, x, d, f)
        if relock is not None:
            y = relock(x)
            fy = float(env.value(y)[0][0])
            if fy < f:
                x, f = y, fy
        trace.append(f)
    tot, sens, feas = env.value(x)
    return x, dict(trace=trace, total=float(tot[0]), loss=float(sens[0]), feasible=bool(feas[0]))


def run_design(entry):
    env = Env(entry["topology_seed"])
    x = np.array([entry["kv"][k] for k in env.keys], float)
    cavs = RL.cavities(env.problem, x, env.idx, env.pti)
    load_true = float(env.load(x)[0])
    meas = {c["name"]: RL.measure(x, c, env.carrier_power, env.lb, env.ub) for c in cavs}
    targets = {k: RL.target_of(m) for k, m in meas.items()}
    rng = np.random.default_rng([SEED, entry["topology_seed"]])  # draw 0 of stage 0
    xs = np.array(x, copy=True)
    xs[env.tunings] = rng.uniform(env.lb[env.tunings], env.ub[env.tunings])
    c1 = xs
    for c in cavs:
        c1 = RL.set_psi(c1, c, RL.psi(x, c), env.lb, env.ub)
    c2, _ = RL.lock(c1, cavs, targets, env.carrier_power, env.lb, env.ub)
    c2, _ = env.power_to(c2, load_true)
    c0p, _ = env.power_to(xs, load_true)
    relock = lambda y: RL.lock(y, cavs, targets, env.carrier_power, env.lb, env.ub, sweeps=1)[0]
    ref = env.value(x)
    out = dict(
        topology_seed=entry["topology_seed"],
        ref_loss=float(ref[1][0]),
        n_cavities=len(cavs),
        C2_total=float(env.value(c2)[0][0]),
        C0p_total=float(env.value(c0p)[0][0]),
    )
    for arm, start, cs, rl in (
        ("CDR", c2, coords(env, cavs, True), relock),
        ("CDA", c0p, coords(env, cavs, False), None),
    ):
        t0 = time.time()
        _, res = descend(env, start, cs, rl)
        out[arm] = dict(n_coords=len(cs), seconds=time.time() - t0, **res)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True)
    ap.add_argument("--exclude", required=True)
    ap.add_argument("--stage0", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=10)
    a = ap.parse_args()
    exclude = {int(l.split()[0]) for l in open(a.exclude).read().splitlines()[:20] if l.strip()}
    used = {int(p.stem.split("-")[1]) for p in Path(a.stage0).glob("design-*.json")}
    k, n_sh = (int(v) for v in a.shard.split("/"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    picks = [e for e in library_designs(a.library, exclude, 10) if e["topology_seed"] in used][: a.n]
    for j, entry in enumerate(picks):
        path = out / f"routing-{entry['topology_seed']}.json"
        if j % n_sh != k or path.exists():
            continue
        res = run_design(entry)
        path.write_text(json.dumps(res, indent=1))
        print(entry["topology_seed"], {a_: round(res[a_]["total"], 3) for a_ in ("CDR", "CDA")}, flush=True)


if __name__ == "__main__":
    main()
