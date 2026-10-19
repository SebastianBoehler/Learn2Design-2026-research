"""S2fTX: post-competition RESEARCH variant of S2fT (not a submission; not Objective-only).

Same S2fT logic (s2ft_base.LC16Cleanroom, byte-identical copy of crlean-s2ft/package/
submission.py) with the per-step host overhead removed on the fast exact simulator:

* pre-commit: grad chunk 16 (one call for all chains); the Objective's batched methods are
  compiled as jit(vmap(f)) (differometor_fast.jit_objective_vmaps). The 1024-row uniform
  screen is not evaluated (its RNG draws are still made, so the RNG stream matches S2fT);
  natives are dropped when the library walk can fill all 16 slots, else S2fT's own path.
  Audition rung targets drop the 16 native slots, so library rows survive exactly as in S2fT.
* post-commit: up to COMMIT_ROWS_X distinct locked lineages with fresh Adam moments; at
  SOLO_PROG every lineage gets an annealing clone (tail_lr). Adam runs K steps per device
  dispatch (fused_kernel.py). Improved feasible row-bests are re-evaluated in one batched
  call and logged with Objective.log_evaluation, so every logged value is an exact-simulator
  evaluation. Unlogged fused evaluations are counted in ``fused_evals``.

Research knobs (fused2; every default reproduces S2fTX exactly, see test_fused2.py):
* commit_start: first commit check; later checks are S2fT's points > commit_start + 0.025
  (0.42 -> (0.42, 0.48, 0.53, 0.58) = S2fTL's COMMIT_CHECKS).
* chart: S2fTC's mirror-tuning chart in pre-commit (screen, transplants, audition, main loop,
  selection clones, kicks, rescues) and in the fused kernel (chart.py). Logged params are z.
  chart_index "s2ftc" (default, = S2fTC incl. the non-periodic BHBS tuning) or "mirrors" (chart.py).
* lr_final: end LR of the main schedule LR -> lr_final (S2fT: LR * 0.1 = 0.02).
* tail_lr_end: annealing clone's LR at progress 1 (S2fT: 0.002).
"""
from __future__ import annotations

import time
from collections import Counter

import jax
import jax.numpy as jnp
import numpy as np

import s2ft_base as B
from chart import CHART_D0, Chart, run_audition_w
from fused_kernel import bias_corrections, build_fused_step, build_value_batch, init_state, pad_rows
from s2ft_base import (LC16Cleanroom, MERIT_OFFSET, N_CHAINS, SCREEN_BASE, SCREEN_ROWS_PER_SIGMA, SCREEN_SIGMAS,
                       SHORTLIST, SOLO_PROG, admit, build_screen_pool, bounded_to_z, commit_rows, diversity_pick,
                       library_cap_order, main_lr, run_audition, tail_lr, transplant)

COMMIT_ROWS_X = 4
K_STEPS = 32
GRAD_CHUNK_PROBE_X = (16, 8, 12, 6, 4, 2, 1)
FUSED_PRECOMPILE = True  # compile fused kernels before start_logging (as S2fT warms its batch sizes)
DEADLINE_SAFETY, DEADLINE_MARGIN_S = 1.5, 0.5
COMMIT_RECHECK_GAP = 0.025  # S2fT checks closer than this after commit_start are dropped


def commit_checks(commit_start=None) -> tuple:
    """S2fT's COMMIT_CHECKS, or (commit_start,) + the S2fT points > commit_start + gap."""
    if commit_start is None:
        return tuple(B.COMMIT_CHECKS)
    c = float(commit_start)
    return (c,) + tuple(p for p in B.COMMIT_CHECKS if p > c + COMMIT_RECHECK_GAP)


class S2fTX(LC16Cleanroom):
    algorithm_str = "s2ftx_research"

    def __init__(self, k_steps: int = K_STEPS, commit_rows_x: int = COMMIT_ROWS_X, commit_start=None,
                 chart: bool = False, lr_final=None, tail_lr_end=None, chart_index: str = "s2ftc"):
        super().__init__()
        self.k_steps, self.commit_rows_x = int(k_steps), int(commit_rows_x)
        self.commit_checks = commit_checks(commit_start)
        self.chart_on, self.lr_final, self.tail_lr_end = bool(chart), lr_final, tail_lr_end
        self.chart, self.chart_index = None, chart_index
        self.library_cap, self.rungs = B.LIBRARY_CAP, B.AUDITION_RUNGS  # overridable for short tests
        self.stats = {}

    # -- schedules (None -> S2fT's own functions, bit for bit) -----------------
    def main_lr(self, prog: float) -> float:
        if self.lr_final is None:
            return main_lr(prog)
        return B.LR + (self.lr_final - B.LR) * min(max(prog, 0.0), 1.0)

    def tail_lr(self, prog: float) -> float:
        if self.lr_final is None and self.tail_lr_end is None:
            return tail_lr(prog)
        end = B.TAIL_LR_END if self.tail_lr_end is None else self.tail_lr_end
        s = min(max((prog - SOLO_PROG) / (1.0 - SOLO_PROG), 0.0), 1.0)
        return self.main_lr(SOLO_PROG) + (end - self.main_lr(SOLO_PROG)) * s

    # -- chart-aware coordinate helpers (identity paths when the chart is off) --
    def _wrap(self, y):
        return self.chart.wrap(y) if self.chart is not None else y

    def _to_z(self, y):
        return self.chart.to_z(y) if self.chart is not None else y

    def _uniform_z(self, rows: int):
        if self.chart is None:
            return super()._uniform_z(rows)
        return self.chart.from_x(self.lb + (self.ub - self.lb) * self.rng.random((rows, self.n)))

    def _grad_eval(self, z):
        if self.chart is None:
            return super()._grad_eval(z)
        loss, mer, grad = super()._grad_eval(self.chart.to_z(z))
        return loss, mer, self.chart.grad(z, grad)

    def _value_eval(self, z):
        return super()._value_eval(self._to_z(z))

    def _rescue(self, z, loss, best, best_z) -> None:
        super()._rescue(z, loss, best, best_z)
        self._wrap(z)

    def _kick(self, deme, n_kick, z, m, v, best, last_kick, prog, k) -> None:
        if self.chart is None:
            return super()._kick(deme, n_kick, z, m, v, best, last_kick, prog, k)
        kicked = B.kicked_chains(best, deme, n_kick)  # S2fTC _kick
        ref = B.sigmoid(self.chart.to_z(np.delete(z, kicked, axis=0)))
        picks = B.assign_kick_donors(self.kick_pool, ref, len(kicked))
        for c, j in zip(kicked, picks):
            if j is not None:
                z[c] = (self.chart.from_x(self.lb + (self.ub - self.lb) * self.kick_pool[j])
                        + B.KICK_NOISE * self.rng.standard_normal(self.n))
            m[c], v[c], best[c], last_kick[c] = 0.0, 0.0, np.inf, prog
        self._wrap(z)
        self._log(f"kick step {k} prog {prog:.3f}: {len(kicked)} chains {kicked}, "
                  f"global best merit {np.min(best):.4f}, best feasible {self.best_feasible:.4f}")

    # -- lifecycle -----------------------------------------------------------
    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs:
            raise TypeError(f"unexpected keyword arguments: {sorted(kwargs)}")
        seed = 0 if random_seed is None else int(random_seed)
        self.phase_log.clear()
        self.prepare(objective, unbounded=True, random_seed=seed)
        if not getattr(objective, "_fast_jit_vmaps", False):
            from differometor_fast import jit_objective_vmaps
            jit_objective_vmaps(objective)
        objective.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=B._inverse_unit_mapping)
        self.obj, self.rng = objective, np.random.default_rng(seed)
        self.notes, self.best_feasible = [], np.inf
        self.stats = dict(fused_evals=0, fused_dispatches=0, fused_steps=0, logged_rows=0, recheck_rejects=0,
                          rescues=0, precommit_steps=0, natives_path=False, fused_seconds=0.0)
        self.n = len(objective.optimization_pairs)
        if self.chart_on:  # before warmup: the fused kernel is compiled with the chart
            bounds = np.asarray(objective.bounds, dtype=np.float64)
            self.chart = Chart([B.pair_key(p) for p in objective.optimization_pairs], bounds[0], bounds[1],
                               index=self.chart_index)
            self._log(f"tuning chart ({self.chart_index}): {len(self.chart)} tunings in w (d0 {CHART_D0:g} deg)")
        library = self._open_library()
        self._warmup()

        objective.start_logging()
        target = str(objective.problem_spec["params"]["topology"])
        self.keys = [B.pair_key(p) for p in objective.optimization_pairs]
        bounds = np.asarray(objective.bounds, dtype=np.float64)
        self.lb, self.ub = bounds[0], bounds[1]
        orbit = B.own_orbit(target)
        self.kick_pool = self._kick_pool(library, target, orbit)

        # S2fT's screen RNG draws (base starts + jittered pool), evaluated only if needed.
        self._pool = build_screen_pool(self._uniform_z(SCREEN_BASE), self.rng, SCREEN_SIGMAS, SCREEN_ROWS_PER_SIGMA)
        z0, merits0 = self._initialize_chains_x(library, orbit)
        self._main_loop(z0, merits0)

        failures = [msg for kind, msg in self.notes if kind == "failure"]
        if failures:
            raise RuntimeError("fail-closed: " + "; ".join(failures))
        return None

    def _warmup(self) -> None:
        obj, self.cs = self.obj, None
        for c in GRAD_CHUNK_PROBE_X:
            try:
                obj.warmup_vmap_value_and_grad_aux(batch_size=c)
            except Exception:
                continue
            self.cs = c
            break
        if self.cs is None:
            raise RuntimeError("no batched value_and_grad_aux size could be warmed up")
        cap = self.library_cap
        for extra in ({N_CHAINS % self.cs, cap % self.cs, (N_CHAINS + cap) % self.cs, 1}) - {0}:
            try:
                obj.warmup_vmap_value_and_grad_aux(batch_size=extra)
            except Exception:
                pass
        self.vs = B.VALUE_CHUNK
        obj.warmup_vmap_value_aux(batch_size=self.vs)
        t = time.perf_counter()
        self.fused, self.value_batch = None, None
        if FUSED_PRECOMPILE:  # the callable value_function_aux() returns, built before logging
            self._build_kernels(obj._make_value_function_aux(unbounded=True))
            for rows in (self.commit_rows_x, 2 * self.commit_rows_x):
                st = init_state(np.zeros((rows, self.n)), np.full(rows, np.inf), np.zeros((rows, self.n)))
                bc = bias_corrections(1, self.k_steps)
                jax.block_until_ready(self.fused(st, np.zeros(rows), *bc))
                jax.block_until_ready(self.value_batch(jnp.zeros((rows, self.n))))
        self._log(f"warmup done: grad chunk {self.cs}, value chunk {self.vs}, fused K {self.k_steps} rows "
                  f"{self.commit_rows_x}/{2 * self.commit_rows_x} compiled in {time.perf_counter() - t:.1f}s")

    def _build_kernels(self, value_fn_aux) -> None:
        self.fused = build_fused_step(value_fn_aux, self.chart)
        self.value_batch = build_value_batch(value_fn_aux)

    # -- initialization ------------------------------------------------------
    def _natives(self):
        pool = self._pool
        if self.obj.budget_exceeded:  # nothing left to run: skip the (unlogged) screen
            return pool[:N_CHAINS]
        merits = self._value_eval(pool)
        pick = diversity_pick(pool, merits, self.ub - self.lb, SHORTLIST, N_CHAINS)
        self._log(f"screen (fallback): pool {len(pool)}, best merit {merits.min():.4f}")
        return pool[pick]

    def _initialize_chains_x(self, library, orbit):
        t0 = self.obj.time_elapsed
        lib = [e for e in library if e["topology"] not in orbit]
        to_y = (lambda x: bounded_to_z(x, self.lb, self.ub)) if self.chart is None else self.chart.from_x
        z_lib = np.array([to_y(transplant(e["kv"], self.keys, self.lb, self.ub))
                          for e in lib]) if lib else np.zeros((0, self.n))
        if len(lib) > self.library_cap:
            keep = library_cap_order([e["prior"] for e in lib], self._value_eval(z_lib), self.library_cap)
            lib, z_lib = [lib[i] for i in keep], z_lib[keep]
        walk_slots = sum(min(c, B.PER_TOPOLOGY_CAP) for c in Counter(e["topology"] for e in lib).values())
        if walk_slots >= N_CHAINS:  # natives can never be admitted: drop them and their 16 rung slots
            natives, rungs = np.zeros((0, self.n)), tuple((max(t - N_CHAINS, 0), s) for t, s in self.rungs)
        else:
            self.stats["natives_path"] = True
            natives, rungs = self._natives(), self.rungs
            if not lib:
                self._note("info", "no library candidates; natives go straight to the main loop")
                return natives, np.full(N_CHAINS, np.inf)
        n_nat = len(natives)
        pool = np.concatenate([natives, z_lib])
        priors = [None] * n_nat + [e["prior"] for e in lib]
        topologies = [None] * n_nat + [e["topology"] for e in lib]
        is_library = [False] * n_nat + [True] * len(lib)

        def should_stop():
            return self.obj.budget_exceeded or self.obj.time_elapsed - t0 > B.AUDITION_CAP_S

        if self.chart is None:
            aud = run_audition(pool, n_nat, lambda z: self._grad_eval(z)[1:], should_stop, rungs)
        else:
            aud = run_audition_w(pool, n_nat, lambda z: self._grad_eval(z)[1:], should_stop, rungs, self._wrap)
        seconds = self.obj.time_elapsed - t0
        if aud["completed"] == 0:
            natives = natives if n_nat else self._natives()
            self._note("info", f"audition completed no rung ({aud['steps']} steps, {seconds:.0f}s); natives kept")
            return natives, (aud["best"][:n_nat] if n_nat else np.full(N_CHAINS, np.inf))
        chosen = admit(aud["best"], priors, topologies, is_library, aud["alive"], N_CHAINS)
        self._log(f"admission: {sum(is_library[i] for i in chosen)} from library, natives {n_nat}, rungs "
                  f"{aud['completed']}, steps {aud['steps']}, alive sizes {aud['sizes']}, {seconds:.0f}s, "
                  f"best merit {aud['best'][chosen[0]]:.4f}")
        return aud["best_z"][chosen], aud["best"][chosen]

    # -- pre-commit main loop (S2fT, minus the batch-2 tail) -----------------
    def _main_loop(self, z, audition_merits):
        obj, rng = self.obj, self.rng
        z = np.array(z, dtype=np.float64)
        m, v = np.zeros_like(z), np.zeros_like(z)
        best, best_z = np.full(len(z), np.inf), z.copy()
        last_kick = np.full(len(z), -1e9)
        demes = [np.arange(B.DEME_SIZE), np.arange(B.DEME_SIZE, 2 * B.DEME_SIZE)]
        n_kick = int(round(B.KICK_FRACTION * B.DEME_SIZE))
        kicks_on = len(self.kick_pool) > 0
        state_a, state_b = dict(best=np.inf, last_improve=0.0), dict(pending=list(B.DEME_B_SCHEDULE))
        selections, history, k, commit_checks = list(B.SELECTION_POINTS), [], 0, list(self.commit_checks)
        while not obj.budget_exceeded:
            k += 1
            loss, merits, grads = self._grad_eval(z)
            if k == 1:
                self._log(f"main start: merit min {merits.min():.4f} median {np.median(merits):.4f}, "
                          f"feasible {int(np.sum(merits < MERIT_OFFSET))}/{len(z)}")
            better = merits < best
            best[better], best_z[better] = merits[better], z[better]
            m, v, step = B.adam_direction(m, v, B.sanitize_grad(grads), k)
            prog = obj.budget_progress_fraction
            if k % B.HISTORY_EVERY == 0:
                history.append((prog, best.copy()))
            lr = self.main_lr(prog)
            z = self._wrap(z - lr * step)
            self._rescue(z, loss, best, best_z)
            due = [p for p in selections if prog >= p]
            if due:
                selections = [p for p in selections if p not in due]
                scores = B.extrapolated_scores(history, best, prog)
                m, v = B.apply_selection(z, best_z, B.selection_pairs(scores, demes, last_kick, prog), rng)
                self._wrap(z)
                self._log(f"selection prog {prog:.3f} step {k}: median best {np.median(best):.4f}")
            if kicks_on:
                fire_a = B.deme_a_fires(state_a, float(best[demes[0]].min()), prog)
                fire_b = B.deme_b_fires(state_b, prog)
                for deme, fire in zip(demes, (fire_a, fire_b)):
                    if fire:
                        self._kick(deme, n_kick, z, m, v, best, last_kick, prog, k)
            due = [p for p in commit_checks if prog >= p]
            if due:
                commit_checks = [p for p in commit_checks if p not in due]
                rows = commit_rows(best, self._to_z(best_z), self.commit_rows_x, B.LINEAGE_MIN_U)
                self._log(f"commit check prog {prog:.3f} step {k}: rows {rows} best "
                          f"{np.round(best[rows], 4).tolist() if rows else 'none locked'}")
                if rows:
                    self.stats["precommit_steps"] = k
                    return self._fused_loop(best_z[rows].copy(), best[rows].copy(), best_z[rows].copy())
            if k % B.LOG_EVERY == 0:
                self._log(f"step {k} prog {prog:.3f} best {best.min():.4f} lr {lr:.4f} "
                          f"best feasible {self.best_feasible:.4f}")
        self.stats["precommit_steps"] = k
        self._log(f"done: {k} main steps (no commit), best feasible {self.best_feasible:.4f}")

    # -- post-commit fused loop ----------------------------------------------
    def _fused_loop(self, z, best, best_z):
        obj, R, K = self.obj, self.commit_rows_x, self.k_steps
        if self.fused is None:
            self._build_kernels(obj.value_function_aux(unbounded=True))
        n_live = len(z)
        state = pad_rows(init_state(z, best, best_z), R)
        live, clone = np.arange(R) < n_live, np.zeros(R, dtype=bool)
        t, forked, est, steps = 1, False, None, 0
        max_time = getattr(obj, "_max_time", None)
        max_evals = getattr(obj, "_max_evals", None)
        while not obj.budget_exceeded:
            if est is not None and obj.time_left is not None and obj.time_left < DEADLINE_SAFETY * est + DEADLINE_MARGIN_S:
                self._log(f"internal deadline: {obj.time_left:.2f}s left, dispatch ~{est:.2f}s")
                break
            if max_evals is not None and obj.eval_count + self.stats["fused_evals"] >= max_evals:
                break
            prog = obj.budget_progress_fraction
            if not forked and prog >= SOLO_PROG:
                state = tuple(np.concatenate([a, a]) for a in state)
                live, clone, forked = np.r_[live, live], np.r_[clone, ~clone], True
                self._log(f"solo prog {prog:.3f} step {steps}: lineages {np.round(state[3][:n_live], 4).tolist()}"
                          f" + {n_live} annealing clones")
            mid = min(prog + 0.5 * (est or 0.0) / max_time, 1.0) if max_time else prog
            lr = np.where(clone, self.tail_lr(mid), self.main_lr(mid)) * live
            before = np.array(state[3])
            t_start = time.perf_counter()
            state = tuple(np.asarray(a) for a in self.fused(state, lr, *bias_corrections(t, K)))
            t, steps = t + K, steps + K
            self.stats["fused_evals"] += K * int(live.sum())
            self.stats["fused_dispatches"] += 1
            state = self._after_dispatch(state, before, live)
            dt = time.perf_counter() - t_start
            self.stats["fused_seconds"] += dt
            est = dt if est is None else max(dt, 0.5 * (est + dt))
            if steps % B.LOG_EVERY < K:
                self._log(f"fused step {steps} prog {prog:.3f} rows {np.round(state[3][live], 4).tolist()} "
                          f"lr {lr.max():.4f} best feasible {self.best_feasible:.4f}")
        self.stats["fused_steps"] = steps
        self._log(f"done: {self.stats['precommit_steps']} pre-commit + {steps} fused steps, best feasible "
                  f"{self.best_feasible:.4f}, rows {np.round(state[3][live], 4).tolist()}")

    def _after_dispatch(self, state, before, live):
        z, m, v, best, best_z, dead = state
        imp = live & (best < before) & (best < MERIT_OFFSET)
        if imp.any():
            zz = self._to_z(best_z)  # Objective z (identity without the chart)
            loss, aux = self.value_batch(jnp.asarray(zz))
            loss = np.asarray(loss, dtype=np.float64)
            feas = np.asarray(aux["is_feasible"]).astype(bool)
            idx = np.flatnonzero(imp & feas & np.isfinite(loss))
            self.stats["recheck_rejects"] += int(imp.sum()) - len(idx)
            if len(idx):
                self.obj.log_evaluation(params=jnp.asarray(zz[idx]), loss=jnp.asarray(loss[idx]),
                                        aux=jax.tree_util.tree_map(lambda a: jnp.asarray(a)[idx], aux))
                self._track(loss[idx], feas[idx])
                self.stats["logged_rows"] += len(idx)
        broken = np.flatnonzero(dead & live)
        if len(broken):
            z = z.copy()
            for c in broken:  # S2fT _rescue
                z[c] = (best_z[c] + B.RESCUE_NOISE * self.rng.standard_normal(self.n) if np.isfinite(best[c])
                        else self._uniform_z(1)[0])
            self._wrap(z)
            self.stats["rescues"] += len(broken)
        return z, m, v, best, best_z, np.zeros_like(dead)
