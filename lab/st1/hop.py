"""ST1 arm H designs: structured power re-routing hops from each start (CPU, reference differometor carrier).

A mirror tuning at a lock (within 0.01 deg of k*180) keeps its cavity resonant; a 90 deg shift makes it anti-resonant
and moves the carrier elsewhere. Per case, 24 variants (seeded, recorded):
  unlock  (8)  shift one end mirror of one of the four brightest legs by 90 deg (towards the box interior)
  relock  (8)  write resonance at the bound (+-360 deg, PZ1) into the tunings of two random dark mirrors (< 0.1 MW)
  swap    (8)  both at once: one bright mirror unlocked and two dark mirrors resonated
Everything else stays as in the start. The original start is not included; polish screens the variants by merit.

    .venv/bin/python lab/st1/hop.py   # data/st1-20261128/starts.jsonl -> hop-designs.jsonl
"""
import json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/st1-20261128"
sys.path.append(str(F2))
DARK_W, LOCK_DEG, N_EACH = 1e5, 0.01, 8


def tuning_index(keys):
    """{mirror name: index of its tuning} for plain mirrors (names starting with 'm'; centres excluded)."""
    out = {}
    for i, k in enumerate(keys):
        comp, prop = (s.strip("'") for s in k.split("|", 1))
        if prop == "tuning" and comp.startswith("m"):
            out[comp] = i
    return out


def unlock(x, i, lb, ub):
    t = x[i]
    x[i] = np.clip(t - 90.0 if t > 0 else t + 90.0, lb[i], ub[i])


def relock(x, i, rng):
    x[i] = 360.0 if rng.random() < 0.5 else -360.0


def hops(x0, keys, lb, ub, hard_w, top_legs, seed):
    """[(description, x)] for the 24 variants. hard_w: {component: hard-side W}; top_legs: ['a|b', ...] brightest."""
    rng = np.random.default_rng(seed)
    ti = tuning_index(keys)
    bright = [m for leg in top_legs for m in leg.split("|") if m in ti and hard_w.get(m, 0) > 1e6]
    dark = sorted(m for m in ti if hard_w.get(m, 0) < DARK_W)
    out = []
    for kind in ("unlock", "relock", "swap"):
        for _ in range(N_EACH):
            x, moved = np.array(x0, float), []
            if kind in ("unlock", "swap") and bright:
                m = bright[rng.integers(len(bright))]
                unlock(x, ti[m], lb, ub); moved.append(f"unlock {m}")
            if kind in ("relock", "swap") and len(dark) >= 2:
                for m in rng.choice(dark, 2, replace=False):
                    relock(x, ti[m], rng); moved.append(f"relock {m}")
            if moved:
                out.append((f"{kind}: " + ", ".join(moved), x))
    return out


def main():
    import jax
    jax.config.update("jax_enable_x64", True)
    from dfbench.problems import UIFOProblem
    from pf0_power_census import tracer
    from prune import power_report
    from s2ft_base import pair_key
    rows = []
    for line in (DATA / "starts.jsonl").read_text().splitlines():
        s = json.loads(line)
        p = UIFOProblem(size=3, topology_seed=s["topology_seed"])
        keys = [pair_key(q) for q in p.optimization_pairs]
        lb, ub = (np.asarray(b, float) for b in np.asarray(p.bounds))
        x0 = np.asarray(s["best_bounded"], float)
        hard_w = {c: v[0] for c, v in power_report(p, x0).items()}
        top = tracer(p)(x0)["top_legs"]
        for desc, x in hops(x0, keys, lb, ub, hard_w, top, seed=s["optimizer_seed"]):
            rows.append(dict(case=s["case"], topology_seed=s["topology_seed"], best=None, hop=desc,
                             best_bounded=x.tolist()))
        print(s["case"], sum(r["case"] == s["case"] for r in rows), "variants", flush=True)
    (DATA / "hop-designs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


if __name__ == "__main__":
    main()
