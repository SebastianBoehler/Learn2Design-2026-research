import time

import numpy as np

from lab.qn_portfolio.batched_lbfgsb import BatchedLBFGSB


def rosen(U):
    """Batched shifted Rosenbrock on [0,1]^n with minimum at u=0.6 (inside the box)."""
    X = 2.5 * (np.asarray(U) - 0.6) + 1.0
    a, b = X[:, :-1], X[:, 1:]
    loss = np.sum(100 * (b - a ** 2) ** 2 + (1 - a) ** 2, axis=1)
    g = np.zeros_like(X)
    g[:, :-1] += -400 * a * (b - a ** 2) - 2 * (1 - a)
    g[:, 1:] += 200 * (b - a ** 2)
    return loss, 2.5 * g, np.ones(len(U), bool)


def test_batched_instances_converge_and_share_batches():
    rng = np.random.default_rng(0)
    seen = []
    opt = BatchedLBFGSB(rosen, 6, on_eval=lambda U, l, f: seen.append(len(U)))
    outs = opt.run(rng.uniform(0.3, 0.9, size=(8, 6)))
    finals = [o[-1][0] for o in outs]
    assert max(finals) < 1e-8
    assert max(seen) == 8 and opt.batches < sum(o[-1][2] for o in outs)  # requests were batched


def test_box_constraints_are_respected_and_deadline_stops():
    def tilted(U):  # minimum outside the box at u=-1: solution must sit on the lower bound
        U = np.asarray(U)
        return np.sum((U + 1) ** 2, axis=1), 2 * (U + 1), np.ones(len(U), bool)
    outs = BatchedLBFGSB(tilted, 3).run(np.full((4, 3), 0.7))
    assert all(np.allclose(o[-1][1], 0.0) for o in outs)
    slow = BatchedLBFGSB(lambda U: (time.sleep(0.05), rosen(U))[1], 6, deadline=time.time() + 0.3)
    started = time.time()
    slow.run(np.full((4, 6), 0.3), restarts=100)
    assert time.time() - started < 3
