"""Stage 0 of the resonance-enumeration protocol: oracle recovery on deep library designs (local CPU).

    nice ../../../.venv/bin/python -m lab.mechanism.resonance_stage0 --library LIB --exclude TOPOS \
        --n 10 --shard 0/2 --out DIR

Per design (deep library v1 entry on its own topology, re-evaluated before use):
  checks   carrier linearity in laser power; per-cavity scan at the true design (peak vs analytic
           resonance, measured vs analytic half-width, the true state)
  draws    8 x all tunings uniform in bounds, then conditions
           C0 scrambled | C0p + power to the true load | C1 oracle psi analytic + power
           C2 C1 + lock to the true states + power | D1 all FP-cavity end tunings true + power
           C3 C2 + 96-step Adam burst | Ctl C0 + the same burst
           D2 only FP-cavity end tunings scrambled (routing phases true) | D2L D2 + lock (added after smoke)
  rank     draw 0: all 2^r canonical patterns (r <= 10 by finesse) at load 0.98, rank of the true pattern,
           single-cavity detuning of the best 8, lock of the best 8, burst of those 8
Outputs one JSON per design; `resonance_stage0_summary` aggregates. Research only, no cloud.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

from lab.mechanism import resonance_lock as RL

FASTSIM = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fastsim3"
DRAWS, BURST_STEPS, BURST_BATCH = 8, 96, 8
CARRIER_CHUNK, VALUE_CHUNK = 64, 16
MAX_R, LOAD_ENUM, TOP_K = 10, 0.98, 8
DETUNINGS = (-0.9, -0.58, -0.3, 0.3, 0.58, 0.9)
LR, LR_FINAL, B1, B2, EPS, CLIP = 0.2, 0.1, 0.9, 0.99, 1e-8, 1.0  # = fused2/s2ft_base audition burst
SEED = 2026102501


class Env:
    def __init__(self, topology_seed: int):
        sys.path.insert(0, str(FASTSIM))
        import jax
        import jax.numpy as jnp
        import fastobj
        from differometor.components import power_detector
        from differometor.utils import calculate_powers
        from lab.mechanism.core import pair_index

        self.jnp = jnp
        p = self.problem = fastobj.make_problem(int(topology_seed))
        self.lb, self.ub = (np.asarray(b, float) for b in p.bounds)
        self.idx, self.pti = pair_index(p), p._q_metadata[4]
        self.keys = [f"{repr(q[0])}|{repr(q[1])}" for q in p.optimization_pairs]
        kinds = [q[1] if isinstance(q[0], str) else q[0][1] for q in p.optimization_pairs]
        self.tunings = [i for i, k in enumerate(kinds) if k == "tuning"]
        self.lasers = [i for i, k in enumerate(kinds) if k == "power"]
        qa, qm, th = dict(p._q_arrays), p._q_metadata, p.power_thresholds
        caps = (th["hard"], th["soft"], th["detector"])

        def carrier(x):
            c = fastobj.carrier_stage(qa, x)[2].T
            groups = [g.squeeze() for g in calculate_powers(c, *qm)]
            load = jnp.max(jnp.concatenate([jnp.atleast_1d(g / cap) for g, cap in zip(groups, caps)]))
            return power_detector(c).squeeze(), load

        def value(x):
            tot, aux = p.objective_function_aux(x)
            return tot, aux["sensitivity_loss"], aux["is_feasible"]

        span = self.ub - self.lb

        def zval(z):
            x = jnp.asarray(self.lb) + jnp.asarray(span) * jax.nn.sigmoid(z)
            tot, aux = p.objective_function_aux(x)
            return tot, (aux["sensitivity_loss"], aux["is_feasible"])

        self._carrier = jax.jit(jax.vmap(carrier))
        self._value = jax.jit(jax.vmap(value))
        self._grad = jax.jit(jax.vmap(jax.value_and_grad(zval, has_aux=True)))

    def _chunked(self, fn, X, chunk):
        X = np.atleast_2d(np.asarray(X, float))
        outs = []
        for i in range(0, len(X), chunk):
            blk = X[i : i + chunk]
            m = len(blk)
            blk = np.concatenate([blk, np.repeat(blk[-1:], chunk - m, 0)]) if m < chunk else blk
            outs.append([np.asarray(o)[:m] for o in fn(self.jnp.asarray(blk))])
        return [np.concatenate([o[k] for o in outs]) for k in range(len(outs[0]))]

    def carrier_power(self, X):
        return self._chunked(self._carrier, X, CARRIER_CHUNK)[0]

    def load(self, X):
        return self._chunked(self._carrier, X, CARRIER_CHUNK)[1]

    def value(self, X):
        tot, sens, feas = self._chunked(self._value, X, VALUE_CHUNK)
        return tot, sens, feas.astype(bool)

    def power_to(self, x, load_target):
        """Scale all lasers jointly so the max load ratio equals load_target (carrier is linear in power)."""
        cur = float(self.load(x)[0])
        y = np.array(x, float, copy=True)
        s = load_target / max(cur, 1e-300)
        y[self.lasers] = np.clip(y[self.lasers] * s, self.lb[self.lasers], self.ub[self.lasers])
        return y, dict(scale=s, clipped=bool(np.any(y[self.lasers] != np.array(x)[self.lasers] * s)))

    def burst(self, X, steps=BURST_STEPS):
        """Audition-style Adam burst in sigmoid-logit space; best feasible sensitivity loss per row."""
        X = np.atleast_2d(np.asarray(X, float))
        n = len(X)
        X = np.concatenate([X, np.repeat(X[-1:], BURST_BATCH - n, 0)]) if n < BURST_BATCH else X
        u = np.clip((X - self.lb) / (self.ub - self.lb), 1e-12, 1 - 1e-12)
        z = np.log(u / (1 - u))
        m, v = np.zeros_like(z), np.zeros_like(z)
        best = np.full(len(z), np.inf)
        for s in range(1, steps + 1):
            (tot, (sens, feas)), g = self._grad(self.jnp.asarray(z))
            sens, feas, g = np.asarray(sens), np.asarray(feas).astype(bool), np.asarray(g)
            best = np.where(feas & np.isfinite(sens), np.minimum(best, sens), best)
            g = np.where(np.isfinite(g), g, 0.0)
            g *= np.minimum(1.0, CLIP / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
            m = B1 * m + (1 - B1) * g
            v = B2 * v + (1 - B2) * g * g
            step = (m / (1 - B1**s)) / (np.sqrt(v / (1 - B2**s)) + EPS)
            z = z - LR * (LR_FINAL + (1 - LR_FINAL) * (1 - (s - 1) / steps)) * step
        _, sens, feas = self.value(self.lb + (self.ub - self.lb) / (1 + np.exp(-z)))
        best = np.where(feas & np.isfinite(sens), np.minimum(best, sens), best)
        return best[:n]


def library_designs(path, exclude, n):
    """First n topology seeds (ascending) outside `exclude`, deepest entry each; re-evaluated by caller."""
    with open(path) as fh:
        entries = [e for e in json.load(fh)["entries"] if e["loss"] < 0 and e["topology_seed"] not in exclude]
    best = {}
    for e in entries:
        s = e["topology_seed"]
        if s not in best or e["loss"] < best[s]["loss"]:
            best[s] = e
    return [best[s] for s in sorted(best)][: 3 * n]  # spares for entries that fail re-evaluation


def row(env, x):
    tot, sens, feas = env.value(x)
    return dict(total=float(tot[0]), loss=float(sens[0]), feasible=bool(feas[0]))


def checks(env, x, cavs):
    base = env.carrier_power(x)[0]
    lin = {}
    for s in (0.5, 2.0):
        y = np.array(x, copy=True)
        y[env.lasers] *= s
        p = env.carrier_power(y)[0]
        hot = base > 1e-9 * base.max()
        lin[str(s)] = float(np.max(np.abs(p[hot] / (s * base[hot]) - 1)))
    meas = {c["name"]: RL.measure(x, c, env.carrier_power, env.lb, env.ub) for c in cavs}
    rows = []
    for c in cavs:
        m = meas[c["name"]]
        rows.append(
            dict(
                cavity=c["name"],
                finesse=c["finesse"],
                hwhm_analytic=c["hwhm_analytic"],
                analytic_res_offset=float(RL.wrap90(-RL.psi(x, c))),
                **m,
            )
        )
    return lin, meas, rows


def run_design(env, entry, rng):
    x = np.array([entry["kv"][k] for k in env.keys], float)
    ref = row(env, x)
    out = dict(topology_seed=entry["topology_seed"], stored_loss=entry["loss"], ref=ref)
    if not ref["feasible"] or abs(ref["loss"] - entry["loss"]) > 1e-3:
        out["skipped"] = "re-evaluation mismatch or infeasible"
        return out
    cavs = RL.cavities(env.problem, x, env.idx, env.pti)
    load_true = float(env.load(x)[0])
    lin, meas, cav_rows = checks(env, x, cavs)
    targets = {k: RL.target_of(m) for k, m in meas.items()}
    psi_true = {c["name"]: RL.psi(x, c) for c in cavs}
    out.update(n_cavities=len(cavs), n_tunings=len(env.tunings), load_true=load_true, linearity=lin, cavities=cav_rows)
    conds = {k: [] for k in ("C0", "C0p", "C1", "C2", "D1", "D2", "D2L")}
    starts = {"C2": [], "C0": []}
    lock_logs = []
    for _ in range(DRAWS):
        xs = np.array(x, copy=True)
        xs[env.tunings] = rng.uniform(env.lb[env.tunings], env.ub[env.tunings])
        c1 = xs
        for c in cavs:
            c1 = RL.set_psi(c1, c, psi_true[c["name"]], env.lb, env.ub)
        c2, log = RL.lock(c1, cavs, targets, env.carrier_power, env.lb, env.ub)
        d1 = np.array(xs, copy=True)
        for c in cavs:
            for e in c["ends"]:
                d1[e["tuning"]] = x[e["tuning"]]
        d2 = np.array(x, copy=True)  # added after the smoke: only FP-cavity end tunings scrambled
        for c in cavs:
            for e in c["ends"]:
                d2[e["tuning"]] = xs[e["tuning"]]
        d2l, _ = RL.lock(d2, cavs, targets, env.carrier_power, env.lb, env.ub)
        lock_logs.append(log)
        for name, y in (("C0", xs), ("C0p", xs), ("C1", c1), ("C2", c2), ("D1", d1), ("D2", d2), ("D2L", d2l)):
            if name != "C0":
                y, _ = env.power_to(y, load_true)
            conds[name].append(row(env, y))
            if name in starts:
                starts[name].append(y)
    out["conditions"] = conds
    out["lock_failures"] = [sum(e["failed"] for e in log) for log in lock_logs]
    out["lock_steps"] = [len(log) for log in lock_logs]
    out["burst"] = dict(C3=env.burst(np.array(starts["C2"])).tolist(), Ctl=env.burst(np.array(starts["C0"])).tolist())
    out["rank"] = enumeration(env, x, starts["C0"][0], cavs, psi_true, meas)
    return out


def enumeration(env, x_true, xs, cavs, psi_true, meas):
    lead = cavs[:MAX_R]
    true_bits = tuple(int(abs(RL.wrap90(psi_true[c["name"]])) >= 45) for c in lead)
    pats, rows = [], []
    for bits in itertools.product((0, 1), repeat=len(lead)):
        y = xs
        for b, c in zip(bits, lead):
            y = RL.set_psi(y, c, 90.0 * b, env.lb, env.ub)
        pats.append(dict(bits=bits, detune=None))
        rows.append(env.power_to(y, LOAD_ENUM)[0])
    tot, sens, feas = env.value(np.array(rows))
    order = np.argsort(tot)
    true_rank = int(np.where([pats[i]["bits"] == true_bits for i in order])[0][0])
    det_pats, det_rows = [], []
    for i in order[:TOP_K]:
        for k, c in enumerate(lead):
            for d in DETUNINGS:
                y = RL.set_psi(rows[i], c, 90.0 * pats[i]["bits"][k] + d * c["hwhm_analytic"], env.lb, env.ub)
                det_pats.append(dict(bits=pats[i]["bits"], detune=(c["name"], d)))
                det_rows.append(env.power_to(y, LOAD_ENUM)[0])
    tot2, _, _ = env.value(np.array(det_rows))
    all_pats, all_rows = pats + det_pats, rows + det_rows
    all_tot = np.concatenate([tot, tot2])
    best = np.argsort(all_tot)[:TOP_K]
    locked = []
    for i in best:
        pat = all_pats[i]
        tg = {c["name"]: dict(deg=90.0 * b) if b else dict(delta=0.0) for b, c in zip(pat["bits"], lead)}
        if pat["detune"]:
            tg[pat["detune"][0]] = dict(delta=pat["detune"][1])  # psi = peak + d half-widths
        y, _ = RL.lock(all_rows[i], lead, tg, env.carrier_power, env.lb, env.ub)
        locked.append(env.power_to(y, LOAD_ENUM)[0])
    ltot, lsens, lfeas = env.value(np.array(locked))
    burst = env.burst(np.array(locked))
    return dict(
        r=len(lead),
        n_canonical=len(pats),
        n_detuned=len(det_pats),
        true_bits=list(true_bits),
        true_rank=true_rank,
        canonical_best_total=float(tot[order[0]]),
        canonical_true_total=float(tot[order[true_rank]]),
        screen_best_total=float(all_tot[best[0]]),
        best_detuned=bool(all_pats[best[0]]["detune"] is not None),
        locked_loss=[float(v) if f else None for v, f in zip(lsens, lfeas)],
        burst_best=burst.tolist(),
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True)
    ap.add_argument("--exclude", required=True)
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    exclude = {int(l.split()[0]) for l in open(a.exclude).read().splitlines()[:20] if l.strip()}
    k, n_sh = (int(v) for v in a.shard.split("/"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    quota, done = -(-a.n // n_sh), 0  # each shard takes its own candidates (j % n_sh == k) until its quota
    for j, entry in enumerate(library_designs(a.library, exclude, a.n)):
        if done >= quota:
            break
        if j % n_sh != k:
            continue
        path = out / f"design-{entry['topology_seed']}.json"
        if path.exists():
            done += not json.loads(path.read_text()).get("skipped")
            continue
        t0 = time.time()
        env = Env(entry["topology_seed"])
        res = run_design(env, entry, np.random.default_rng([SEED, entry["topology_seed"]]))
        res["seconds"] = time.time() - t0
        path.write_text(json.dumps(res, indent=1))
        done += not res.get("skipped")
        print(entry["topology_seed"], f"{res['seconds']:.0f}s", res.get("skipped", ""), flush=True)


if __name__ == "__main__":
    main()
