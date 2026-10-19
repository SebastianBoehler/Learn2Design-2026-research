"""Polish: warm-start deep refinement of known designs on one topology (post-competition research tool).

Start: every known design of the topology (bounded x) is re-evaluated fresh (unlogged, before logging);
the best M distinct ones (merit order, RMS u-distance >= min_u) become lineages. After start_logging the
M starts are re-evaluated and their feasible values logged (start_best = min). The lineages run the fused
Adam kernel (fused_kernel.py, S2fT step math, optional S2fTC chart) at an annealed LR lr_start -> lr_end
(geometric or linear in budget progress), with fresh moments and per-row Adam clocks.

C child slots run episodes of child_steps from the current best lineage's best point, kinds in rotation:
  noise  - z + noise * N(0, 1)                               (LR = lineage LR * child_lr_mult)
  reopen - one or two component blocks z / reopen (S2fH hop) (LR = lineage LR * child_lr_mult)
  clone  - exact copy, LR linear from the lineage LR to clone_lr_end over the episode (S2fT tail clone)
A child replaces its parent lineage (state and Adam clock) as soon as its best merit beats the parent's
by adopt_margin; it is respawned on adoption or at the end of its episode. Perturbations act in the
Objective's z (with the chart: y -> z -> perturb -> y).

Import precision: S2fT's bounded_to_z clips u to [1e-12, 1 - 1e-12]; deep designs keep many parameters
closer to the box (28 on the 1491006541 CPU endpoint), and the clip alone moved its loss by 1.2e-3.
Designs are imported with an unclipped logit refined by Newton steps against the Objective's own map, and
the chart defaults to index "mirrors" (chart.py: S2fTC's set also wraps the non-periodic BHBS tuning).

Logging is S2fTX's: after each dispatch, rows whose kernel best improved, is feasible and beats the best
logged value are re-evaluated in one batched value call and logged with Objective.log_evaluation, so every
logged value is an exact-simulator evaluation of the logged z.
"""
from __future__ import annotations

import time

import jax
import jax.numpy as jnp
import numpy as np

import s2ft_base as B
from chart import Chart, chart_from_x
from fused_kernel import build_fused_step, build_value_batch, init_state, row_bias_corrections
from s2ft_base import LC16Cleanroom, MERIT_OFFSET, merit

DEADLINE_SAFETY, DEADLINE_MARGIN_S = 1.5, 0.5
SCREEN_CHUNK = 8
KINDS = ("noise", "reopen", "clone")


def component_groups(keys) -> list:
    """Parameter indices grouped by component (S2fH: the part of the pair key before '|')."""
    groups = {}
    for i, key in enumerate(keys):
        groups.setdefault(key.split("|", 1)[0], []).append(i)
    return [np.array(g) for g in groups.values()]


def distinct_top(merits, u, k: int, min_u: float) -> list:
    """Up to k finite-merit rows in merit order, each at RMS u-distance >= min_u from those kept."""
    keep = []
    for i in np.argsort(merits, kind="stable"):
        if len(keep) == k or not np.isfinite(merits[i]):
            break
        if all(np.sqrt(np.mean((u[i] - u[j]) ** 2)) >= min_u for j in keep):
            keep.append(int(i))
    return keep


class Polish(LC16Cleanroom):
    algorithm_str = "polish_research"

    def __init__(self, designs, k_steps=32, max_starts=8, lr_start=0.02, lr_end=0.0005, lr_shape="geom",
                 chart=False, children=4, child_steps=256, child_kinds=KINDS, noise=0.05, reopen=3.0,
                 child_lr_mult=1.0, clone_lr_end=None, adopt_margin=0.0, min_u=B.LINEAGE_MIN_U,
                 chart_index="mirrors"):
        super().__init__()
        self.designs = [np.asarray(x, dtype=np.float64) for x in designs]
        self.k_steps, self.max_starts, self.children = int(k_steps), int(max_starts), int(children)
        self.lr_start, self.lr_end, self.lr_shape = float(lr_start), float(lr_end), lr_shape
        self.chart_on, self.child_steps, self.kinds = bool(chart), int(child_steps), tuple(child_kinds)
        self.noise, self.reopen, self.child_lr_mult = float(noise), float(reopen), float(child_lr_mult)
        self.clone_lr_end = self.lr_end / 10 if clone_lr_end is None else float(clone_lr_end)
        self.adopt_margin, self.min_u, self.chart_index = float(adopt_margin), float(min_u), chart_index
        assert lr_shape in ("geom", "linear") and set(self.kinds) <= set(KINDS) and self.kinds
        self.stats, self.start_best, self.start_info = {}, None, {}

    def lr(self, prog: float) -> float:
        p = min(max(prog, 0.0), 1.0)
        if self.lr_shape == "geom":
            return self.lr_start * (self.lr_end / self.lr_start) ** p
        return self.lr_start + (self.lr_end - self.lr_start) * p

    # -- lifecycle -----------------------------------------------------------
    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs:
            raise TypeError(f"unexpected keyword arguments: {sorted(kwargs)}")
        seed = 0 if random_seed is None else int(random_seed)
        self.phase_log.clear()
        self.prepare(objective, unbounded=True, random_seed=seed)
        objective.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=B._inverse_unit_mapping)
        self.obj, self.rng, self.notes, self.best_feasible = objective, np.random.default_rng(seed), [], np.inf
        self.keys = [B.pair_key(p) for p in objective.optimization_pairs]
        bounds = np.asarray(objective.bounds, dtype=np.float64)
        self.lb, self.ub, self.n = bounds[0], bounds[1], len(self.keys)
        self.chart = Chart(self.keys, self.lb, self.ub, enabled=self.chart_on, index=self.chart_index)
        self.groups = component_groups(self.keys)
        self.stats = dict(fused_evals=0, fused_dispatches=0, fused_steps=0, logged_rows=0, recheck_rejects=0,
                          rescues=0, precommit_steps=0, natives_path=False, fused_seconds=0.0,
                          spawned={k: 0 for k in self.kinds}, adopted={k: 0 for k in self.kinds})
        vfa = objective._make_value_function_aux(unbounded=True)
        self.value_batch = build_value_batch(vfa)
        y0, mer0 = self._pick_starts()
        M, C, K = len(y0), self.children, self.k_steps
        R = M + C
        t = time.perf_counter()
        self.fused = build_fused_step(vfa, self.chart)
        st = init_state(np.zeros((R, self.n)), np.full(R, np.inf), np.zeros((R, self.n)))
        jax.block_until_ready(self.fused(st, np.zeros(R), *row_bias_corrections(np.ones(R), K)))
        jax.block_until_ready(self.value_batch(jnp.zeros((R, self.n))))
        self._log(f"start: {M} lineages + {C} children, chart {len(self.chart)} tunings, K {K}, "
                  f"compiled in {time.perf_counter() - t:.1f}s")

        objective.start_logging()
        y = np.concatenate([y0, np.repeat(y0[:1], C, axis=0)])
        loss, feas, pen, aux = self._recheck(y)
        best = merit(loss, feas, pen)
        ok = np.flatnonzero((np.arange(R) < M) & feas & np.isfinite(loss))
        if len(ok):
            self._log_rows(y, loss, feas, ok, aux)
            self.start_best = float(loss[ok].min())
        self.start_info = dict(n_starts=M, start_merits=best[:M].tolist(), screen_merits=mer0.tolist())
        self._log(f"starts logged: merits {np.round(best[:M], 5).tolist()}, start_best {self.start_best}")
        best[M:] = np.inf
        self._loop(init_state(y, best, y), M)
        failures = [msg for kind, msg in self.notes if kind == "failure"]
        if failures:
            raise RuntimeError("fail-closed: " + "; ".join(failures))
        return None

    def _pick_starts(self):
        X = [x for x in self.designs if x.shape == (self.n,) and np.all(np.isfinite(x))]
        if not X:
            raise ValueError("no usable design for this topology (best_bounded length/finiteness)")
        y = self._import(np.clip(np.array(X), self.lb, self.ub))
        z = self.chart.to_z(y)
        pad = (-len(z)) % SCREEN_CHUNK
        zp = np.concatenate([z, np.repeat(z[:1], pad, axis=0)])
        mer = []
        for s in range(0, len(zp), SCREEN_CHUNK):
            loss, aux = self.value_batch(jnp.asarray(zp[s:s + SCREEN_CHUNK]))
            mer.append(merit(np.asarray(loss), np.asarray(aux["is_feasible"]).astype(bool), np.asarray(aux["penalty"])))
        mer = np.concatenate(mer)[:len(z)]
        keep = distinct_top(mer, B.sigmoid(z), self.max_starts, self.min_u)
        if not keep:
            raise ValueError("no design with a finite merit")
        self._log(f"designs {len(X)}, distinct starts {len(keep)}, screen merits {np.round(mer[keep], 5).tolist()}")
        return y[keep], mer[keep]

    def _import(self, X):
        """Bounded designs -> internal y whose Objective image reproduces X as closely as float64 allows."""
        fwd = jax.jit(self.obj._map_unbounded_to_bounded_batched)
        span = self.ub - self.lb
        u = np.clip((X - self.lb) / span, 1e-300, 1.0 - 2.0 ** -53)
        z = np.log(u) - np.log1p(-u)
        best_z, err = z.copy(), np.abs(np.asarray(fwd(jnp.asarray(z))) - X)
        for _ in range(4):  # Newton on x(z) = lb + span * sigmoid(z), per coordinate
            s = B.sigmoid(z)
            dz = (X - np.asarray(fwd(jnp.asarray(z)))) / (span * np.maximum(s * (1.0 - s), 1e-300))
            z = z + np.clip(np.where(np.isfinite(dz), dz, 0.0), -1.0, 1.0)
            e = np.abs(np.asarray(fwd(jnp.asarray(z))) - X)
            better = e < err
            best_z[better], err[better] = z[better], e[better]
        self._log(f"import: max |x(z) - x| {err.max():.3e} (clipped logit: "
                  f"{np.abs(np.asarray(fwd(jnp.asarray(B.bounded_to_z(X, self.lb, self.ub)))) - X).max():.3e})")
        if len(self.chart):
            best_z[..., self.chart.ci] = chart_from_x(X[..., self.chart.ci])
        return best_z

    # -- evaluation / logging ------------------------------------------------
    def _recheck(self, y):
        loss, aux = self.value_batch(jnp.asarray(self.chart.to_z(y)))
        return (np.asarray(loss, dtype=np.float64), np.asarray(aux["is_feasible"]).astype(bool),
                np.asarray(aux["penalty"], dtype=np.float64), aux)

    def _log_rows(self, y, loss, feas, idx, aux):
        z = self.chart.to_z(y)
        self.obj.log_evaluation(params=jnp.asarray(z[idx]), loss=jnp.asarray(loss[idx]),
                                aux=jax.tree_util.tree_map(lambda a: jnp.asarray(a)[idx], aux))
        self._track(loss[idx], feas[idx])
        self.stats["logged_rows"] += len(idx)

    # -- children ------------------------------------------------------------
    def _spawn(self, c, state, M, clocks, child):
        z, m, v, best, best_z, dead = state
        p = int(np.argmin(best[:M]))
        kind = self.kinds[sum(self.stats["spawned"].values()) % len(self.kinds)]
        if kind == "clone":
            y = best_z[p].copy()
        else:
            zz = self.chart.to_z(best_z[p])
            if kind == "noise":
                zz = zz + self.noise * self.rng.standard_normal(self.n)
            else:
                for g in self.rng.choice(len(self.groups), size=min(int(self.rng.integers(1, 3)), len(self.groups)),
                                         replace=False):
                    zz[self.groups[g]] = zz[self.groups[g]] / self.reopen
            y = self.chart.wrap(self.chart.from_z(zz)[None])[0]
        z[c], m[c], v[c], best[c], best_z[c], dead[c] = y, 0.0, 0.0, np.inf, y, False
        clocks[c] = 1
        child[c] = dict(parent=p, kind=kind, age=0, lr0=None)
        self.stats["spawned"][kind] += 1

    def _child_lr(self, info, lr_main):
        if info["kind"] != "clone":
            return lr_main * self.child_lr_mult
        if info["lr0"] is None:
            info["lr0"] = lr_main
        s = min((info["age"] + 0.5 * self.k_steps) / self.child_steps, 1.0)
        return info["lr0"] + (self.clone_lr_end - info["lr0"]) * s

    # -- main loop -----------------------------------------------------------
    def _loop(self, state, M):
        obj, K = self.obj, self.k_steps
        state = tuple(np.array(a) for a in state)
        R = len(state[0])
        clocks, child = np.ones(R, dtype=np.int64), {}
        for c in range(M, R):
            self._spawn(c, state, M, clocks, child)
        est, steps = None, 0
        max_time, max_evals = getattr(obj, "_max_time", None), getattr(obj, "_max_evals", None)
        while not obj.budget_exceeded:
            if est is not None and obj.time_left is not None and obj.time_left < DEADLINE_SAFETY * est + DEADLINE_MARGIN_S:
                self._log(f"internal deadline: {obj.time_left:.2f}s left, dispatch ~{est:.2f}s")
                break
            if max_evals is not None and obj.eval_count + self.stats["fused_evals"] >= max_evals:
                break
            prog = obj.budget_progress_fraction
            mid = min(prog + 0.5 * (est or 0.0) / max_time, 1.0) if max_time else prog
            lr_main = self.lr(mid)
            lr = np.array([lr_main if r < M else self._child_lr(child[r], lr_main) for r in range(R)])
            before = state[3].copy()
            t_start = time.perf_counter()
            state = [np.array(a) for a in self.fused(tuple(state), lr, *row_bias_corrections(clocks, K))]
            clocks += K
            steps += K
            self.stats["fused_evals"] += K * R
            self.stats["fused_dispatches"] += 1
            self._after_dispatch(state, before, M, clocks, child)
            dt = time.perf_counter() - t_start
            self.stats["fused_seconds"] += dt
            est = dt if est is None else max(dt, 0.5 * (est + dt))
            if steps % B.LOG_EVERY < K:
                self._log(f"fused step {steps} prog {prog:.3f} lineages {np.round(state[3][:M], 5).tolist()} "
                          f"lr {lr_main:.5f} best feasible {self.best_feasible:.5f}")
        self.stats["fused_steps"] = steps
        self._log(f"done: {steps} fused steps, best feasible {self.best_feasible:.5f} (start {self.start_best}), "
                  f"spawned {self.stats['spawned']}, adopted {self.stats['adopted']}")

    def _after_dispatch(self, state, before, M, clocks, child):
        z, m, v, best, best_z, dead = state
        imp = (best < before) & (best < MERIT_OFFSET) & (best < self.best_feasible)
        if imp.any():
            loss, feas, _, aux = self._recheck(best_z)
            idx = np.flatnonzero(imp & feas & np.isfinite(loss))
            self.stats["recheck_rejects"] += int(imp.sum()) - len(idx)
            if len(idx):
                self._log_rows(best_z, loss, feas, idx, aux)
        for r in np.flatnonzero(dead):
            if r < M:  # S2fT _rescue for a lineage
                z[r] = self.chart.wrap((best_z[r] + B.RESCUE_NOISE * self.rng.standard_normal(self.n))[None])[0]
                dead[r] = False
            else:
                self._spawn(r, state, M, clocks, child)
            self.stats["rescues"] += 1
        for c in range(M, len(z)):
            info = child[c]
            info["age"] += self.k_steps
            p = info["parent"]
            if best[c] < best[p] - self.adopt_margin:
                self._log(f"adopt {info['kind']} child into lineage {p}: {best[p]:.6f} -> {best[c]:.6f}")
                for a in (z, m, v, best, best_z):
                    a[p] = a[c]
                clocks[p] = clocks[c]
                self.stats["adopted"][info["kind"]] += 1
                self._spawn(c, state, M, clocks, child)
            elif info["age"] >= self.child_steps:
                self._spawn(c, state, M, clocks, child)
