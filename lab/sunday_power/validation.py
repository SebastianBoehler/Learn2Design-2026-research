"""Retained admission, operator and exact source semantics for Sunday arms."""
import numpy as np
from lab.fresh_panel_fu.state_io import load_record
from .patch import ORIGINAL_SHA
from .policy import CAPS
from .state import correction_exponents, install_child
from .tangent_verify import validate_tangent


def verify(row, directory, pilot=False):
    audit = row['bounded_intervention']
    if (row['algorithm_source']['original_sha256'] != ORIGINAL_SHA
            or audit['method'] not in CAPS or audit['cap_seconds'] != CAPS[audit['method']]
            or audit['mechanics'] != bool(pilot)
            or audit['corrected_slots'] != list(range(0, 16, 2))):
        raise ValueError('Sunday source or positional-clock policy differs')
    starts = load_record(directory, row['selected_starts'])['candidates']
    if starts.shape[0] != 16 or not np.isfinite(starts).all():
        raise ValueError('Sunday selected starts differ')
    previous = 0.
    for probe in audit['probes']:
        if (abs(probe['spent_before']-previous) > 1e-8
                or probe['started'] > probe['finished']
                or previous >= audit['cap_seconds']):
            raise ValueError('probe accounting or allowance differs')
        previous += probe['finished']-probe['started']
        if abs(probe['spent_after']-previous) > 1e-7:
            raise ValueError('probe time does not conserve charged work')
        if 'artifact' in probe:
            arrays = load_record(directory, probe['artifact'])
            if audit['method'] == 'A':
                validate_power(probe, arrays, audit['context'])
            else:
                validate_tangent(probe, arrays)
        elif probe.get('accepted') or probe.get('ready'):
            raise ValueError('operator success has no retained measured artifact')
    if (abs(previous-audit['spent_seconds']) > 1e-7
            or abs(max(0., previous-audit['cap_seconds'])-audit['cap_overrun_seconds']) > 1e-7):
        raise ValueError('final intervention charge differs')
    for admission in audit['admissions']:
        arrays = load_record(directory, admission['artifact'])
        before = [arrays[name+'_before'] for name in ('x', 'm', 'v', 'best_x', 'best_merit', 'age')]
        child = dict(x=arrays['child_x'], loss=float(arrays['child_loss']),
                     parent=dict(slot=admission['parent_slot']))
        expected = install_child(*before, child, admission['slot'], arrays['due'])
        for name, value in expected.items():
            np.testing.assert_array_equal(arrays[name+'_after'], value)
        np.testing.assert_array_equal(arrays['next_correction'],
            correction_exponents(expected['age'], admission['clock_step']))
        if admission['synthetic'] != bool(pilot):
            raise ValueError('diagnostic admission changed live population')
        probe = audit['probes'][admission['probe']]
        if not probe['accepted'] or probe['spent_after'] > audit['cap_seconds']:
            raise ValueError('admission lacks a timely accepted probe')
        if not pilot and not any(o['kind'] == admission['kind']
            and o['step'] == admission['step'] and admission['slot'] in o['slots']
            for o in audit['opportunities']):
            raise ValueError('child was not inserted at a native replacement')
    if 'global_archive' in audit:
        load_record(directory, audit['global_archive'])
    if pilot and not any(p.get('ready') for p in audit['probes']):
        raise ValueError('mechanics did not establish a finite working operator')
    if pilot and audit['cap_overrun_seconds'] > 0:
        raise ValueError('mechanics exceeded the registered intervention allowance')
    return dict(passed=True, probes=len(audit['probes']), admissions=len(audit['admissions']),
                mechanics=bool(pilot), spent_seconds=previous)


def validate_power(record, arrays, ctx):
    from lab.followup_wave.power_operator import candidates, move
    expected = candidates(arrays['parent_x'], ctx)
    for name, value in zip(('proposed', 'unit', 'low', 'high'), expected):
        np.testing.assert_array_equal(arrays[name], value)
    if not record['accepted']:
        return
    trial = int(record['selected_trial'])
    child = arrays['trial_x'][8*trial]
    np.testing.assert_allclose(child, move(arrays['parent_x'], ctx,
        arrays['unit'], (1., .5)[trial]*arrays['delta']), rtol=0, atol=1e-12)
    if (not arrays['trial_feasible'][8*trial] or arrays['trial_times'][trial, 1] > 14400
            or not np.isfinite(arrays['trial_loss'][8*trial])
            or arrays['trial_loss'][8*trial] >= arrays['model_loss'][0]
            or arrays['trial_sensitivity'][8*trial] >= arrays['model_sensitivity'][0]):
        raise ValueError('accepted source-power trial lacks real feasible improvement')
