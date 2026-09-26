"""R's evaluated archives, coordinate lifetimes, protection and release evidence."""
import time
from functools import wraps
import numpy as np
from .routing_operator import context, retain, TIMES, CAP


def charged(method):
    @wraps(method)
    def call(self, *args, **kwargs):
        start = time.perf_counter()
        try:
            return method(self, *args, **kwargs)
        finally:
            self.spent += time.perf_counter()-start
    return call


class Routing:
    def __init__(self, directory, row):
        self.directory, self.row = directory, row
        self.audit = row['routing'] = dict(schedule=list(TIMES), cap_seconds=CAP,
            episodes=[], stages=[], events=[], freezes=[], states=[], spent_seconds=0.)
        self.next_episode = 0
        self.spent = 0.
        self.archives = [None]*16
        self.lineage = np.arange(16)
        self.next_lineage = 16
        self.freeze_log = []
        self.release_pending = set()
        self.install_pending = set()
        self.global_step = 0

    def initialize(self, obj):
        self.ctx = self.audit['context'] = context(obj)
        shape = (16, len(self.ctx['pairs']))
        self.age = np.zeros(shape, np.int64)
        self.until = np.zeros(shape)
        self.protect = np.zeros(16)
        self.frozen = np.zeros(shape, bool)

    def report(self):
        return dict(corrected=False, coordinate_lifetimes=True, global_step=self.global_step,
                    ages=self.age.tolist(), events=self.audit['events'])

    def save(self, kind, **arrays):
        number = len(self.audit['states'])
        record = retain(self.directory, f'r-state-{number:05d}.npz', arrays)
        self.audit['states'].append(dict(kind=kind, artifact=record))
        return record

    def started(self, obj, x):
        if np.asarray(x).shape != self.age.shape:
            raise ValueError('R requires native16 population')
        self.row['selected_starts'] = self.save('starts', candidates=np.asarray(x))
        self.row['main_started_seconds'] = float(obj.time_elapsed)

    @charged
    def evaluated(self, obj, x, m, v, step, loss, feasible, penalty):
        loss, feasible = np.asarray(loss), np.asarray(feasible, bool)
        x, m, v = map(np.asarray, (x, m, v))
        self.current_merit = np.where(feasible, loss, 1000+np.asarray(penalty))
        self.current_merit = np.where(np.isfinite(self.current_merit), self.current_merit, np.inf)
        for i in range(16):
            old = self.archives[i]
            if feasible[i] and np.isfinite(loss[i]) and self.last_times[i] <= 14400:
                if old is None or loss[i] < old['loss']:
                    self.archives[i] = dict(x=x[i].copy(), m=m[i].copy(), v=v[i].copy(),
                        age=self.age[i].copy(), loss=float(loss[i]), lineage=int(self.lineage[i]),
                        seconds=float(self.last_times[i]), step=step, call_index=int(self.last_indices[i]))
        pending = self.release_pending | self.install_pending
        if pending:
            physics = {'power_'+k: np.concatenate([np.asarray(a['power_values'][k]) for a in self.last_auxiliary])
                       for k in ('hard', 'soft', 'detector')}
            physics['sensitivity_loss'] = np.concatenate([np.asarray(a['sensitivity_loss']) for a in self.last_auxiliary])
            physics['grad'] = np.concatenate([np.asarray(g) for g in self.last_gradients])
            record = self.save('routing_evaluated', x=x, m=m, v=v, age=self.age,
                loss=loss, feasible=feasible, penalty=penalty, lineage=self.lineage,
                slots=np.array(sorted(pending)), times=self.last_times, call_indices=self.last_indices, **physics)
            for kind, slots in (('release_evaluated', self.release_pending), ('installed_evaluated', self.install_pending)):
                if slots:
                    self.audit['events'].append(dict(kind=kind, step=step, slots=sorted(slots), artifact=record))
            self.release_pending.clear()
            self.install_pending.clear()

    @charged
    def memory(self, obj, m, v, g, step, b1, b2):
        import jax.numpy as jnp
        self.global_step = step
        self.age += ~self.frozen
        mm, vv = b1*m+(1-b1)*g, b2*v+(1-b2)*g*g
        mm, vv = jnp.where(self.frozen, m, mm), jnp.where(self.frozen, v, vv)
        exponent = jnp.asarray(np.maximum(self.age, 1))
        return mm, vv, mm/(1-b1**exponent), vv/(1-b2**exponent)

    @charged
    def mask_update(self, obj, x, m, v, upd, step):
        import jax.numpy as jnp
        if self.frozen.any():
            rows, cols = np.where(self.frozen)
            self.freeze_log.append(np.column_stack((np.full(len(rows), step),
                np.full(len(rows), obj.time_elapsed), rows, cols, np.asarray(x)[rows, cols],
                np.asarray(m)[rows, cols], np.asarray(v)[rows, cols], self.age[rows, cols])))
        return jnp.where(self.frozen, 0., upd)

    @charged
    def eligible(self, indices, seconds):
        indices = np.asarray(indices, dtype=int)
        return indices[self.protect[indices] <= seconds]

    @charged
    def event_start(self, x, m, v):
        self.native_before = {k: np.asarray(a).copy() for k, a in
                              zip(('x', 'm', 'v', 'age', 'lineage'), (x, m, v, self.age, self.lineage))}

    @charged
    def reset(self, kind, indices, step, seconds, all_memory=False, state=None):
        indices = np.asarray(indices, dtype=int)
        if np.any(self.protect[indices] > seconds):
            raise ValueError('R protected child replaced')
        # Native global-step bias correction survives native memory resets.
        if all_memory:
            self.age[~self.frozen] = step
        else:
            self.age[indices] = step
        for i in indices:
            self.archives[i] = None
            self.lineage[i] = self.next_lineage
            self.next_lineage += 1
            self.until[i] = 0
        event = dict(kind=kind, slots=indices.tolist(), step=int(step), seconds=float(seconds), all_memory=all_memory)
        if state is not None:
            after = dict(zip(('x', 'm', 'v', 'age', 'lineage'), (*state, self.age, self.lineage)))
            event['artifact'] = self.save(kind, **{k+'_'+when: a for when, values in
                (('before', self.native_before), ('after', after)) for k, a in values.items()})
        self.audit['events'].append(event)

    def before(self, obj, x, m, v, best_x, best_merit, step):
        import jax.numpy as jnp
        begun = float(obj.time_elapsed)
        release = (self.until > 0) & (self.until <= begun)
        if release.any():
            a, b = np.asarray(m).copy(), np.asarray(v).copy()
            a[release], b[release], self.age[release] = 0., 0., 0
            self.until[release] = 0
            self.release_pending.update(np.where(release)[0].tolist())
            record = self.save('release', x=np.asarray(x), m_before=np.asarray(m),
                v_before=np.asarray(v), m_after=a, v_after=b, age=self.age, mask=release)
            self.audit['events'].append(dict(kind='release', step=step, seconds=begun, artifact=record))
            m, v = jnp.asarray(a), jnp.asarray(b)
        self.frozen = self.until > float(obj.time_elapsed)
        if self.next_episode < len(TIMES) and obj.time_elapsed >= TIMES[self.next_episode]:
            from .routing_profiles import episode
            x, m, v, best_x, best_merit = episode(self, obj, x, m, v, best_x, best_merit, step)
            self.next_episode += 1
        self.frozen = self.until > float(obj.time_elapsed)
        self.spent += float(obj.time_elapsed)-begun
        self.audit['spent_seconds'] = self.spent
        return x, m, v, best_x, best_merit

    def finish(self):
        data = np.concatenate(self.freeze_log) if self.freeze_log else np.empty((0, 8))
        self.audit['freeze_trace'] = retain(self.directory, 'r-freeze-trace.npz', dict(trace=data))
        self.audit['spent_seconds'] = self.spent
