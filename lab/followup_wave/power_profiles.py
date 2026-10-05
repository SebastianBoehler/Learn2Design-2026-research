"""Charged power models, feasible insertions and native coordinate lifetimes."""
import numpy as np
from lab.public_reference.screen_audit import retain
from .power_operator import CAP, GROUPS, TIMES, candidates, context, direction, move, ratios


class PowerProfiles:
    def __init__(self, directory, row):
        self.directory, self.row = directory, row
        self.audit = row['power_redistribution'] = dict(schedule=list(TIMES), cap_seconds=CAP,
            episodes=[], stages=[], native_resets=[], continuations=[], spent_seconds=0.,
            cap_overrun_seconds=0.)
        self.next_episode = 0
        self.spent = 0.
        self.archives = [None]*16
        self.pending = []
        self.global_step = 0

    def initialize(self, obj):
        self.ctx = self.audit['context'] = context(obj)
        self.age = np.zeros((16, len(self.ctx['pairs'])), np.int64)

    def report(self):
        return dict(corrected=False, coordinate_lifetimes=True,
                    global_step=self.global_step, ages=self.age.tolist())

    def started(self, obj, x):
        if np.asarray(x).shape != self.age.shape:
            raise ValueError('power profile requires native16 starts')
        self.row['selected_starts'] = retain(self.directory/'power-starts.npz',
                                             dict(candidates=np.asarray(x)))
        self.row['main_started_seconds'] = float(obj.time_elapsed)

    def _open(self, obj, started):
        return not obj.budget_exceeded and self.spent+float(obj.time_elapsed)-started < CAP

    def evaluated(self, obj, x, m, v, step, loss, feasible, penalty):
        values = np.asarray(loss, float)
        flags = np.asarray(feasible, bool)
        powers = {g: np.concatenate([np.asarray(a['power_values'][g])
                                      for a in self.last_auxiliary]) for g in GROUPS}
        sensitivity = np.concatenate([np.asarray(a['sensitivity_loss'])
                                       for a in self.last_auxiliary])
        flat = ratios({'power_values': powers}, self.ctx, 16)
        self.current_merit = np.where(flags, values, 1000+np.asarray(penalty))
        self.current_merit = np.where(np.isfinite(self.current_merit), self.current_merit, np.inf)
        x, m, v = map(np.asarray, (x, m, v))
        for slot in range(16):
            if (flags[slot] and np.isfinite(values[slot]) and
                    np.isfinite(flat[slot]).all() and self.last_times[slot] <= 14400):
                old = self.archives[slot]
                if old is None or values[slot] < old['loss']:
                    self.archives[slot] = dict(x=x[slot].copy(), m=m[slot].copy(),
                        v=v[slot].copy(), age=self.age[slot].copy(), loss=float(values[slot]),
                        sensitivity=float(sensitivity[slot]), utilization=flat[slot].copy(),
                        slot=slot, step=int(step), seconds=float(self.last_times[slot]))
        if self.pending:
            data = retain(self.directory/f'power-continuation-{len(self.audit["continuations"]):02d}.npz',
                dict(x=x, m=m, v=v, age=self.age, losses=values, feasible=flags,
                     sensitivity=sensitivity, utilization=flat, step=np.array(step),
                     slots=np.asarray(self.pending), times=self.last_times))
            self.audit['continuations'].append(dict(artifact=data, slots=self.pending,
                seconds=float(obj.time_elapsed)))
            self.pending = []

    def memory(self, m, v, gradient, step, b1, b2):
        import jax.numpy as jnp
        self.global_step = step
        self.age += 1
        mm, vv = b1*m+(1-b1)*gradient, b2*v+(1-b2)*gradient*gradient
        ages = jnp.asarray(self.age)
        return mm, vv, mm/(1-b1**ages), vv/(1-b2**ages)

    def native_reset(self, kind, indices, step, all_memory=False):
        indices = np.asarray(indices, int)
        if all_memory:
            self.age[:] = step
        else:
            self.age[indices] = step
        for slot in indices:
            self.archives[slot] = None
        self.audit['native_resets'].append(dict(kind=kind, slots=indices.tolist(),
                                                 step=int(step), all_memory=all_memory))

    def _score(self, obj, points, started):
        """Scored eight-row calls, with explicit padding and clock receipts."""
        xs, losses, flags, penalties, sensitivity, utility, times, counts = [], [], [], [], [], [], [], []
        power = {group: [] for group in GROUPS}
        for offset in range(0, len(points), 8):
            if not self._open(obj, started):
                break
            part = points[offset:offset+8]
            actual = np.concatenate((part, np.repeat(part[-1:], 8-len(part), axis=0)))
            before, count = float(obj.time_elapsed), int(obj.eval_count)
            loss, aux = obj.vmap_value_aux(actual)
            if int(obj.eval_count)-count != 8:
                if obj.budget_exceeded and int(obj.eval_count) == count:
                    break
                raise ValueError('power profile Objective accounting differs')
            xs.append(actual)
            losses.append(np.asarray(loss, float))
            flags.append(np.asarray(aux['is_feasible'], bool))
            penalties.append(np.asarray(aux['penalty'], float))
            sensitivity.append(np.asarray(aux['sensitivity_loss'], float))
            utility.append(ratios(aux, self.ctx, 8))
            for group in GROUPS:
                power[group].append(np.asarray(aux['power_values'][group], float))
            times.append([before, float(obj.time_steps[-1]), float(obj.time_elapsed)])
            counts.append(len(part))
        if not xs:
            return None
        return dict(x=np.concatenate(xs), loss=np.concatenate(losses),
            feasible=np.concatenate(flags), penalty=np.concatenate(penalties),
            sensitivity=np.concatenate(sensitivity), utilization=np.concatenate(utility),
            times=np.asarray(times), requested=np.asarray(counts),
            eligible=np.concatenate([np.arange(8) < count for count in counts]),
            **{'power_'+group: np.concatenate(parts) for group, parts in power.items()})

    def stage(self, obj, parent, episode, started):
        proposed, unit, low, high = candidates(parent['x'], self.ctx)
        model = self._score(obj, proposed, started)
        if model is None:
            return None
        delta = None
        gradient = np.empty(0)
        jacobian = np.empty((0, 0))
        reason = 'incomplete_model'
        if len(model['x']) >= len(proposed) and model['feasible'][0]:
            valid = model['eligible'][:len(proposed)]
            if (valid.all() and np.isfinite(model['sensitivity'][:len(proposed)]).all() and
                    np.isfinite(model['utilization'][:len(proposed)]).all()):
                delta, gradient, jacobian, reason = direction(
                    model['sensitivity'][:len(proposed)], model['utilization'][:len(proposed)],
                    unit, low, high)
        trials, chosen, predicted = [], None, None
        if delta is not None:
            predicted = float(-gradient@delta)
            if not np.isfinite(predicted):
                raise ValueError('power profile predicted gain is nonfinite')
            for factor in (1., .5):
                if not self._open(obj, started):
                    reason = 'profile_cap'
                    break
                child = move(parent['x'], self.ctx, unit, factor*delta)
                scored = self._score(obj, child[None, :], started)
                if scored is None:
                    reason = 'budget_exceeded'
                    break
                trials.append(scored)
                if (scored['eligible'][0] and scored['times'][0, 1] <= 14400 and
                        scored['feasible'][0] and np.isfinite(scored['sensitivity'][0]) and
                        scored['sensitivity'][0] < model['sensitivity'][0] - 1e-10 and
                        scored['loss'][0] < model['loss'][0]):
                    chosen = len(trials)-1
                    reason = 'accepted'
                    break
                reason = 'trial_rejected'
        number = len(self.audit['stages'])
        arrays = dict(parent_x=parent['x'], parent_m=parent['m'], parent_v=parent['v'],
            parent_age=parent['age'], parent_loss=np.array(parent['loss']),
            parent_sensitivity=np.array(parent['sensitivity']),
            parent_utilization=parent['utilization'],
            proposed=proposed, unit=unit, low=low, high=high,
            model_x=model['x'], model_loss=model['loss'], model_feasible=model['feasible'],
            model_penalty=model['penalty'], model_sensitivity=model['sensitivity'],
            model_utilization=model['utilization'], model_times=model['times'],
            model_requested=model['requested'], model_eligible=model['eligible'],
            gradient=gradient, jacobian=jacobian,
            delta=np.asarray(delta) if delta is not None else np.empty(0),
            trial_x=np.concatenate([t['x'] for t in trials]) if trials else np.empty((0, len(parent['x']))),
            trial_loss=np.concatenate([t['loss'] for t in trials]) if trials else np.empty(0),
            trial_feasible=np.concatenate([t['feasible'] for t in trials]) if trials else np.empty(0, bool),
            trial_sensitivity=np.concatenate([t['sensitivity'] for t in trials]) if trials else np.empty(0),
            trial_utilization=np.concatenate([t['utilization'] for t in trials]) if trials else np.empty((0, model['utilization'].shape[1])),
            trial_times=np.concatenate([t['times'] for t in trials]) if trials else np.empty((0, 3)))
        for group in GROUPS:
            arrays['model_power_'+group] = model['power_'+group]
            arrays['trial_power_'+group] = (np.concatenate([t['power_'+group] for t in trials])
                                            if trials else np.empty((0, *model['power_'+group].shape[1:])))
        record = retain(self.directory/f'power-stage-{number:02d}.npz', arrays)
        self.audit['stages'].append(dict(episode=episode, parent_slot=parent['slot'],
            parent_step=parent['step'], parent_seconds=parent['seconds'],
            artifact=record, reason=reason, accepted=chosen is not None,
            selected_trial=chosen, predicted_gain=predicted,
            actual_gain=float(model['sensitivity'][0]-trials[chosen]['sensitivity'][0])
                if chosen is not None else None))
        if chosen is None:
            return None
        trial = trials[chosen]
        return dict(x=trial['x'][0].copy(), loss=float(trial['loss'][0]),
                    parent=parent, stage=number)

    def before(self, obj, x, m, v, best_x, best_merit, step):
        if self.next_episode == len(TIMES) or obj.time_elapsed < TIMES[self.next_episode]:
            return x, m, v, best_x, best_merit
        episode = self.next_episode
        self.next_episode += 1
        started = float(obj.time_elapsed)
        before = dict(x=np.asarray(x).copy(), m=np.asarray(m).copy(), v=np.asarray(v).copy(),
            age=self.age.copy(), best_x=best_x.copy(), best_merit=best_merit.copy())
        parents = [(slot, parent) for slot, parent in enumerate(self.archives)
                   if parent is not None and np.max(parent['utilization']) >= .9]
        parents.sort(key=lambda item: (item[1]['loss'], item[0]))
        parents = parents[:4]
        children = []
        for _, parent in parents:
            if self._open(obj, started):
                child = self.stage(obj, parent, episode, started)
                if child is not None:
                    children.append(child)
        parent_slots = {slot for slot, _ in parents}
        targets = [i for i in range(16) if i not in parent_slots]
        targets.sort(key=lambda i: (-self.current_merit[i], i))
        after = {key: value.copy() for key, value in before.items()}
        installed = []
        for child, slot in zip(children, targets):
            parent = child['parent']
            changed = np.flatnonzero(child['x'] != parent['x'])
            if not len(changed) or not set(changed).issubset(self.ctx['power']):
                raise ValueError('power child modified nonpower role')
            after['x'][slot], after['m'][slot], after['v'][slot] = child['x'], parent['m'], parent['v']
            after['age'][slot] = parent['age']
            after['m'][slot, changed] = 0.
            after['v'][slot, changed] = 0.
            after['age'][slot, changed] = 0
            after['best_x'][slot], after['best_merit'][slot] = child['x'], child['loss']
            self.archives[slot] = None
            installed.append(dict(slot=slot, stage=child['stage'], parent_slot=parent['slot'],
                                  changed=changed.tolist(), loss=child['loss']))
        self.age = after['age'].copy()
        self.pending = [item['slot'] for item in installed]
        record = retain(self.directory/f'power-episode-{episode}.npz',
            {f'{key}_{phase}': value for phase, state in (('before', before), ('after', after))
             for key, value in state.items()})
        finished = float(obj.time_elapsed)
        prior = self.spent
        self.spent += finished-started
        self.audit['spent_seconds'] = self.spent
        self.audit['cap_overrun_seconds'] = max(0., self.spent-CAP)
        self.audit['episodes'].append(dict(episode=episode, scheduled=TIMES[episode],
            started=started, finished=finished, spent_before=prior, spent_after=self.spent,
            parent_slots=[slot for slot, _ in parents], installed=installed, artifact=record,
            step=int(step)))
        import jax.numpy as jnp
        return (jnp.asarray(after['x']), jnp.asarray(after['m']), jnp.asarray(after['v']),
                after['best_x'], after['best_merit'])

    def finish(self):
        self.audit['spent_seconds'] = self.spent
        self.audit['cap_overrun_seconds'] = max(0., self.spent-CAP)
