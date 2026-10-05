"""Global feasible archive and charged probes; never write native optimizer state."""
import numpy as np
from lab.followup_wave.power_operator import GROUPS, context, ratios
from lab.public_reference.screen_audit import retain
from lab.fresh_panel_fu.state_io import load_record

CAPS = {'S': 0., 'P': 100., 'Q': 240.}
TIMES = (3600., 7200., 10800., 12960., 13968.)


class Policy:
    def __init__(self, directory, row, method, mechanics=False):
        if method not in CAPS:
            raise ValueError('unregistered method')
        self.directory, self.row, self.method = directory, row, method
        self.cap, self.spent, self.mechanics = CAPS[method], 0., mechanics
        self.global_archive = None
        self.next_trigger = 0
        self.audit = row['independent_refinement'] = dict(version=1, method=method,
            cap_seconds=self.cap, spent_seconds=0., cap_overrun_seconds=0.,
            mechanics=mechanics, triggers=list(TIMES), probes=[], opportunities=[],
            corrected_slots=list(range(0, 16, 2)), live_insertions=0,
            archive_scope='all observed finite feasible scored points',
            coordinate_space='sigmoid logits')

    def initialize(self, obj):
        self.ctx = self.audit['context'] = context(obj)
        obj._refinement = self
        if self.method == 'P':
            from lab.sunday_power.operators import PowerOperator
            self.operator = PowerOperator(self.ctx, self.directory)
        elif self.method == 'Q':
            from .coupled import CoupledOperator
            self.operator = CoupledOperator(self.ctx)

    def started(self, obj, x):
        if np.asarray(x).shape != (16, len(self.ctx['pairs'])):
            raise ValueError('native initial population differs')
        self.row['selected_starts'] = retain(self.directory/'selected-starts.npz',
                                             dict(candidates=np.asarray(x)))
        self.row['main_started_seconds'] = float(obj.time_elapsed)

    def observe(self, obj, x, losses, aux, seconds):
        xx, losses = np.asarray(x), np.asarray(losses).reshape(-1)
        feasible = np.asarray(aux['is_feasible']).reshape(-1)
        sensitivity = np.asarray(aux['sensitivity_loss']).reshape(-1)
        utility = ratios(aux, self.ctx, len(xx))
        for i in range(len(xx)):
            if (seconds <= 14400 and feasible[i] and np.isfinite(losses[i])
                    and np.isfinite(sensitivity[i]) and np.isfinite(xx[i]).all()
                    and np.isfinite(utility[i]).all() and np.all(utility[i] <= 1)
                    and (self.global_archive is None or losses[i] < self.global_archive['loss'])):
                self.global_archive = dict(x=xx[i].copy(), m=np.zeros_like(xx[i]),
                    v=np.zeros_like(xx[i]), age=np.zeros_like(xx[i], dtype=np.int64),
                    loss=float(losses[i]), sensitivity=float(sensitivity[i]),
                    utilization=utility[i].copy(), slot=int(i), step=0, seconds=float(seconds))

    def evaluated(self, obj, x, m, v, clock, step, losses, feasible, best_x, best_merit):
        del losses, feasible
        if self.method == 'S':
            return
        times = (300.,) if self.mechanics else TIMES
        if self.next_trigger == len(times) or obj.time_elapsed < times[self.next_trigger]:
            return
        scheduled = times[self.next_trigger]
        self.next_trigger += 1
        parent = self.global_archive
        record = dict(scheduled=scheduled, seconds=float(obj.time_elapsed), step=int(step))
        self.audit['opportunities'].append(record)
        if (obj.budget_exceeded or self.spent >= self.cap or parent is None
                or np.max(parent['utilization']) < .9):
            record['reason'] = 'ineligible_or_budget_exhausted'
            return
        outer_started = float(obj.time_elapsed)
        state = dict(x=np.asarray(x), m=np.asarray(m), v=np.asarray(v),
                     age=clock.ages, best_x=best_x, best_merit=best_merit)
        # These independent snapshots prove no live writes, including native archives.
        before = {k: a.copy() for k, a in state.items()}
        self.probe(obj, parent, before, state, scheduled, outer_started)

    def probe(self, obj, parent, before, state, scheduled, outer_started):
        prior = self.spent
        index = len(self.audit['probes'])
        record = dict(index=index, scheduled=scheduled, outer_started=outer_started,
                      spent_before=prior, parent_loss=parent['loss'])
        self.audit['probes'].append(record)
        try:
            child, arrays, result = self.operator.stage(obj, parent, max(0., self.cap-prior-(float(obj.time_elapsed)-outer_started)))
            record['operator'] = result
            if arrays:
                result['artifact'] = retain(self.directory/f'coupled-stage-{index:02d}.npz', arrays)
            for key, value in state.items():
                if not np.array_equal(before[key], value, equal_nan=True):
                    raise ValueError('probe mutated native state: ' + key)
            record['state'] = retain(self.directory/f'probe-state-{index:02d}.npz',
                {f'{k}_{phase}': value for phase, values in (('before', before), ('after', state))
                 for k, value in values.items()})
            record['child_returned'] = child is not None
            record['global_best_after'] = self.global_archive['loss']
        finally:
            finished = float(obj.time_elapsed)
            self.spent += finished-outer_started
            record.update(outer_finished=finished, spent_after=self.spent)
            self.audit.update(spent_seconds=self.spent,
                              cap_overrun_seconds=max(0., self.spent-self.cap))
        record['within_cap'] = self.spent <= self.cap
        # All Objective samples remain in the score; no late child gets branch acceptance.
        record['branch_accepted'] = bool(child is not None and record['within_cap'] and not obj.budget_exceeded)

    def finish(self):
        if self.global_archive is not None:
            self.audit['global_archive'] = retain(self.directory/'refinement-global-archive.npz',
                {k: np.asarray(v) for k, v in self.global_archive.items()})
