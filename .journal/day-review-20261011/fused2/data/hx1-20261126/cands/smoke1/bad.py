"""HX1 smoke: a candidate that raises after one evaluation (error path)."""
import numpy as np


def search(ctx):
    ctx.eval_z(np.zeros((1, ctx.dim)))
    raise RuntimeError("deliberate smoke error")
