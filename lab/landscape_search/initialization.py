"""Same native physical starts with bounded cross-allocation scalar tolerance."""
import hashlib
import json
from pathlib import Path

import numpy as np
from lab.architecture_repair.validation import compare_values
from lab.public_reference.screen_audit import array_identity
from lab.proposal_followup.validate import arrays
from .protocol import assignment

DIAGNOSTIC = 'initialization-numerical-diagnostic.json'
VALUES = Path(__file__).with_name('control-values.npz')


def matched(directory, row, control):
    case = assignment(row['assignment']['index'])
    if row['assignment'] != case or row['method'] != case['method']:
        raise ValueError('landscape assignment differs')
    if row['identity'] != control['identity']:
        raise ValueError('base, seeds or diagnostic population differs')
    if row['initialization_source']['parent_native'] != control['algorithm_source']:
        raise ValueError('native initializer fork differs')
    screen, reference = row['initial_screen']['arrays'], control['initial_screen']['arrays']
    if set(screen) != set(reference) or set(screen) != {'candidates', 'merits', 'losses', 'feasible', 'fingerprints'}:
        raise ValueError('initial screen inventory differs')
    for key in screen:
        if key in ('losses', 'merits'):
            if {k: v for k, v in screen[key].items() if k != 'sha256'} != {k: v for k, v in reference[key].items() if k != 'sha256'}:
                raise ValueError('initial scalar metadata differs')
        elif screen[key] != reference[key]:
            raise ValueError('native initial state differs: ' + key)
    if row['selected_starts']['arrays'] != control['selected_starts']['arrays']:
        raise ValueError('native selected starts differ')
    arrays(directory, row['initial_screen'])
    arrays(directory, row['selected_starts'])
    numeric = {}
    with np.load(VALUES, allow_pickle=False) as expected, np.load(directory / row['initial_screen']['file'], allow_pickle=False) as actual:
        for key in ('losses', 'merits'):
            value = expected[f"{key}_{case['topology_seed']}"]
            if array_identity(value) != reference[key]:
                raise ValueError('reference numeric array hash differs')
            numeric[key] = compare_values(actual[key], value, key)
    return dict(status='passed', assignment=case, absolute_tolerance=1e-12,
                relative_tolerance=0., exact_parameters_feasibility_fingerprints_starts=True,
                numeric=numeric, control_values_sha256=hashlib.sha256(VALUES.read_bytes()).hexdigest())


def check_retained(directory, row, control):
    report = matched(directory, row, control)
    if json.loads((directory / DIAGNOSTIC).read_text()) != report:
        raise ValueError('numeric initialization diagnostic differs')

