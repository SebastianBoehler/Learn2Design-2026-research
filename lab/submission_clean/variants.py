"""Policy variants of the clean N366 build (anchored source edits, applied at build time).

SH/SH2: successive halving over all donors (and corpus designs) replaces N's
initial-loss screen. PT/PTC: protected tournament, which keeps N's ordinary screen
for the first eight chains and fills the rest from charged donor auditions.
"""
def _replace(text, before, after, count=1):
    found = text.count(before)
    if found != count:
        raise ValueError(f'anchor found {found}x, expected {count}x: {before[:70]!r}')
    return text.replace(before, after)


SH_METHOD = '''    def _sh_select(self, obj, key, ws, to_unbounded, B, cs):
        """N-SH: Adam bursts on every transplanted donor, successive halving on the
        best merit reached, the survivors become the chains (replaces the initial-
        loss screen, which ranks basins poorly: rank correlation 0.0-0.45)."""
        t0 = time.perf_counter()
        keep_chains = self.n_chains
        self.n_chains = self.n_transplant  # all donors, no random fill
        try:
            starts = self._build_starts(obj, key, ws=ws)
        finally:
            self.n_chains = keep_chains
        Z = np.array(to_unbounded(starts), dtype=np.float64)  # writable copy
        n_near = len(Z)
        if self.sh_corpus_top > 0:
            # Corpus-wide donors: nearness in topology space does not predict basin
            # quality, so screen the best corpus designs on this topology by value.
            ctx = _public_context(obj)
            order = [j for j in np.argsort(ws.best_losses, kind="stable")
                     if len(ws.topo_list[j]) == len(ctx.topology_string)][: self.sh_corpus_screen]
            extra = []
            for j in order:
                try:
                    extra.append(ws.transplant(ctx, ws.topo_list[j], int(ws.best_entry_idx[j])))
                except Exception:
                    continue
            if extra:
                Zc = np.array(to_unbounded(np.asarray(extra)), dtype=np.float64)
                Mc = self._merit_chunked(obj, jnp.asarray(Zc))
                Z = np.concatenate([Z, Zc[np.argsort(Mc, kind="stable")[: self.sh_corpus_top]]])
        m1, m2 = np.zeros_like(Z), np.zeros_like(Z)
        best_m = np.full(len(Z), np.inf)
        best_z = Z.copy()
        alive = np.arange(len(Z))
        total = sum(steps for _, steps in self.sh_rungs)
        step = 0
        for keep, steps in self.sh_rungs:
            if step:
                alive = alive[np.argsort(best_m[alive], kind="stable")[:keep]]
            for _ in range(steps):
                if obj.budget_exceeded:
                    break
                losses, g, feas, pen = self._chunked_vg_aux(obj, jnp.asarray(Z[alive]), cs)
                merit = np.where(np.asarray(feas), np.asarray(losses), 1000.0 + np.asarray(pen))
                merit = np.where(np.isfinite(merit), merit, np.inf)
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
        sel = alive[np.argsort(best_m[alive], kind="stable")[:B]]
        self.phase_log.append(
            f"sh: near={n_near} corpus={len(Z) - n_near} rungs={list(self.sh_rungs)} steps={step} in {time.perf_counter()-t0:.0f}s, "
            f"best {best_m[sel[0]]:.3f} kept={sel.tolist()}")
        return jnp.asarray(best_z[sel])

'''


def _sh_edits(text, corpus=False):
    text = _replace(text, '    def _build_starts(self, obj: Objective, key, ws=None) -> np.ndarray:',
                    SH_METHOD + '    def _build_starts(self, obj: Objective, key, ws=None) -> np.ndarray:')
    text = _replace(text, '        if resume_state is None and self.screen_pool > B:\n',
                    '        if resume_state is None and self.sh_rungs and ws_index is not None:\n'
                    '            X = self._sh_select(obj, sub, ws_index, _to_unbounded, B, cs)\n'
                    '        elif resume_state is None and self.screen_pool > B:\n')
    text = _replace(text, '        self.screen_pool = screen_pool\n',
                    '        self.screen_pool = screen_pool\n'
                    + ('        self.sh_rungs = ((160, 50), (48, 50))\n'
                       '        self.sh_corpus_screen, self.sh_corpus_top = 4096, 64\n' if corpus else
                       '        self.sh_rungs = ((96, 50), (32, 50))\n'
                       '        self.sh_corpus_screen, self.sh_corpus_top = 0, 0\n'))
    return text


PT_METHOD = '''    def _protected_tournament(self, obj, key, ws, to_unbounded, X, cs):
        """Protected donor-maturation tournament: N's ordinary screen fills the first
        pt_native slots unchanged; the remaining slots come from Adam auditions of all
        transplanted donors (optionally plus value-screened corpus designs) under
        successive halving, charged to the scored clock and capped at pt_seconds.
        If no rung completes, N's own starts are kept."""
        t0, clock0 = time.perf_counter(), float(obj.time_elapsed)
        B = X.shape[0]
        keep_chains = self.n_chains
        self.n_chains = self.n_transplant  # all donors, no random fill
        try:
            starts = self._build_starts(obj, key, ws=ws)
        finally:
            self.n_chains = keep_chains
        Z = np.array(to_unbounded(starts), dtype=np.float64)  # writable copy
        n_near = len(Z)
        if self.pt_corpus_top > 0:
            ctx = _public_context(obj)
            order = [j for j in np.argsort(ws.best_losses, kind="stable")
                     if len(ws.topo_list[j]) == len(ctx.topology_string)][: self.pt_corpus_screen]
            extra = []
            for j in order:
                try:
                    extra.append(ws.transplant(ctx, ws.topo_list[j], int(ws.best_entry_idx[j])))
                except Exception:
                    continue
            if extra:
                Zc = np.array(to_unbounded(np.asarray(extra)), dtype=np.float64)
                Mc = self._merit_chunked(obj, jnp.asarray(Zc))
                Z = np.concatenate([Z, Zc[np.argsort(Mc, kind="stable")[: self.pt_corpus_top]]])
        m1, m2 = np.zeros_like(Z), np.zeros_like(Z)
        best_m = np.full(len(Z), np.inf)
        best_z = Z.copy()
        alive = np.arange(len(Z))
        total = sum(steps for _, steps in self.pt_rungs)
        step, completed = 0, 0
        for keep, steps in self.pt_rungs:
            if completed:
                alive = alive[np.argsort(best_m[alive], kind="stable")[:keep]]
            done = 0
            for _ in range(steps):
                if obj.budget_exceeded or float(obj.time_elapsed) - clock0 > self.pt_seconds:
                    break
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
                done += 1
                m1[alive] = self.b1 * m1[alive] + (1 - self.b1) * g
                m2[alive] = self.b2 * m2[alive] + (1 - self.b2) * g * g
                rate = self.lr * (self.lr_final_frac + (1 - self.lr_final_frac) * (1 - step / total))
                Z[alive] = Z[alive] - rate * (m1[alive] / (1 - self.b1 ** step)) / (
                    np.sqrt(m2[alive] / (1 - self.b2 ** step)) + self.eps)
            if done < steps:
                break
            completed += 1
        spent = float(obj.time_elapsed) - clock0
        if not completed:
            self.phase_log.append(f"pt: no rung completed in {spent:.0f}s, keeping N starts")
            return X
        n_new = B - self.pt_native
        sel = alive[np.argsort(best_m[alive], kind="stable")[:n_new]]
        Xn = np.array(X, dtype=np.float64)
        Xn[self.pt_native:] = best_z[sel]  # new slots start with zeroed Adam moments
        self.phase_log.append(
            f"pt: near={n_near} corpus={len(Z) - n_near} rungs_done={completed}/{len(self.pt_rungs)} "
            f"steps={step} spent={spent:.0f}s best {best_m[sel[0]]:.3f} slots={sel.tolist()}")
        return jnp.asarray(Xn)

'''

PT_HANDOVER = '''        m = jnp.zeros_like(X)
        v = jnp.zeros_like(X)
        best_x = np.array(X)  # per-chain best (unbounded)
'''


def _pt_edits(text, corpus=False, big=False):
    text = _replace(text, '    def _build_starts(self, obj: Objective, key, ws=None) -> np.ndarray:',
                    PT_METHOD + '    def _build_starts(self, obj: Objective, key, ws=None) -> np.ndarray:')
    text = _replace(text, PT_HANDOVER,
                    '        if resume_state is None and ws_index is not None:\n'
                    '            X = self._protected_tournament(obj, jax.random.fold_in(sub, 7919), ws_index,\n'
                    '                                           _to_unbounded, X, cs)\n' + PT_HANDOVER)
    settings = ('        self.pt_native, self.pt_seconds = 8, 1800.0\n'
                '        self.pt_rungs = ((160, 50), (48, 50))\n'
                '        self.pt_corpus_screen, self.pt_corpus_top = 4096, 64\n' if big else
                '        self.pt_native, self.pt_seconds = 8, 1200.0\n'
                '        self.pt_rungs = ((128, 40), (32, 40))\n'
                '        self.pt_corpus_screen, self.pt_corpus_top = 2048, 32\n' if corpus else
                '        self.pt_native, self.pt_seconds = 8, 900.0\n'
                '        self.pt_rungs = ((96, 50), (32, 50))\n'
                '        self.pt_corpus_screen, self.pt_corpus_top = 0, 0\n')
    return _replace(text, '        self.screen_pool = screen_pool\n', '        self.screen_pool = screen_pool\n' + settings)

