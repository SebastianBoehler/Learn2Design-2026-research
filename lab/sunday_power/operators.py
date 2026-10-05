"""Reuse H's measured power operator without its population or clock policy."""
import numpy as np
from lab.followup_wave.power_profiles import PowerProfiles
from lab.fresh_panel_fu.state_io import load_record


class PowerOperator(PowerProfiles):
    def __init__(self, ctx, directory):
        self.ctx, self.directory = ctx, directory
        self.audit = dict(stages=[])
        self.deadline = 0.

    def _open(self, obj, started):
        del started
        return not obj.budget_exceeded and float(obj.time_elapsed) < self.deadline

    def stage(self, obj, parent, remaining_seconds):
        started = float(obj.time_elapsed)
        self.deadline = started + remaining_seconds
        index = len(self.audit['stages'])
        child = super().stage(obj, parent, index, started)
        if len(self.audit['stages']) == index:
            return None, {}, dict(reason='budget_exceeded', accepted=False, ready=False)
        record = self.audit['stages'][-1].copy()
        arrays = load_record(self.directory, record['artifact'])
        ready = (arrays['gradient'].size > 0 and arrays['jacobian'].size > 0
                 and np.isfinite(arrays['gradient']).all()
                 and np.isfinite(arrays['jacobian']).all()
                 and len(arrays['trial_loss']) > 0
                 and np.isfinite(arrays['trial_loss'][::8]).any()
                 and np.any(arrays['trial_times'][:, 1] <= 14400))
        record['ready'] = bool(ready)
        if child is not None:
            trial = int(record['selected_trial'])
            child['seconds'] = float(arrays['trial_times'][trial, 1])
        return child, {}, record
