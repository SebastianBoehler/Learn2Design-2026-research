"""Replacement opportunities and charged intervention work over unchanged S clocks."""
import numpy as np
from lab.followup_wave.power_operator import GROUPS, context, ratios
from lab.public_reference.screen_audit import retain
from .state import correction_exponents, install_child

CAPS = {'A': 100., 'B': 120.}


class Policy:
    def __init__(self, directory, row, method, mechanics=False):
        if method not in CAPS:
            raise ValueError('unregistered Sunday method')
        self.directory, self.row, self.method = directory, row, method
        self.cap, self.spent, self.mechanics = CAPS[method], 0., mechanics
        self.archives, self.global_archive = [None]*16, None
        self.diagnostic_done = False
        self.audit = row['bounded_intervention'] = dict(version=1, method=method,
            cap_seconds=self.cap, spent_seconds=0., cap_overrun_seconds=0.,
            mechanics=mechanics, diagnostic_probe_only=mechanics, probes=[],
            opportunities=[], admissions=[], corrected_slots=list(range(0, 16, 2)),
            child_moments='all zero', coordinate_space='sigmoid logits',
            destination_clock='positional mixed; even reset age, odd global step',
            archive_scope='feasible population points observed while intervention budget remains',
            preserved='native initializer/admission/demes/schedules; parent and global archive')

    def initialize(self, obj):
        self.ctx = self.audit['context'] = context(obj)
        if self.method == 'A':
            from .operators import PowerOperator
            self.operator = PowerOperator(self.ctx, self.directory)
        else:
            from .tangent import TangentOperator
            self.operator = TangentOperator(self.ctx)

    def started(self, obj, x):
        if np.asarray(x).shape != (16, len(self.ctx['pairs'])):
            raise ValueError('Sunday initial population differs')
        self.row['selected_starts'] = retain(self.directory/'selected-starts.npz',
                                             dict(candidates=np.asarray(x)))
        self.row['main_started_seconds'] = float(obj.time_elapsed)

    def evaluated(self, obj, x, m, v, clock, step, losses, feasible):
        if self.spent >= self.cap and not self.mechanics:
            return
        powers = {g: np.concatenate([np.asarray(a['power_values'][g])
                                     for a in self.last_auxiliary]) for g in GROUPS}
        utility = ratios({'power_values': powers}, self.ctx, 16)
        sensitivity = np.concatenate([np.asarray(a['sensitivity_loss'])
                                      for a in self.last_auxiliary])
        xx, mm, vv = map(np.asarray, (x, m, v))
        for slot in range(16):
            if not (feasible[slot] and np.isfinite(losses[slot])
                    and np.isfinite(sensitivity[slot]) and self.last_times[slot] <= 14400
                    and np.isfinite(utility[slot]).all() and np.isfinite(xx[slot]).all()):
                continue
            old = self.archives[slot]
            if old is None or losses[slot] < old['loss']:
                parent = dict(x=xx[slot].copy(), m=mm[slot].copy(), v=vv[slot].copy(),
                    age=np.full(xx.shape[1], clock.ages[slot], dtype=np.int64),
                    loss=float(losses[slot]), sensitivity=float(sensitivity[slot]),
                    utilization=utility[slot].copy(), slot=slot, step=int(step),
                    seconds=float(self.last_times[slot]))
                self.archives[slot] = parent
                if self.global_archive is None or parent['loss'] < self.global_archive['loss']:
                    self.global_archive = parent
        if self.mechanics and not self.diagnostic_done and float(obj.time_elapsed) >= 300:
            self.diagnostic_done = True
            parents = self.parents((), None)
            if not parents:
                self.audit['diagnostic'] = dict(reason='no_active_feasible_parent', attempted=False)
                return
            parent = parents[0]
            child = self.probe(obj, parent, diagnostic=True)
            self.audit['diagnostic'] = dict(attempted=True, parent_slot=parent['slot'],
                accepted=child is not None, changes_live_state=False)
            if child is not None:
                slot = parent['slot']//8*8 + (parent['slot']+1)%8
                bx, bm = xx.copy(), np.full(16, np.inf)
                self.admit('diagnostic', obj, x, m, v, bx, bm, clock,
                           np.array([slot]), step, child, slot, mutate=False)

    def parents(self, due, deme):
        parents = [p for i, p in enumerate(self.archives)
                   if p is not None and i not in due and (deme is None or i//8 == deme)
                   and np.max(p['utilization']) >= .9]
        return sorted(parents, key=lambda p: (p['loss'], p['slot']))

    def probe(self, obj, parent, diagnostic=False):
        if obj.budget_exceeded or self.spent >= self.cap:
            return None
        started, prior = float(obj.time_elapsed), self.spent
        number = len(self.audit['probes'])
        record = dict(index=number, started=started, spent_before=prior,
                      parent_slot=parent['slot'], diagnostic=diagnostic)
        self.audit['probes'].append(record)
        try:
            child, arrays, result = self.operator.stage(obj, parent, self.cap-prior)
            record.update(result)
            if arrays:
                record['artifact'] = retain(self.directory/f'tangent-stage-{number:02d}.npz', arrays)
            if child is not None:
                child['parent'] = parent
                if not np.isfinite(child['loss']) or not np.isfinite(child['x']).all():
                    raise ValueError('operator returned an invalid accepted child')
                if child['loss'] >= parent['loss']:
                    record['admission_reason'] = 'archived_parent_not_improved'
                    child = None
        finally:
            finished = float(obj.time_elapsed)
            self.spent += finished-started
            record.update(finished=finished, spent_after=self.spent)
            self.audit['spent_seconds'] = self.spent
            self.audit['cap_overrun_seconds'] = max(0., self.spent-self.cap)
        if self.spent > self.cap or obj.budget_exceeded:
            record.update(ready=False, child_admitted=False, admission_reason='budget_exhausted')
            return None
        return child

    def admit(self, kind, obj, x, m, v, bx, bm, clock, due, step, child, slot, mutate=True):
        before = dict(x=np.asarray(x), m=np.asarray(m), v=np.asarray(v),
                      best_x=bx, best_merit=bm, age=clock.ages)
        after = install_child(x, m, v, bx, bm, clock.ages, child, slot, due)
        arrays = {f'{key}_{phase}': value for phase, state in (('before', before), ('after', after))
                  for key, value in state.items()}
        arrays.update(child_x=child['x'], child_loss=np.asarray(child['loss']),
                      due=np.asarray(due), next_correction=correction_exponents(after['age'], clock.global_step))
        artifact = retain(self.directory/f'admission-{len(self.audit["admissions"]):03d}.npz', arrays)
        self.audit['admissions'].append(dict(kind=kind, slot=int(slot), parent_slot=child['parent']['slot'],
            step=int(step), clock_step=int(clock.global_step), seconds=float(obj.time_elapsed),
            artifact=artifact, synthetic=not mutate, probe=len(self.audit['probes'])-1))
        if mutate:
            bx[:], bm[:], clock.ages[:] = after['best_x'], after['best_merit'], after['age']
            self.archives[slot] = None
        return after

    def replace(self, kind, obj, x, m, v, best_x, best_merit, clock, due, step, progress):
        due = np.asarray(due, dtype=int)
        self.audit['opportunities'].append(dict(kind=kind, slots=due.tolist(), step=int(step),
            seconds=float(obj.time_elapsed), progress=float(progress)))
        if self.mechanics or self.spent >= self.cap or obj.budget_exceeded:
            return x, m, v
        for deme in (0, 1):
            slots = due[due//8 == deme]
            parents = self.parents(due, deme)
            if not len(slots) or not parents:
                continue
            child = self.probe(obj, parents[0])
            if child is None:
                continue
            after = self.admit(kind, obj, x, m, v, best_x, best_merit, clock,
                               due, step, child, int(slots[0]))
            import jax.numpy as jnp
            x, m, v = map(jnp.asarray, (after['x'], after['m'], after['v']))
        if kind == 'kick':
            for slot in due:
                self.archives[slot] = None
        return x, m, v

    def finish(self):
        self.audit['spent_seconds'] = self.spent
        self.audit['cap_overrun_seconds'] = max(0., self.spent-self.cap)
        if self.global_archive is not None:
            self.audit['global_archive'] = retain(self.directory/'intervention-global-archive.npz',
                {k: np.asarray(v) for k, v in self.global_archive.items()})
