"""Recheck hashes, native state, bounded accounting and physical trial measurements."""
import numpy as np
from lab.fresh_panel_fu.state_io import load_record
from lab.followup_wave.power_operator import candidates, move
from lab.sunday_power.patch import ORIGINAL_SHA
from .policy import CAPS, TIMES
from .coupled_verify import validate_coupled


def reconstructed(actual, expected):
    # Re-evaluating expit/logit on a different libc/CPU may differ by a few ULP.
    # Hashes of the original arrays remain exact; this only checks recomputation.
    np.testing.assert_allclose(actual, expected, rtol=8*np.finfo(float).eps, atol=8*np.finfo(float).eps)


def validate_power(record, arrays, ctx):
    expected = candidates(arrays['parent_x'], ctx)
    for name, value in zip(('proposed', 'unit', 'low', 'high'), expected):
        reconstructed(arrays[name], value)
    if not record['accepted']:
        return
    trial = int(record['selected_trial'])
    reconstructed(arrays['trial_x'][8*trial], move(arrays['parent_x'], ctx,
        arrays['unit'], (1., .5)[trial]*arrays['delta']))
    if (not arrays['trial_feasible'][8*trial] or arrays['trial_times'][trial, 1] > 14400
            or not np.isfinite(arrays['trial_loss'][8*trial])
            or not np.all(arrays['trial_utilization'][8*trial] <= 1)
            or arrays['trial_loss'][8*trial] >= arrays['model_loss'][0]
            or arrays['trial_sensitivity'][8*trial] >= arrays['model_sensitivity'][0]):
        raise ValueError('source-power acceptance lacks measured feasible improvement')


def verify(row, directory, pilot=False):
    audit = row['independent_refinement']
    if (row['algorithm_source']['original_sha256'] != ORIGINAL_SHA
            or audit['method'] != row['method'] or audit['cap_seconds'] != CAPS[row['method']]
            or audit['mechanics'] != bool(pilot) or audit['live_insertions'] != 0
            or audit['triggers'] != list(TIMES)
            or audit['corrected_slots'] != list(range(0, 16, 2))):
        raise ValueError('independent refinement protocol differs')
    starts = load_record(directory, row['selected_starts'])['candidates']
    if starts.shape[0] != 16 or not np.isfinite(starts).all():
        raise ValueError('native starts invalid')
    previous = 0.
    for probe in audit['probes']:
        if (abs(probe['spent_before']-previous) > 1e-8 or previous >= audit['cap_seconds']
                or probe['outer_started'] > probe['outer_finished']):
            raise ValueError('probe outer accounting differs')
        previous += probe['outer_finished']-probe['outer_started']
        if abs(previous-probe['spent_after']) > 1e-7:
            raise ValueError('probe charged time not conserved')
        operator = probe['operator']
        if 'artifact' in operator:
            arrays = load_record(directory, operator['artifact'])
            if row['method'] == 'P':
                validate_power(operator, arrays, audit['context'])
            else:
                validate_coupled(operator, arrays)
        elif operator.get('ready') or operator.get('accepted'):
            raise ValueError('operator claim lacks raw')
        states = load_record(directory, probe['state'])
        for key in ('x', 'm', 'v', 'age', 'best_x', 'best_merit'):
            np.testing.assert_array_equal(states[key+'_before'], states[key+'_after'])
        if probe['branch_accepted'] and (previous > audit['cap_seconds'] or not operator['accepted']):
            raise ValueError('late or unmeasured branch acceptance')
    if (abs(previous-audit['spent_seconds']) > 1e-7 or
            abs(max(0., previous-audit['cap_seconds'])-audit['cap_overrun_seconds']) > 1e-7):
        raise ValueError('final charge differs')
    if 'global_archive' in audit:
        load_record(directory, audit['global_archive'])
    if pilot and (not any(p['operator'].get('ready') for p in audit['probes'])
                  or audit['cap_overrun_seconds'] > 0):
        raise ValueError('mechanics lacks bounded working operator')
    return dict(valid=True, probes=len(audit['probes']), spent_seconds=previous)
