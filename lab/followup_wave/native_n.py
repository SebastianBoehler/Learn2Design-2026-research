"""Contemporary native 16-chain reference with retained public screening."""
import numpy as np

from lab.cma_population.policy import build as control_build
from .state_io import load_record


METHOD = 'NATIVE_N'
FORK = 'b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6'


def build(path, directory, row, seed):
    algorithm = control_build(path, 'N', directory, row, seed)
    row['method_mechanism'] = dict(method=METHOD, native_screen=1024,
                                   proposal_evaluations=0, chains=16)
    return algorithm


def verify(row, directory, pilot=False):
    del pilot
    if row['method_mechanism'] != dict(method=METHOD, native_screen=1024,
                                       proposal_evaluations=0, chains=16):
        raise ValueError('native reference mechanism differs')
    if (row['proposal']['evaluations'] != 0 or
            row['algorithm_source']['correction_age_enabled'] is not False or
            row['algorithm_source']['fork_sha256'] != FORK):
        raise ValueError('native reference source differs')
    screen = load_record(directory, row['initial_screen'])
    starts = load_record(directory, row['selected_starts'])
    if (screen['candidates'].shape[0] != 1024 or
            starts['candidates'].shape != (16, screen['candidates'].shape[1]) or
            not np.isfinite(starts['candidates']).all()):
        raise ValueError('native screen or starts differ')
    return dict(valid=True, native_screen=1024, selected_starts=16)
