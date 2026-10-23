"""Deflation / basin flooding for the pre-commit main loop (Z5, Oct 23; research only).

S2fTX's pre-commit loop (s2ftx.S2fTX._main_loop, chart off, no kicks because the library is empty)
with three additions:

* Stagnation: chain c stagnates when its official best merit has not improved by IMPROVE_TOL for
  `patience` of the budget (progress units) and for at least `min_steps` main steps. Its best point
  enters the basin archive (merged with an archived basin within `sigma` RMS u-distance; the better
  point is kept) and becomes a bump centre.
  The chain restarts from a fresh sampler start (physics unless --start-sampler structure) with zeroed
  Adam moments and best = inf.
* Steering: the optimizer's gradient gets + grad_z of sum_c h exp(-d_c^2 / (2 sigma^2)), d_c = RMS
  distance of u = sigmoid(z) to centre c. Merits, bests, the archive and every logged value stay the
  official objective (the bump never enters a merit or a logged loss).
* Commit: commit rows are chosen from the union of the archive and the chains' bests (s2ft_base
  commit_rows, distinct lineages), so the fused refinement (commit, solo, annealing) works on the best
  archive entries, a self-built donor library.
"""
from __future__ import annotations

import numpy as np

import s2ft_base as B
from s2ft_base import MERIT_OFFSET, commit_rows, sigmoid

DEFLATE_SIGMA = 0.03
DEFLATE_HEIGHT = 1.0
DEFLATE_PATIENCE = 0.03
DEFLATE_MIN_STEPS = 50  # and at least this many steps without gain (CPU / slow-step guard)


def bump_grad(z, centres, sigma: float, height: float) -> np.ndarray:
    """d/dz of sum_c height * exp(-mean((u - c)^2) / (2 sigma^2)), u = sigmoid(z); rows of z."""
    if len(centres) == 0:
        return np.zeros_like(z)
    u = sigmoid(z)
    n = z.shape[1]
    diff = u[:, None, :] - np.asarray(centres)[None, :, :]  # rows x centres x n
    p = height * np.exp(-np.mean(diff * diff, axis=2) / (2.0 * sigma * sigma))  # rows x centres
    du = -np.einsum("rc,rcn->rn", p, diff) / (n * sigma * sigma)
    return du * u * (1.0 - u)


def bump_value(z, centres, sigma: float, height: float) -> np.ndarray:
    if len(centres) == 0:
        return np.zeros(len(z))
    diff = sigmoid(z)[:, None, :] - np.asarray(centres)[None, :, :]
    return height * np.exp(-np.mean(diff * diff, axis=2) / (2.0 * sigma * sigma)).sum(axis=1)


class Archive:
    """Distinct basins: (merit, z) with pairwise RMS u-distance >= sigma (merge keeps the better)."""

    def __init__(self, sigma: float):
        self.sigma, self.merit, self.z, self.u = sigma, [], [], []

    def add(self, merit: float, z) -> bool:
        u = sigmoid(z)
        for j, uj in enumerate(self.u):
            if np.sqrt(np.mean((u - uj) ** 2)) < self.sigma:
                if merit < self.merit[j]:
                    self.merit[j], self.z[j], self.u[j] = float(merit), np.array(z), u
                return False
        self.merit.append(float(merit)); self.z.append(np.array(z)); self.u.append(u)
        return True

    def __len__(self):
        return len(self.merit)


def deflate_main_loop(alg, z, audition_merits):
    """alg: a ZeroShot instance (chart off). Mirrors S2fTX._main_loop; see the module docstring."""
    obj, rng = alg.obj, alg.rng
    sigma, height, patience = alg.deflate_sigma, alg.deflate_height, alg.deflate_patience
    min_steps = alg.deflate_min_steps
    z = np.array(z, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    last_imp, last_imp_k = np.zeros(len(z)), np.zeros(len(z), dtype=int)
    t_chain = np.zeros(len(z), dtype=int)  # per-chain Adam clocks (restarts reset them)
    last_kick = np.full(len(z), -1e9)
    demes = [np.arange(B.DEME_SIZE), np.arange(B.DEME_SIZE, 2 * B.DEME_SIZE)]
    archive, centres = Archive(sigma), []
    st = alg.stats
    st.update(deflate_restarts=0, deflate_bumps=0)
    selections, history, k, checks = list(B.SELECTION_POINTS), [], 0, list(alg.commit_checks)
    while not obj.budget_exceeded:
        k += 1
        loss, merits, grads = alg._grad_eval(z)
        if k == 1:
            alg._log(f"main start (deflate): merit min {merits.min():.4f} median {np.median(merits):.4f}, "
                     f"feasible {int(np.sum(merits < MERIT_OFFSET))}/{len(z)}")
        improved = merits < best - B.IMPROVE_TOL
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        prog = obj.budget_progress_fraction
        last_imp[improved], last_imp_k[improved] = prog, k
        g = B.sanitize_grad(grads) + bump_grad(z, centres, sigma, height)
        t_chain += 1
        m = B.ADAM_B1 * m + (1.0 - B.ADAM_B1) * g
        v = B.ADAM_B2 * v + (1.0 - B.ADAM_B2) * g * g
        step = (m / (1.0 - B.ADAM_B1 ** t_chain[:, None])) / (np.sqrt(v / (1.0 - B.ADAM_B2 ** t_chain[:, None])) + B.ADAM_EPS)
        if k % B.HISTORY_EVERY == 0:
            history.append((prog, best.copy()))
        lr = alg.main_lr(prog)
        z = z - lr * step
        alg._rescue(z, loss, best, best_z)
        for c in np.flatnonzero((prog - last_imp >= patience) & (k - last_imp_k >= min_steps)):
            if np.isfinite(best[c]):
                if best[c] < MERIT_OFFSET:
                    archive.add(best[c], best_z[c])
                uc = sigmoid(best_z[c])
                if all(np.sqrt(np.mean((uc - q) ** 2)) >= sigma for q in centres):
                    centres.append(uc); st["deflate_bumps"] += 1
            z[c] = alg._restart_z()
            m[c], v[c], t_chain[c], best[c], last_imp[c], last_imp_k[c] = 0.0, 0.0, 0, np.inf, prog, k
            st["deflate_restarts"] += 1
        due = [p for p in selections if prog >= p]
        if due:
            selections = [p for p in selections if p not in due]
            scores = B.extrapolated_scores(history, best, prog)
            m, v = B.apply_selection(z, best_z, B.selection_pairs(scores, demes, last_kick, prog), rng)
            alg._log(f"selection prog {prog:.3f} step {k}: median best {np.median(best):.4f}")
        due = [p for p in checks if prog >= p]
        if due:
            checks = [p for p in checks if p not in due]
            cand_b = np.concatenate([best, np.asarray(archive.merit, float)])
            cand_z = np.concatenate([best_z, np.asarray(archive.z).reshape(-1, z.shape[1])])
            rows = commit_rows(cand_b, cand_z, alg.commit_rows_x, B.LINEAGE_MIN_U)
            alg._log(f"commit check prog {prog:.3f} step {k}: archive {len(archive)} basins, bumps {len(centres)}, "
                     f"rows {rows} best {np.round(cand_b[rows], 4).tolist() if rows else 'none locked'}")
            if rows:
                _finish_stats(st, archive, centres, best, k)
                return alg._fused_loop(cand_z[rows].copy(), cand_b[rows].copy(), cand_z[rows].copy())
        if k % B.LOG_EVERY == 0:
            alg._log(f"step {k} prog {prog:.3f} best {best.min():.4f} archive {len(archive)} "
                     f"bumps {len(centres)} best feasible {alg.best_feasible:.4f}")
    _finish_stats(st, archive, centres, best, k)
    alg._log(f"done: {k} main steps (no commit), archive {len(archive)}, best feasible {alg.best_feasible:.4f}")


def _finish_stats(st, archive, centres, best, k):
    st.update(precommit_steps=k, deflate_basins=len(archive), deflate_centres=len(centres),
              deflate_archive_best=float(min(archive.merit)) if len(archive) else None,
              deflate_archive_locked=int(sum(mm < 0 for mm in archive.merit)))
