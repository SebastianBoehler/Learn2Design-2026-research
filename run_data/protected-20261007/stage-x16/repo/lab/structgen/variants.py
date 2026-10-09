"""Structure-generation variants on top of MA (anchored edits applied after MA's).

MAL: the charged MA audition additionally receives our deep-endpoint library
(lab.structgen.library, shipped as assets/endpoint_library.json), transplanted by
key exactly like corpus donors. Entries for the target's own topology are skipped.
"""
from lab.submission_clean.variants import _replace

LIBRARY_LOADER = '''def _endpoint_library():
    """Deep endpoints of our own four-hour runs: [(topology string, {pair_key: value})]."""
    path = _HERE / "endpoint_library.json"
    if not path.exists():
        return []
    return [(e["topology"], e["kv"]) for e in json.loads(path.read_text())["entries"]]


'''

LIBRARY_BLOCK = '''        n_lib = 0
        if self.mal_top > 0:
            ctx = _public_context(obj)
            extra = []
            for i, (topo, kv) in enumerate(_endpoint_library()):
                if topo == ctx.topology_string:
                    continue  # never a design of this very topology
                name = f"endpoint-library:{i}"
                ws._donor_cache[name] = (None, kv)
                try:
                    extra.append(ws.transplant(ctx, name, -1))
                except Exception:
                    continue
            if extra:
                Zl = np.array(to_unbounded(np.asarray(extra)), dtype=np.float64)
                if len(Zl) > self.mal_top:
                    Ml = self._merit_chunked(obj, jnp.asarray(Zl))
                    Zl = Zl[np.argsort(Ml, kind="stable")[: self.mal_top]]
                Z = np.concatenate([Z, Zl])
                n_lib = len(Zl)
'''


def mal_edits(text, top=48):
    text = _replace(text, 'def problem_pair_keys(problem) -> list[str]:',
                    LIBRARY_LOADER + 'def problem_pair_keys(problem) -> list[str]:')
    text = _replace(text, '        is_native = np.arange(len(Z)) < B\n',
                    LIBRARY_BLOCK + '        is_native = np.arange(len(Z)) < B\n')
    text = _replace(text, 'corpus={len(Z) - B - n_near} rungs_done',
                    'corpus={len(Z) - B - n_near - n_lib} lib={n_lib} rungs_done')
    return _replace(text, '        self.ma_native_min, self.ma_seconds = 4, 1800.0\n',
                    '        self.ma_native_min, self.ma_seconds = 4, 1800.0\n'
                    f'        self.mal_top = {int(top)}\n')


LM_BLOCK = '''        n_lm = 0
        if self.lm_count > 0:
            ctx = _public_context(obj)
            props = np.array([repr(p[1]).strip("'") for p in ctx.optimization_pairs])
            mi = np.flatnonzero(props == "mass")
            if len(mi):
                lb = np.asarray(ctx.bounds[0], dtype=np.float64)[mi]
                ub = np.asarray(ctx.bounds[1], dtype=np.float64)[mi]
                u = np.clip((self.lm_mass - lb) / (ub - lb), 1e-12, 1.0 - 1e-12)
                M0 = np.asarray(self._merit_chunked(obj, jnp.asarray(Z)))
                n_nat = min(B, self.lm_count // 2)
                src = np.concatenate([np.argsort(M0[:B], kind="stable")[:n_nat],
                                      B + np.argsort(M0[B:], kind="stable")[: self.lm_count - n_nat]])
                Zm = Z[src].copy()
                Zm[:, mi] = np.log(u / (1.0 - u))  # every suspended mass light: radiation-pressure gain
                Z = np.concatenate([Z, Zm])
                n_lm = len(Zm)
'''


def lm_edits(text, count=32, mass=0.05):
    """Light-mass mutants (after mal_edits): copies of the best natives and best other
    audition candidates with all suspended masses set light join the audition."""
    text = _replace(text, '        is_native = np.arange(len(Z)) < B\n',
                    LM_BLOCK + '        is_native = np.arange(len(Z)) < B\n')
    text = _replace(text, 'corpus={len(Z) - B - n_near - n_lib} lib={n_lib} rungs_done',
                    'corpus={len(Z) - B - n_near - n_lib - n_lm} lib={n_lib} lm={n_lm} rungs_done')
    return _replace(text, '        self.mal_top = 48\n',
                    f'        self.mal_top = 48\n        self.lm_count, self.lm_mass = {int(count)}, {float(mass)!r}\n')


def mal3_edits(text, near=32, top=512):
    """MAL3 (after _ma_edits): the audition budget (1800 s cap, binding in 13/33 MAL runs)
    moves from near donors (best slot in 3/33) to the library: only the `near` nearest
    donors join, and every library design is auditioned (no initial-merit screen)."""
    text = mal_edits(text, top=top)
    text = _replace(text, '            starts = self._build_starts(obj, key, ws=ws)\n        finally:\n'
                    '            self.n_chains = keep_chains\n        natives = np.array(X, dtype=np.float64)\n',
                    '            starts = self._build_starts(obj, key, ws=ws)[: self.ma_near]\n        finally:\n'
                    '            self.n_chains = keep_chains\n        natives = np.array(X, dtype=np.float64)\n')
    return _replace(text, f'        self.mal_top = {int(top)}\n',
                    f'        self.mal_top = {int(top)}\n        self.ma_near = {int(near)}\n')


def mal4_edits(text, near=32, top=512):
    """MAL4 (after _ma_edits): MAL3 plus a three-rung audition (20/30/40 Adam steps, cut
    to 96 then 32) so a C4-augmented library fits the 1800 s cap: 238 × 20 + 96 × 30 +
    32 × 40 ≈ 8.9k chain-steps vs MAL's 200 × 40 + 64 × 40 ≈ 10.6k."""
    text = mal3_edits(text, near=near, top=top)
    return _replace(text, '        self.ma_rungs = ((176, 40), (64, 40))\n',
                    '        self.ma_rungs = ((512, 20), (96, 30), (32, 40))\n')
