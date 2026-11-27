"""CT1 algorithm: S2fTX with a pluggable commit policy, a basin census, and (policy `global`) a broad racing phase.

`_main_loop` is S2fTX's pre-commit loop (fused2/s2ftx.py, a712e53e package) with two additions that do not touch the
RNG or the optimisation state: the commit decision goes through policy.should_commit, and every ARCHIVE_EVERY steps
the chains' locked best points enter a LineageArchive. With policy `ctl` the decision is S2fTX's own (commit as soon
as commit_rows is non-empty), which the Leonardo smoke checks bit for bit against S2fTX on an evaluation budget.
Requires the frozen fused2 directory on sys.path.
"""
import numpy as np

import s2ft_base as B
from s2ft_base import MERIT_OFFSET, commit_rows
from s2ftx import COMMIT_RECHECK_GAP, S2fTX

from policy import LineageArchive, lead, should_commit

ARCHIVE_EVERY = 200


def checks_for(policy, global_frac=None):
    if policy == "never":
        return ()
    if policy == "global":
        g = float(global_frac)
        return (g,) + tuple(p for p in B.COMMIT_CHECKS if p > g + COMMIT_RECHECK_GAP)
    return tuple(B.COMMIT_CHECKS)


class CT1(S2fTX):
    algorithm_str = "s2ftx_ct1"

    def __init__(self, policy="ctl", threshold=None, margin=None, global_frac=None, topology_seed=None,
                 steered_path=None, fresh_starts=256, **kw):
        super().__init__(**kw)
        if kw.get("commit_start") is not None:
            raise ValueError("CT1 sets its own commit checks")
        self.policy, self.threshold, self.margin = policy, threshold, margin
        self.global_frac, self.topology_seed = global_frac, topology_seed
        self.steered_path, self.fresh_starts = steered_path, int(fresh_starts)
        self.commit_checks = checks_for(policy, global_frac)
        self.start_prog = 0.0
        self.archive = LineageArchive()
        self.ct1 = dict(policy=policy, threshold=threshold, margin=margin, global_frac=global_frac,
                        checks=[], commit=None, global_phase=None)

    # -- warmup: the racing phase evaluates 64 rows per logged call --------------------------------------------------
    def _warmup(self):
        super()._warmup()
        self.race_chunk = None
        if self.policy == "global":
            for c in (64, 32, self.cs):
                try:
                    self.obj.warmup_vmap_value_and_grad_aux(batch_size=c)
                except Exception:
                    continue
                self.race_chunk = c
                break

    def _initialize_chains_x(self, library, orbit):
        if self.policy != "global":
            return super()._initialize_chains_x(library, orbit)
        from global_phase import run_global
        z, merits, info = run_global(self, library, orbit)
        self.ct1["global_phase"] = info
        self.start_prog = float(self.obj.budget_progress_fraction)
        return z, merits

    # -- commit decision -----------------------------------------------------------------------------------------------
    def _decide(self, best, best_z, prog, final):
        zz = self._to_z(best_z)
        rows = commit_rows(best, zz, self.commit_rows_x, B.LINEAGE_MIN_U)
        lv = lead(best, zz)
        self.archive.update(best, zz)
        commit = should_commit(self.policy, rows, best, lv, final, self.threshold, self.margin)
        rec = dict(prog=round(float(prog), 4), t=round(float(self.obj.time_elapsed), 1),
                   best=None if not rows else float(best[rows[0]]), lead=lv, rows=len(rows), final=final,
                   locked_now=len(commit_rows(best, zz, len(best), B.LINEAGE_MIN_U)),
                   archive=self.archive.summary(), commit=commit)
        self.ct1["checks"].append(rec)
        if commit:
            self.ct1["commit"] = rec
        self._log(f"ct1 check prog {prog:.3f}: policy {self.policy} best {rec['best']} lead {lv} rows {len(rows)} "
                  f"archive {len(self.archive)} final {final} -> {'commit' if commit else 'explore'}")
        return rows if commit else []

    # -- pre-commit main loop (S2fTX's, plus the decision hook and the census) ----------------------------------------
    def _main_loop(self, z, audition_merits):
        obj, rng = self.obj, self.rng
        z = np.array(z, dtype=np.float64)
        m, v = np.zeros_like(z), np.zeros_like(z)
        best, best_z = np.full(len(z), np.inf), z.copy()
        last_kick = np.full(len(z), -1e9)
        demes = [np.arange(B.DEME_SIZE), np.arange(B.DEME_SIZE, 2 * B.DEME_SIZE)]
        n_kick = int(round(B.KICK_FRACTION * B.DEME_SIZE))
        kicks_on = len(self.kick_pool) > 0
        pending_b = [p for p in B.DEME_B_SCHEDULE if p > self.start_prog]  # all of it unless `global`
        state_a, state_b = dict(best=np.inf, last_improve=self.start_prog), dict(pending=pending_b)
        selections, history, k, commit_checks = list(B.SELECTION_POINTS), [], 0, list(self.commit_checks)
        last_check = max(self.commit_checks) if self.commit_checks else None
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
            if k % ARCHIVE_EVERY == 0:
                self.archive.update(best, self._to_z(best_z))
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
                rows = self._decide(best, best_z, prog, last_check in due)
                self._log(f"commit check prog {prog:.3f} step {k}: rows {rows} best "
                          f"{np.round(best[rows], 4).tolist() if rows else 'none locked'}")
                if rows:
                    self.stats["precommit_steps"] = k
                    return self._fused_loop(best_z[rows].copy(), best[rows].copy(), best_z[rows].copy())
            if k % B.LOG_EVERY == 0:
                self._log(f"step {k} prog {prog:.3f} best {best.min():.4f} lr {lr:.4f} "
                          f"best feasible {self.best_feasible:.4f}")
        self.stats["precommit_steps"] = k
        self.archive.update(best, self._to_z(best_z))
        self.ct1["end_archive"] = self.archive.summary()
        self._log(f"done: {k} main steps (no commit), best feasible {self.best_feasible:.4f}")
