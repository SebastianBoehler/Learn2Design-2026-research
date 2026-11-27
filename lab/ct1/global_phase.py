"""CT1 arm `global`: broad exploration first, with the HX1 winner's racing, then hand over to S2fTX.

Until `global_frac` of the budget, the frozen HX1 module steered-r14 (10-frequency racing; sha256 STEERED_SHA) runs its
own search(ctx) on the whole lib-v4 library outside the target's C4 orbit plus FRESH resonant uniform starts. Its ctx
is HX1's Context (lab/hx1/context.py, unchanged) with two adapters:
  * full-fidelity rows go through the run's own Objective (logged, so the run is scored exactly like every other arm);
  * the clock is the Objective's clock and ends the phase at global_frac * budget (BudgetExhausted, as in HX1).
The 10-point grid is HX1's unscored second engine (make_grad_eval on n_frequencies=10), compiled inside the clock.
At the phase end the 16 best distinct points (RMS u-distance >= 0.05) of the racing's full-fidelity rows become the
S2fTX chains, and the main loop continues from there with the CT1 commit checks.
"""
import hashlib
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(os.environ.get("CT1_HX1_DIR", HERE.parent / "hx1"))))
from context import BudgetExhausted, Context, TUNING_SAT  # noqa: E402

from policy import LINEAGE_MIN_U, distinct_locked, sigmoid  # noqa: E402

STEERED_SHA = "1abced0f"  # prefix of the frozen module's sha256 (HX1 follow-up protocol)
N_CHAINS = 16


class PhaseClock:
    """Duck-types hx1 Clock on the Objective's clock; the phase ends at end_s (objective seconds)."""

    def __init__(self, obj, end_s):
        self.obj, self.budget = obj, float(end_s)
        self.best, self.best_z, self.trace, self.evals, self.first_eval_s = np.inf, None, [], 0, None

    def elapsed(self):
        return float(self.obj.time_elapsed)

    def out(self):
        return self.elapsed() >= self.budget or bool(self.obj.budget_exceeded)

    def see(self, merits, z):
        t = round(self.elapsed(), 2)
        self.first_eval_s = t if self.first_eval_s is None else self.first_eval_s
        self.evals += len(merits)
        ok = np.where(merits < 1000.0, merits, np.inf)
        j = int(np.argmin(ok))
        if ok[j] < self.best:
            self.best, self.best_z = float(ok[j]), np.array(z[j], dtype=np.float64)
            self.trace.append((t, self.best, self.evals))


class Tracker:
    """Best point per row index of every full-fidelity call with the racing's final pool size (64 rows), plus a
    top-256 buffer over all full-fidelity rows as a fallback."""

    def __init__(self, n_track=64, buf=256):
        self.n_track, self.buf = n_track, buf
        self.idx_m, self.idx_z = None, None
        self.top_m, self.top_z = np.zeros(0), None

    def see_call(self, Z, merits):
        Z, merits = np.asarray(Z, float), np.asarray(merits, float)
        if len(Z) == self.n_track:
            if self.idx_m is None:
                self.idx_m, self.idx_z = np.full(len(Z), np.inf), Z.copy()
            b = merits < self.idx_m
            self.idx_m[b], self.idx_z[b] = merits[b], Z[b]
        m = np.concatenate([self.top_m, merits])
        z = Z.copy() if self.top_z is None else np.vstack([self.top_z, Z])
        keep = np.argsort(m, kind="stable")[:self.buf]
        self.top_m, self.top_z = m[keep], z[keep]

    def pick(self, k=N_CHAINS, min_u=LINEAGE_MIN_U):
        """k rows: distinct by min_u in merit order, then the next best to fill."""
        if self.idx_m is not None:
            m, z = self.idx_m, self.idx_z
        else:
            m, z = self.top_m, self.top_z
        if z is None or not len(m):
            return None, None, dict(source="none")
        order = np.argsort(m, kind="stable")
        u = sigmoid(z)
        keep = []
        for i in order:
            if len(keep) == k:
                break
            if all(np.sqrt(np.mean((u[i] - u[j]) ** 2)) >= min_u for j in keep):
                keep.append(int(i))
        n_distinct = len(keep)
        keep += [int(i) for i in order if int(i) not in keep][:k - len(keep)]
        info = dict(source="per-index" if self.idx_m is not None else "top-buffer", n_distinct=n_distinct,
                    locked_lineages=len(distinct_locked(m, z, len(m), min_u)))
        return z[keep], m[keep], info


class RaceContext(Context):
    """HX1 Context whose transplant_all also yields the fresh starts, and whose eval_z feeds the tracker."""

    def __init__(self, *a, fresh_x=None, tracker=None, **k):
        super().__init__(*a, **k)
        self.fresh_x, self.tracker = fresh_x, tracker

    def transplant_all(self):
        lib = super().transplant_all()
        return lib if self.fresh_x is None or not len(self.fresh_x) else np.vstack([lib, self.fresh_x])

    def eval_z(self, Z):
        merits, grads = super().eval_z(Z)
        self.tracker.see_call(np.where(np.isfinite(Z), np.clip(Z, -40.0, 40.0), 0.0), merits)
        return merits, grads


def fresh_starts(n, lb, ub, tuning_mask, seed):
    """PF1-style resonant starts: uniform in the box, every tuning at +-360 * (1 - 2 TUNING_SAT)."""
    rng = np.random.default_rng([20261127, int(seed)])
    X = lb + (ub - lb) * rng.random((n, len(lb)))
    s = np.where(rng.random((n, int(tuning_mask.sum()))) < 0.5, -1.0, 1.0)
    X[:, tuning_mask] = s * 360.0 * (1.0 - 2.0 * TUNING_SAT)
    return X


def load_steered(path):
    import importlib.util
    code = Path(path).read_bytes()
    sha = hashlib.sha256(code).hexdigest()
    if not sha.startswith(STEERED_SHA):
        raise RuntimeError(f"steered module hash {sha[:12]} != frozen {STEERED_SHA}")
    spec = importlib.util.spec_from_file_location("steered_r14", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, sha


def run_global(alg, library, orbit):
    """Run the racing phase on alg's Objective; returns (16 chain points z, their merits, info)."""
    import differometor_fast as dff
    import jax.numpy as jnp
    import s2ft_base as B
    from kl_sweep import role
    from skeleton_moves import kind, make_grad_eval
    obj, seed = alg.obj, int(alg.topology_seed)
    mod, sha = load_steered(alg.steered_path)
    chunk = alg.race_chunk or alg.cs
    lib = [e for e in library if e["topology"] not in orbit]
    end_s = float(alg.global_frac) * float(obj._max_time)

    def vg(z):
        loss, grad, aux = obj.vmap_value_and_grad_aux(jnp.asarray(z))
        loss, feas = np.asarray(loss, np.float64), np.asarray(aux["is_feasible"]).astype(bool)
        alg._track(loss, feas)
        return B.merit(loss, feas, np.asarray(aux["penalty"], np.float64)), np.asarray(grad, np.float64)

    def lowfi(nfreq):
        o = dff.make_fast_objective(seed, kind="root", max_time=1e9, allow_unverified=True,
                                    problem_kwargs=dict(n_frequencies=nfreq))
        return make_grad_eval(o._problem, np.asarray(o.bounds, dtype=np.float64), chunk)

    keys, lb, ub = alg.keys, alg.lb, alg.ub
    target = str(obj.problem_spec["params"]["topology"])
    kinds = [kind(k) for k in keys]
    tmask = np.array([k == "tuning" for k in kinds])
    fx = fresh_starts(alg.fresh_starts, lb, ub, tmask, seed) if alg.fresh_starts else None
    clock, tracker = PhaseClock(obj, end_s), Tracker()
    ctx = RaceContext(vg, chunk, clock, keys, kinds, [role(k, target) for k in keys], lb, ub, target, lib,
                      B.transplant, seed, lowfi, None, fresh_x=fx, tracker=tracker)
    status = "ended"
    try:
        mod.search(ctx)
        status = "returned_early"
    except BudgetExhausted:
        pass
    z, m, pick = tracker.pick()
    if z is None:  # nothing at full fidelity: S2fTX's own initialisation
        status += "+fallback-audition"
        from s2ftx import S2fTX
        z, m = S2fTX._initialize_chains_x(alg, library, orbit)
    info = dict(status=status, steered_sha256=sha, chunk=chunk, end_s=end_s, library_n=len(lib),
                fresh=0 if fx is None else len(fx), evals=clock.evals, lowfi_evals=ctx.lowfi_evals,
                best=None if not np.isfinite(clock.best) else clock.best, trace=clock.trace,
                handoff_t=float(obj.time_elapsed), handoff_merits=np.asarray(m, float).tolist(), **pick)
    alg._log(f"ct1 global phase {status}: evals {clock.evals}, lowfi {ctx.lowfi_evals}, best {info['best']}, "
             f"handoff {np.round(np.sort(m)[:4], 4).tolist()} distinct {pick.get('n_distinct')}")
    return np.asarray(z, np.float64), np.asarray(m, np.float64), info
