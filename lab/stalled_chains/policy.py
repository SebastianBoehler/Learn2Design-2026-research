"""One prospective allocation decision; no extra Objective calls."""
import hashlib
from types import ModuleType
import numpy as np


def choose(reference, current, kicked_seconds, reference_seconds):
    reference, current = np.asarray(reference), np.asarray(current)
    kicked_seconds = np.asarray(kicked_seconds)
    if reference.shape != (16,) or current.shape != (16,) or kicked_seconds.shape != (16,):
        raise ValueError('pilot requires sixteen slots')
    protected = np.argsort(current, kind='stable')[:2]
    eligible = np.isfinite(reference) & np.isfinite(current)
    eligible &= (reference - current < .005) & (kicked_seconds < reference_seconds)
    eligible[protected] = False
    slots = np.flatnonzero(eligible)
    return slots[np.argsort(-current[slots], kind='stable')[:2]]


class Probe:
    def __init__(self, method, directory):
        self.method, self.directory = method, directory
        self.reference = None
        self.decision = None
        self.followup = []
        self.next_sample = 0.

    def observe(self, seconds, merit, feasible):
        if self.reference is None and seconds >= 300:
            self.reference = (seconds, merit.copy())
        if seconds >= self.next_sample:
            self.followup.append(dict(seconds=seconds, merit=[float(x) if np.isfinite(x)
                else None for x in merit], feasible=np.asarray(feasible).astype(bool).tolist()))
            self.next_sample = seconds + 60

    def consider(self, obj, merit, kicked, x, m, v, kick):
        seconds = float(obj.time_elapsed)
        if self.decision is not None or self.reference is None or seconds < 900:
            return
        when, reference = self.reference
        slots = choose(reference, merit, np.asarray(kicked) * 14400, when)
        self.decision = dict(seconds=seconds, reference_seconds=when,
            reference_merit=[float(x) if np.isfinite(x) else None for x in reference],
            current_merit=[float(x) if np.isfinite(x) else None for x in merit],
            kick_seconds=(np.asarray(kicked)*14400).tolist(), selected=slots.tolist(),
            applied=self.method == 'P' and bool(len(slots)), method=self.method)
        before = dict(x=np.array(x), m=np.array(m), v=np.array(v), merit=merit.copy())
        if self.decision['applied']:
            kick(slots, np.argsort(merit, kind='stable')[:2])
        # The closure supplies current arrays because JAX assignments rebind them.
        return before

    def finish(self, before, x, m, v, merit):
        if before is None:
            return
        from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
        from lab.public_reference.screen_audit import retain
        after = dict(x=np.array(x), m=np.array(m), v=np.array(v), merit=merit.copy())
        validate_change(before, after, self.decision)
        arrays = {f'{phase}_{name}': value for phase, values in
                  (('before', before), ('after', after)) for name, value in values.items()}
        self.decision['arrays'] = retain(self.directory / 'intervention.npz', arrays)
        frozen(self.directory / 'intervention.json', self.decision)


def validate_change(before, after, decision):
    slots = decision['selected'] if decision['applied'] else []
    kept = np.array([i for i in range(16) if i not in slots])
    for name in before:
        np.testing.assert_array_equal(before[name][kept], after[name][kept])
    if slots:
        for name in ('m', 'v'):
            if np.any(after[name][slots] != 0):
                raise ValueError('replacement moments not cleared')
        if not np.isinf(after['merit'][slots]).all():
            raise ValueError('replacement archive not cleared')
        if np.any(np.all(before['x'][slots] == after['x'][slots], axis=1)):
            raise ValueError('replacement did not move')


def instrument(source):
    if 'self.stall_probe' in source:
        raise ValueError('pilot already instrumented')
    changes = [
        ('            # --- Adam update ---',
         '            self.stall_probe.observe(float(obj.time_elapsed), best_merit, feas_np)\n\n'
         '            # --- Adam update ---'),
        ('            if self._ckpt_path and (time.perf_counter()',
         '                pilot_before = self.stall_probe.consider(\n'
         '                    obj, best_merit, self._chain_kick_prog, X, m, v, _do_kick)\n'
         '                self.stall_probe.finish(pilot_before, X, m, v, best_merit)\n\n'
         '            if self._ckpt_path and (time.perf_counter()')]
    for before, after in changes:
        if source.count(before) != 1:
            raise ValueError('pilot native source anchor differs')
        source = source.replace(before, after, 1)
    return source


def load(path, method, directory):
    from lab.reset_age.algorithm import FreshAlgorithm
    from lab.reset_age.patch import source_text as native
    from lab.reset_age.mixed import source_text as mixed
    if method not in ('N', 'P', 'S'):
        raise ValueError('unregistered pilot method')
    original = path.read_text()
    source = instrument(mixed(original) if method == 'S' else native(original, False))
    module = ModuleType('stalled_chains_' + method)
    module.__file__ = str(path)
    exec(compile(source, str(path)+':stalled', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(), method=method,
        correction_age_enabled='mixed' if method == 'S' else False)
    algorithm = FreshAlgorithm(module)
    algorithm.inner.stall_probe = Probe(method, directory)
    return algorithm
