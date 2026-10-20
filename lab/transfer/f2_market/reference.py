"""Instance data sets and the in-class reference optimum for F2.

Per instance three independent path sets (seeds fixed by the instance): train (what optimisers see,
n_train paths x instance horizon), test (n_test x t_eval, out-of-sample reporting) and population
(n_pop x t_eval, used only to locate the reference optimum). The reference is the planted parameters
refined by Adam on the population set, from the planted start and from small perturbations of it; the
best on the population set wins. It is then evaluated on the test set, which neither it nor any run saw.
"""
import json
import os

import numpy as np
import jax
import jax.numpy as jnp

import market as mk

TRAIN_SEED, TEST_SEED, POP_SEED = 1, 2, 3


def datasets(inst):
    f = inst["family"]
    return dict(train=mk.simulate(inst, f["n_train"], inst["horizon"], TRAIN_SEED),
                test=mk.simulate(inst, f["n_test"], f["t_eval"], TEST_SEED),
                pop=mk.simulate(inst, f["n_pop"], f["t_eval"], POP_SEED))


def objectives(inst, data):
    return dict(train=mk.make_objective(inst, data["train"], chunk=4),
                test=mk.make_objective(inst, data["test"], chunk=8),
                pop=mk.make_objective(inst, data["pop"], chunk=8))


def adam_refine(loss, Z, steps, lr0=0.02):
    Z = jnp.asarray(Z)

    def tot(X):
        l = loss(X)
        return l.sum(), l

    @jax.jit
    def step(Z, m, v, t, lr):
        (_, l), g = jax.value_and_grad(tot, has_aux=True)(Z)
        m = 0.9 * m + 0.1 * g
        v = 0.999 * v + 0.001 * g * g
        return Z - lr * (m / (1 - 0.9 ** t)) / (jnp.sqrt(v / (1 - 0.999 ** t)) + 1e-8), m, v, t + 1, l
    m, v = jnp.zeros_like(Z), jnp.zeros_like(Z)
    for i in range(steps):
        lr = lr0 * (0.05 + 0.95 * 0.5 * (1 + np.cos(np.pi * i / steps)))
        Z, m, v, _, _ = step(Z, m, v, jnp.float32(i + 1), jnp.float32(lr))
    return Z


def reference(inst, obj, steps=1500, n_perturb=3, seed=0):
    p0 = mk.planted(inst)
    rng = np.random.default_rng(seed)
    starts = np.stack([p0] + [p0 + 0.1 * rng.standard_normal(mk.D).astype(np.float32) for _ in range(n_perturb)])
    Z = adam_refine(obj["pop"], starts, steps)
    pop = np.asarray(jax.jit(obj["pop"])(Z))
    i = int(np.argmin(pop))
    ref = np.asarray(Z[i])
    ev = lambda key, z: float(jax.jit(obj[key])(jnp.asarray(z)[None])[0])
    # ceiling: the in-sample optimum nearest the reference (refined on train). Its test value bounds the
    # skill a perfect optimiser of the train objective can show from the right basin.
    ceil = np.asarray(adam_refine(obj["train"], ref[None], max(100, steps // 3), lr0=0.01)[0])
    return dict(instance_seed=inst["instance_seed"], ref=ref.tolist(), planted=p0.tolist(),
                ref_pop=float(pop[i]), ref_test=ev("test", ref), ref_train=ev("train", ref),
                planted_pop=ev("pop", p0), planted_test=ev("test", p0), start_pop=pop.tolist(), steps=steps,
                ceiling_train=ev("train", ceil), ceiling_test=ev("test", ceil))


def load_or_make(inst, obj, cache_dir, steps=1500):
    path = os.path.join(cache_dir, f"ref-{inst['instance_seed']}.json") if cache_dir else None
    if path and os.path.exists(path):
        r = json.load(open(path))
        if r.get("family") == inst["family"] and r["steps"] == steps:
            return r
    r = reference(inst, obj, steps)
    r["family"] = inst["family"]
    if path:
        os.makedirs(cache_dir, exist_ok=True)
        tmp = f"{path}.{os.getpid()}.tmp"
        json.dump(r, open(tmp, "w"))
        os.replace(tmp, path)
    return r
