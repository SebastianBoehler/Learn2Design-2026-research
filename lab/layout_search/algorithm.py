"""Four donor-free search policies using only the supplied public Objective."""
import time

import numpy as np
from dfbench import OptimizationAlgorithm

from .geometry import initialize, mutate_layout, properties, step_sizes
from lab.qn_portfolio.batched_lbfgsb import BatchedLBFGSB

METHODS = ('fresh-adam', 'fresh-qn', 'layout-adam', 'layout-qn')
MARGIN = 1e-6  # Derivatives of optical amplitude sqrt(R), sqrt(1-R) are singular at bounds.


class LayoutSearch(OptimizationAlgorithm):
    def __init__(self, method, checkpoint=None):
        if method not in METHODS:
            raise ValueError(method)
        self.method, self.checkpoint = method, checkpoint

    def optimize(self, objective, random_seed=0):
        import jax
        jax.config.update('jax_enable_x64', True)
        obj = objective
        obj.set_space_mode(False)
        lb, ub = np.asarray(obj.bounds, float)
        width = ub - lb
        names = properties(obj.optimization_pairs)
        rng = np.random.default_rng(random_seed)
        u = np.clip(initialize(rng, names, lb, ub), MARGIN, 1.0 - MARGIN)
        scale = step_sizes(names, width)
        obj.warmup_vmap_value_and_grad_aux(batch_size=8)
        obj.start_logging()
        self.best, self.best_u, self.curve = np.inf, None, []
        self.invalid_gradients, self.layout_trials, self.cycles = 0, 0, 0

        def evaluate(points):
            count = len(points)
            if obj.budget_exceeded:
                raise BudgetStop()
            # Keep compilation shape at eight even as QN workers converge.
            padded = np.concatenate([points, np.repeat(points[:1], 8 - count, axis=0)])
            history_count = len(obj.time_steps)
            loss, gradient, aux = obj.vmap_value_and_grad_aux(lb + width * padded)
            if len(obj.time_steps) == history_count:
                # Objective rejects calls that finish after its clock expires.
                # Never reuse the preceding call's timestamp for this new point.
                raise BudgetStop()
            loss = np.asarray(loss, float)[:count]
            gradient = np.asarray(gradient, float)[:count] * width
            feasible = np.asarray(aux['is_feasible'], bool)[:count]
            logged_time = float(obj.time_steps[-1])
            timely = logged_time <= obj.max_time
            ok = feasible & np.isfinite(loss)
            if timely and ok.any():
                index = np.argmin(np.where(ok, loss, np.inf))
                if loss[index] < self.best:
                    self.best, self.best_u = float(loss[index]), points[index].copy()
                    self.curve.append([logged_time, self.best])
                    if self.checkpoint:
                        self.checkpoint(self.snapshot(lb, width))
            bad = ~np.isfinite(loss) | ~np.isfinite(gradient).all(axis=1)
            self.invalid_gradients += int(bad.sum())
            # Invalid chains terminate at this evaluation; they restart next cycle.
            loss = np.where(bad, 1e6, loss)
            gradient = np.where(bad[:, None], 0.0, gradient)
            return loss, gradient, feasible

        try:
            while not obj.budget_exceeded:
                self.cycles += 1
                if self.cycles > 1:
                    if self.method.startswith('layout'):
                        u = mutate_layout(rng, u, obj.optimization_pairs, lb, ub)
                        self.layout_trials += len(u)
                    else:
                        u = initialize(rng, names, lb, ub)
                    if self.best_u is not None:
                        u[0] = self.best_u  # protect best measured basin
                    u = np.clip(u, MARGIN, 1.0 - MARGIN)
                end = time.time() + min(300.0, float(obj.time_left))
                if self.method.endswith('qn'):
                    solver = BatchedLBFGSB(evaluate, len(lb), deadline=end,
                                          bounds=[(MARGIN, 1.0 - MARGIN)] * len(lb))
                    results = solver.run(u)
                    for i, rows in enumerate(results):
                        if rows:
                            u[i] = rows[-1][1]
                else:
                    m, v = np.zeros_like(u), np.zeros_like(u)
                    for step in range(1, 1000000):
                        if time.time() >= end or obj.budget_exceeded:
                            break
                        _, grad, _ = evaluate(u)
                        m = 0.9 * m + 0.1 * grad
                        v = 0.99 * v + 0.01 * grad ** 2
                        update = (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.99 ** step)) + 1e-8)
                        u = np.clip(u - scale * update, MARGIN, 1.0 - MARGIN)
        except BudgetStop:
            pass
        return self.snapshot(lb, width)

    def snapshot(self, lb, width):
        return dict(method=self.method, best_feasible_loss=None if self.best_u is None else self.best,
                    best_bounded=None if self.best_u is None else (lb + width * self.best_u).tolist(),
                    curve=self.curve, invalid_gradients=self.invalid_gradients,
                    layout_trials=self.layout_trials, cycles=self.cycles)


class BudgetStop(Exception):
    """The supplied Objective's scored clock has ended."""
