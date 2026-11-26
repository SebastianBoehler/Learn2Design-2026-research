"""HX1 smoke: prepare(train) computes a per-property median table; search uses it (prepare path)."""
import numpy as np


def prepare(train):
    by = {}
    for e in train[:200]:
        for k, v in e["kv"].items():
            by.setdefault(k.split("|")[1], []).append(v)
    return {k: float(np.median(v)) for k, v in by.items()}


def search(ctx):
    ctx.log("prepared", len(ctx.prepared))
    X = np.array([[ctx.prepared.get(k.split("|")[1], 0.5 * (a + b)) for k, a, b in zip(ctx.keys, ctx.lb, ctx.ub)]])
    X = np.clip(np.repeat(X, 64, axis=0), ctx.lb, ctx.ub)
    while True:
        ctx.eval_x(ctx.resonate(X))
