"""Charged conditional profile episodes and selectively restarted native memory."""
import numpy as np
from lab.public_reference.screen_audit import retain
from .drive_roles import candidates, roles, winner

TIMES = (900., 1800., 3600., 7200.)
CAP = 1440.


class Profiles:
    def __init__(self, directory, row):
        self.directory, self.row = directory, row
        self.pending = None
        self.offset = None
        self.context = None
        self.next_episode = 0
        self.spent = 0.
        self.audit = row['drive'] = dict(episodes=[], stages=[], native_resets=[], spent_seconds=0.,
            schedule=list(TIMES), cap_seconds=CAP, affected_slots=list(range(8, 16)),
            initializer='native16', endpoint_clip=1e-12)

    def initialize(self, obj):
        self.context = roles(obj)
        self.audit['context'] = self.context
        self.offset = np.zeros((16, len(self.context['pairs'])), dtype=np.int64)

    def started(self, obj, X):
        if np.asarray(X).shape != self.offset.shape:
            raise ValueError("DRIVE native population shape differs")
        self.row["selected_starts"] = retain(self.directory/"selected-starts.npz", dict(candidates=np.asarray(X)))
        self.row["main_started_seconds"] = float(obj.time_elapsed)

    def evaluated(self, obj, X, m, v, step, losses, grads, feasible, penalty):
        if self.pending is None:
            return
        event = self.audit['episodes'][self.pending]
        event['continuation'] = retain(self.directory/f'drive-continuation-{self.pending}.npz',
            dict(x=np.asarray(X), m=np.asarray(m), v=np.asarray(v), offset=self.offset.copy(),
                 step=np.asarray(step), losses=np.asarray(losses), gradients=np.asarray(grads),
                 feasible=np.asarray(feasible), penalty=np.asarray(penalty),
                 times=np.asarray(obj.time_steps[self.pending_start:]),
                 counts=np.asarray([np.asarray(value).size for value in obj.loss_history[self.pending_start:]])))
        event['continuation_seconds'] = float(obj.time_elapsed)
        self.pending = None

    def reset(self, indices, step):
        indices = np.asarray(indices, dtype=int)
        self.offset[indices] = 0
        self.audit['native_resets'].append(dict(step=int(step), slots=indices.tolist()))

    def _open(self, obj, started):
        return not obj.budget_exceeded and self.spent+float(obj.time_elapsed)-started < CAP

    def stage(self, obj, parent, kind, episode, slot, started):
        proposed = candidates(parent, self.context, kind, episode)
        if len(proposed) == 1 or not self._open(obj, started):
            return parent.copy()
        xs, ls, fs, ps, times, counts = [], [], [], [], [], []
        for index in range(0, len(proposed), 8):
            if not self._open(obj, started):
                break
            part = proposed[index:index+8]
            actual = np.concatenate([part, np.repeat(part[-1:], 8-len(part), axis=0)])
            before, count = float(obj.time_elapsed), int(obj.eval_count)
            loss, aux = obj.vmap_value_aux(actual)
            if obj.eval_count-count != 8:
                if obj.budget_exceeded and obj.eval_count == count:
                    break
                raise ValueError('DRIVE profile call accounting differs')
            loss, feasible, penalty = map(np.asarray, (loss, aux['is_feasible'], aux['penalty']))
            if any(value.shape != (8,) for value in (loss, feasible, penalty)):
                raise ValueError('DRIVE profile call shape differs')
            xs.append(actual); ls.append(loss); fs.append(feasible); ps.append(penalty)
            times.append([before, float(obj.time_elapsed), float(obj.time_steps[-1])])
            counts.append(len(part))
        if not xs:
            return parent.copy()
        actual, loss, feasible = np.concatenate(xs), np.concatenate(ls), np.concatenate(fs).astype(bool)
        # Padded rows duplicate actual proposals but are not eligible choices.
        eligible = np.concatenate([np.arange(8) < count for count in counts])
        logged = np.repeat(np.asarray(times)[:, 2] <= 14400., 8)
        selected = winner(loss, feasible & eligible & logged)
        after = actual[selected].copy()
        identifier = len(self.audit['stages'])
        arrays = dict(parent=parent, candidates=proposed, evaluated=actual, losses=loss,
            feasible=feasible, penalty=np.concatenate(ps), times=np.asarray(times),
            requested=np.asarray(counts), selected=np.asarray(selected), after=after)
        record = retain(self.directory/f'drive-profile-{identifier:02d}.npz', arrays)
        self.audit['stages'].append(dict(episode=episode, slot=slot, kind=kind, artifact=record,
                                        calls=len(xs), accepted=bool(selected)))
        return after

    def before(self, obj, X, m, v, step):
        # Run each registered episode once, at the first native wave past its time.
        if self.next_episode == len(TIMES) or obj.time_elapsed < TIMES[self.next_episode]:
            return X, m, v
        episode = self.next_episode
        self.next_episode += 1
        started = float(obj.time_elapsed)
        old = [np.asarray(value).copy() for value in (X, m, v, self.offset)]
        x, moments, variance, _ = [value.copy() for value in old]
        for slot in (8+2*episode, 9+2*episode):
            for kind in ('power', 'squeeze'):
                if self._open(obj, started):
                    x[slot] = self.stage(obj, x[slot], kind, episode, slot, started)
        mask = x != old[0]
        moments[mask], variance[mask], self.offset[mask] = 0., 0., step
        arrays = {f'{name}_{when}': value for when, values in
                  (('before', old), ('after', (x, moments, variance, self.offset)))
                  for name, value in zip(('x', 'm', 'v', 'offset'), values)}
        arrays['changed'] = mask
        record = retain(self.directory/f'drive-episode-{episode}.npz', arrays)
        finished = float(obj.time_elapsed)
        spent_before = self.spent
        self.spent += finished-started
        self.audit['spent_seconds'] = self.spent
        self.audit['episodes'].append(dict(episode=episode, scheduled=TIMES[episode],
            started=started, finished=finished, spent_before=spent_before,
            spent_after=self.spent, step=int(step), artifact=record))
        self.pending = episode
        self.pending_start = len(obj.loss_history)
        import jax.numpy as jnp
        return jnp.asarray(x), jnp.asarray(moments), jnp.asarray(variance)
