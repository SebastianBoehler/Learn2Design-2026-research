"""GX1 algorithm: CT1 (lab/ct1/algo.py, unchanged) with three optional changes, none of which touch CT1's files.

* draw: replicate seed. Draw 1 = official seeding (S2fTX RNG = optimizer seed, racing/fresh starts = topology seed).
  Draw d > 1 derives both seeds with pe.draw_seed, so replicates differ in their initial draws, not only in GPU noise.
* pe_lambda (PE): at the racing hand-over the 64 tracked candidates are re-evaluated once at full fidelity (one logged
  call inside the budget) and the 16 chains are picked by merit + lam * (components at >= 0.9 x hard limit); at every
  commit check the committed rows are ordered the same way (re-evaluated best points). WHEN to commit is unchanged
  (policy on merit); only WHICH rows go on. lam = 0 reproduces CT1.
* split (SPLIT): two global40 searches in one run. Half A runs in window [0, B/2) of the Objective clock, half B in
  [end of A, B) with draw_seed(.., half=1) seeds. Each half is the full CT1 global schedule relative to its window
  (racing to 0.40 of the window, commit checks, fused refinement to the window end). Warmed kernels and the
  10-frequency engine compiled in half A are reused in half B; the score is the run's best feasible loss, so the
  better half wins automatically.
"""
import contextlib

import numpy as np

import global_phase as GP
from algo import CT1
import s2ft_base as B

import gx1_pe as PE
from gx1_clock import WindowView


class GX1(CT1):
    algorithm_str = "s2ftx_ct1_gx1"

    def __init__(self, draw=1, pe_lambda=None, split=False, **kw):
        super().__init__(**kw)
        if (pe_lambda is not None or split) and self.policy != "global":
            raise ValueError("PE and SPLIT need policy global")
        self.draw, self.pe_lambda, self.split = int(draw), pe_lambda, bool(split)
        self.half, self._lowfi_cache = 0, {}
        self.gx1 = dict(draw=self.draw, pe_lambda=pe_lambda, split=self.split, near_frac=PE.NEAR_FRAC,
                        handover=[], checks=[], halves=[])
        self.ct1["gx1"] = self.gx1

    # -- seeds ---------------------------------------------------------------------------------------------------
    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        seed = PE.draw_seed(0 if random_seed is None else random_seed, self.draw, 0)
        self.gx1["optimizer_seed_used"] = seed
        return super().optimize(objective, init_params=init_params, random_seed=seed, **kwargs)

    def _race_seed(self):
        return PE.draw_seed(self.topology_seed, self.draw, self.half)

    # -- power term ----------------------------------------------------------------------------------------------
    def _near_counts(self, Z):
        """Components near the hard limit for rows Z (objective chart), from logged full-fidelity calls."""
        import jax.numpy as jnp
        Z = np.asarray(Z, np.float64)
        c = self.race_chunk or self.cs
        thr = (getattr(self.obj, "power_thresholds", None) or {}).get("hard", PE.HARD_DEFAULT)
        out = []
        for i in range(0, len(Z), c):
            part = Z[i:i + c]
            pad = c - len(part)
            zz = np.concatenate([part, np.repeat(part[-1:], pad, axis=0)]) if pad else part
            loss, _, aux = self.obj.vmap_value_and_grad_aux(jnp.asarray(zz))
            self._track(np.asarray(loss, np.float64), np.asarray(aux["is_feasible"]).astype(bool))
            out.append(PE.near_limit_counts(aux["power_values"]["hard"], c, thr)[:len(part)])
        return np.concatenate(out) if out else np.zeros(0, int)

    # -- racing phase with draw seeds, PE pick and the shared low-fi engine ---------------------------------------
    @contextlib.contextmanager
    def _patched_phase(self):
        alg, seed = self, self._race_seed()
        orig = (GP.fresh_starts, GP.RaceContext, GP.Tracker)

        def fresh(n, lb, ub, tmask, _seed):
            return orig[0](n, lb, ub, tmask, seed)

        class Ctx(orig[1]):
            def __init__(self, *a, **k):
                a = list(a)
                a[11] = seed  # Context(..., transplant, seed, lowfi_factory, prepared)
                super().__init__(*a, **k)
                self.lowfi_cache = alg._lowfi_cache  # compiled once per run (SPLIT reuses it in half B)

        class Track(orig[2]):
            def pick(self, k=GP.N_CHAINS, min_u=GP.LINEAGE_MIN_U):
                if alg.pe_lambda is None:
                    return super().pick(k, min_u)
                m, z = (self.idx_m, self.idx_z) if self.idx_m is not None else (self.top_m, self.top_z)
                if z is None or not len(m):
                    return None, None, dict(source="none")
                term = alg._near_counts(z)
                keep, n_distinct = PE.pe_pick(m, term, z, alg.pe_lambda, k, min_u)
                keep0, _ = PE.pe_pick(m, term, z, 0.0, k, min_u)
                alg.gx1["handover"].append(dict(half=alg.half, n=len(m), term=term.tolist(),
                                                merits=np.asarray(m, float).tolist(), pick=keep, pick_merit=keep0,
                                                overlap=PE.overlap(keep, keep0)))
                alg._log(f"gx1 PE hand-over: lam {alg.pe_lambda} near-limit counts "
                         f"{np.bincount(term).tolist()} overlap with merit pick {PE.overlap(keep, keep0)}/{k}")
                info = dict(source="per-index" if self.idx_m is not None else "top-buffer", n_distinct=n_distinct,
                            pe=True)
                return z[keep], m[keep], info

        GP.fresh_starts, GP.RaceContext, GP.Tracker = fresh, Ctx, Track
        try:
            yield
        finally:
            GP.fresh_starts, GP.RaceContext, GP.Tracker = orig

    def _initialize_chains_x(self, library, orbit):
        if self.policy != "global":
            return super()._initialize_chains_x(library, orbit)
        self._lib_orbit = (library, orbit)
        if self.split and not isinstance(self.obj, WindowView):
            self.obj = WindowView(self.obj, 0.0, 0.5 * float(self.obj._max_time))
        with self._patched_phase():
            return super()._initialize_chains_x(library, orbit)

    # -- commit rows in PE order -----------------------------------------------------------------------------------
    def _decide(self, best, best_z, prog, final):
        rows = super()._decide(best, best_z, prog, final)
        if self.pe_lambda is None or not rows:
            return rows
        zz = self._to_z(best_z)
        cand = np.flatnonzero(np.isfinite(best) & (best < 0.0))
        term = np.zeros(len(best), int)
        term[cand] = self._near_counts(zz[cand])
        pe_rows = PE.pe_rows(best, term, zz, self.pe_lambda, self.commit_rows_x, B.LINEAGE_MIN_U)
        self.gx1["checks"].append(dict(half=self.half, prog=round(float(prog), 4), rows_merit=rows, rows_pe=pe_rows,
                                       term=term[cand].tolist(), cand=cand.tolist()))
        self._log(f"gx1 PE commit rows {pe_rows} (merit order {rows}), near-limit counts {term[cand].tolist()}")
        return pe_rows or rows

    # -- SPLIT: second half --------------------------------------------------------------------------------------------
    def _main_loop(self, z, audition_merits):
        out = super()._main_loop(z, audition_merits)
        if not self.split or self.half == 1:
            return out
        base = self.obj._obj
        self._close_half()
        t0, total = float(base.time_elapsed), float(base._max_time)
        if base.budget_exceeded or total - t0 <= 0:
            return out
        self.half = 1
        self.obj.open(t0, total - t0)
        self.rng = np.random.default_rng(PE.draw_seed(self.gx1["optimizer_seed_used"], self.draw, 1))
        self.archive, self.start_prog = type(self.archive)(), 0.0
        self.ct1.update(checks=[], commit=None, global_phase=None)
        self._log(f"gx1 split: half B opens at objective t {t0:.1f}s for {total - t0:.1f}s, best feasible "
                  f"{self.best_feasible:.4f}")
        z0, m0 = self._initialize_chains_x(*self._lib_orbit)
        out = super()._main_loop(z0, m0)
        self._close_half()
        return out

    def _close_half(self):
        v = self.obj
        self.gx1["halves"].append(dict(half=self.half, t0=v.t0, length=v.length,
                                       end_t=float(v._obj.time_elapsed), best_feasible=float(self.best_feasible),
                                       checks=list(self.ct1["checks"]), commit=self.ct1["commit"],
                                       global_phase=self.ct1["global_phase"], fused_steps=self.stats.get("fused_steps"),
                                       race_seed=self._race_seed()))

