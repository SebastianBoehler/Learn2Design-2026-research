"""Future-only native-loop instrumentation; frozen optimizer files stay untouched."""
import ast
from contextlib import contextmanager
import hashlib
from types import MethodType

from .trajectory import TrajectoryRecorder


def instrument(source):
    def after(anchor, extra, count=1):
        nonlocal source
        if source.count(anchor) != count:
            raise ValueError('trajectory source anchor differs: ' + anchor[:80])
        source = source.replace(anchor, anchor + '\n' + extra)

    after('        obj.start_logging()', '        self._recorder.begin(obj)')
    anchor = '            losses, grads, feas_j, pen_j = self._chunked_vg_aux(obj, X, cs)'
    if source.count(anchor) != 1:
        raise ValueError('main evaluation anchor differs')
    source = source.replace(anchor, '            record_before = obj.eval_count\n' + anchor)
    after('            pen_np = np.asarray(pen_j, dtype=np.float64)',
          '            self._recorder.evaluated(obj, record_before, X, losses_np, feas_np, pen_np)')
    after('                        Xnp[i] = best_x[i] + 0.1 * np.random.default_rng(i + step).standard_normal(n)',
          '                        self._recorder.replace(obj, i, "nan_rescue", parent_slot=i)')
    after('                        Xnp[i] = np.asarray(_to_unbounded(rb[None, :]))[0]',
          '                        self._recorder.replace(obj, i, "random_rescue")')
    after('                        Xnp[worst_s] = best_x[elite_s[: len(worst_s)]] + 0.05 * rng.standard_normal((len(worst_s), n))',
          '                        for child, parent in zip(worst_s, elite_s):\n'
          '                            self._recorder.replace(obj, child, "selection", parent_slot=parent)')
    anchor = '                    self.phase_log.append(\n                        f"select@'
    if source.count(anchor) != 1:
        raise ValueError('selection reset anchor differs')
    source = source.replace(anchor,
        '                    self._recorder.reset(obj, replaced if self.select_keep_moments else np.arange(B), "selection")\n' + anchor)
    after('                        Xnp[ci] = src + self.elite_hop_sigma * rng.standard_normal(n)',
          '                        self._recorder.replace(obj, ci, "elite_hop", parent_slot=elite_src[j % len(elite_src)])')
    # Two donor injection sites have different indentation.
    for spaces in (28, 32):
        indent = ' ' * spaces
        after('\n' + indent + 'Xnp[ci] = np.asarray(_to_unbounded(v[None, :]))[0] + self._ksig(j) * rng.standard_normal(n)\n',
              indent + 'self._recorder.replace(obj, ci, "donor", donor=dict(topology=topo, entry=int(eidx)))\n')
    after('                                ref = np.concatenate([ref, Cb[pick][None, :]], axis=0)',
          '                                self._recorder.replace(obj, ci, "donor", donor=dict(topology=cand_donors[pick][0], entry=int(cand_donors[pick][3])))')
    after('                    best_merit[kick_idx] = np.inf',
          '                    self._recorder.reset(obj, kick_idx, "kick", clear_archive=True)')
    return source


@contextmanager
def record_native(algorithm, objective, source, path, identity):
    """Bind one fresh algorithm to one recorder, restoring it even on failure."""
    if algorithm.used:
        raise ValueError('trajectory requires a fresh algorithm')
    inner = algorithm.inner
    unsupported = ('reparam', 'es_frac', 'polyak_ema', 'crossover_frac', 'polish_start', '_resume_from')
    enabled = [key for key in unsupported if getattr(inner, key)]
    if enabled:
        raise ValueError('unsupported trajectory modes: ' + ', '.join(enabled))
    digest = hashlib.sha256(source.encode()).hexdigest()
    if digest != algorithm.module.source_fork['fork_sha256']:
        raise ValueError('optimizer source/fork mismatch')
    changed = instrument(source)
    tree = ast.parse(changed)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'ParallelAdamSubmission')
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'optimize')
    namespace = dict(inner.optimize.__func__.__globals__)
    exec(compile(ast.Module(body=[method], type_ignores=[]), '<recorded-native>', 'exec'), namespace)
    recorder = TrajectoryRecorder(path, dict(identity, fork_sha256=digest,
        instrumented_sha256=hashlib.sha256(changed.encode()).hexdigest()))
    original = inner.optimize
    inner.optimize = MethodType(namespace['optimize'], inner)
    inner._recorder = recorder
    status = 'failed'
    try:
        yield recorder
        status = 'complete'
    finally:
        inner.optimize = original
        del inner._recorder
        recorder.close(objective, status)
