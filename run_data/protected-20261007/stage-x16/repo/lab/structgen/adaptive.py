"""MAL5: adaptive-breadth audition (anchored edits after MAL4's).

Measured on 98 MAL-family fresh runs: when the audition finds any candidate with burst
merit < 0.35 the run ends deep (22/22, final mean −0.24); otherwise only 30 % do (mean
+0.11). So on a miss the audition keeps searching: further batches of fresh candidates
(the near donors MAL3 dropped, then corpus designs ranked 65+ by initial merit) get a
short three-rung audition each, until a candidate reaches `ma5_hit` or the audition has
used `ma5_seconds` of charged time. Topologies with an early hit behave exactly as MAL4.
"""
from lab.submission_clean.variants import _replace

from .variants import mal4_edits

RUNGS_METHOD = '''    def _ma5_rungs(self, obj, Z, cs, clock0):
        """Short successive-halving audition of one extra batch; returns (best_m, best_z)."""
        Z = np.array(Z, dtype=np.float64)
        m1, m2 = np.zeros_like(Z), np.zeros_like(Z)
        best_m = np.full(len(Z), np.inf)
        best_z = Z.copy()
        alive = np.arange(len(Z))
        total = sum(steps for _, steps in self.ma5_rungs)
        step = 0
        for r, (keep, steps) in enumerate(self.ma5_rungs):
            if r:
                alive = alive[np.argsort(best_m[alive], kind="stable")[:keep]]
            for _ in range(steps):
                if obj.budget_exceeded or float(obj.time_elapsed) - clock0 > self.ma5_seconds:
                    return best_m, best_z
                losses, g, feas, pen = self._chunked_vg_aux(obj, jnp.asarray(Z[alive]), cs)
                merit = np.where(np.asarray(feas), np.asarray(losses), 1000.0 + np.asarray(pen))
                merit = np.where(np.isfinite(merit), merit, np.inf)
                f_ok = np.asarray(feas) & np.isfinite(np.asarray(losses))
                if np.any(f_ok):
                    self.best_feasible_loss_algo = min(self.best_feasible_loss_algo,
                                                       float(np.min(np.asarray(losses)[f_ok])))
                better = merit < best_m[alive]
                best_m[alive[better]] = merit[better]
                best_z[alive[better]] = Z[alive[better]]
                g = np.asarray(g, dtype=np.float64)
                g = np.where(np.isfinite(g), g, 0.0)
                g = g * np.minimum(1.0, self.grad_clip / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
                step += 1
                m1[alive] = self.b1 * m1[alive] + (1 - self.b1) * g
                m2[alive] = self.b2 * m2[alive] + (1 - self.b2) * g * g
                rate = self.lr * (self.lr_final_frac + (1 - self.lr_final_frac) * (1 - step / total))
                Z[alive] = Z[alive] - rate * (m1[alive] / (1 - self.b1 ** step)) / (
                    np.sqrt(m2[alive] / (1 - self.b2 ** step)) + self.eps)
        return best_m, best_z

'''

EXTRA_BLOCK = '''        extra_batches = 0
        if completed and self.ma5_seconds > 0:
            dim = Z.shape[1]
            rest_near = (np.array(to_unbounded(starts_all[self.ma_near:]), dtype=np.float64)
                         if len(starts_all) > self.ma_near else np.zeros((0, dim)))
            rest_corpus = corpus_rest if corpus_rest is not None else np.zeros((0, dim))
            cand = np.concatenate([rest_near, rest_corpus])
            pos = 0
            while (np.min(best_m) >= self.ma5_hit and pos < len(cand) and not obj.budget_exceeded
                   and float(obj.time_elapsed) - clock0 < self.ma5_seconds):
                Zb = cand[pos: pos + self.ma5_batch]
                pos += len(Zb)
                bm, bz = self._ma5_rungs(obj, Zb, cs, clock0)
                base = len(Z)
                Z = np.concatenate([Z, Zb])
                best_m = np.concatenate([best_m, bm])
                best_z = np.concatenate([best_z, bz])
                is_native = np.concatenate([is_native, np.zeros(len(Zb), dtype=bool)])
                alive = np.concatenate([alive, base + np.argsort(bm, kind="stable")[: self.ma5_keep]])
                extra_batches += 1
'''


def mal5_edits(text, seconds=3600.0, hit=0.35, batch=128):
    text = mal4_edits(text)
    text = _replace(text, '    def _merit_admission(self, obj, key, ws, to_unbounded, X, cs):',
                    RUNGS_METHOD + '    def _merit_admission(self, obj, key, ws, to_unbounded, X, cs):')
    text = _replace(text, '            starts = self._build_starts(obj, key, ws=ws)[: self.ma_near]\n',
                    '            starts_all = self._build_starts(obj, key, ws=ws)\n'
                    '            starts = starts_all[: self.ma_near]\n')
    text = _replace(text, '        n_near = len(Z) - B\n', '        n_near = len(Z) - B\n        corpus_rest = None\n')
    text = _replace(text, '                Z = np.concatenate([Z, Zc[np.argsort(Mc, kind="stable")[: self.ma_corpus_top]]])\n',
                    '                corpus_rest = Zc[np.argsort(Mc, kind="stable")][self.ma_corpus_top:]\n'
                    '                Z = np.concatenate([Z, Zc[np.argsort(Mc, kind="stable")[: self.ma_corpus_top]]])\n')
    text = _replace(text, '        spent = float(obj.time_elapsed) - clock0\n        if not completed:',
                    EXTRA_BLOCK + '        spent = float(obj.time_elapsed) - clock0\n        if not completed:')
    text = _replace(text, 'rungs_done={completed}/{len(self.ma_rungs)} ',
                    'rungs_done={completed}/{len(self.ma_rungs)} extra={extra_batches} ')
    return _replace(text, '        self.ma_rungs = ((512, 20), (96, 30), (32, 40))\n',
                    '        self.ma_rungs = ((512, 20), (96, 30), (32, 40))\n'
                    f'        self.ma5_seconds, self.ma5_hit, self.ma5_batch = {float(seconds)!r}, {float(hit)!r}, {int(batch)}\n'
                    '        self.ma5_rungs, self.ma5_keep = ((512, 15), (48, 30), (16, 40)), 16\n')


def mal5x_edits(text):
    """Diagnostic MAL5X (not a submission): exhaustive audition for 4 h of charged time
    (never stops on a hit) and logs the running best merit after every batch, to measure
    whether a fitting start exists in corpus + library and how much search finds it."""
    text = mal5_edits(text, seconds=14400.0, hit=-1e9)
    return _replace(text, '                extra_batches += 1\n',
                    '                extra_batches += 1\n'
                    '                self.phase_log.append(f"ma5: batch {extra_batches} cand {pos} best {float(np.min(best_m)):.3f} '
                    'at {float(obj.time_elapsed) - clock0:.0f}s")\n')
