"""Immutable historical comparator and exact preclock/pool matching guards."""
import json
from .protocol import BASELINE_SOURCE,BASELINE_JOB,assignment


def load(root):
    row=json.loads((root/'repo/lab/fixed_existing/prior.json').read_text())
    if row['source']!=BASELINE_SOURCE or row['job_id']!=BASELINE_JOB or not row['locally_validated']:
        raise ValueError('unverified historical control')
    case=assignment(0)
    for key in ('topology_seed','optimizer_seed','proposal_seed','seconds'):
        if row['assignment'][key]!=case[key]:raise ValueError('historical assignment differs')
    if row['assignment']['method']!='N':raise ValueError('control is not native')
    return row


def identity(actual,baseline):
    if actual!=baseline['identity']:raise ValueError('historical base/population/forks differ')


def guard_screen(algorithm,row,baseline):
    if row['algorithm_source']!=baseline['algorithm_source']:raise ValueError('native algorithm fork differs')
    screen=algorithm._screen_once
    def checked(*args,**kwargs):
        result=screen(*args,**kwargs)
        if row['initial_screen']['arrays']!=baseline['initial_screen_arrays']:
            raise ValueError('historical initial screen differs')
        return result
    algorithm._screen_once=checked


def comparison(row,baseline):
    identity(row['identity'],baseline)
    if row['initial_screen']['arrays']!=baseline['initial_screen_arrays']:
        raise ValueError('historical starting pool differs')
    if row['algorithm_source']!=baseline['algorithm_source']:raise ValueError('algorithm fork differs')
    return dict(native=baseline['loss'],fixed=row['loss'],fixed_minus_native=row['loss']-baseline['loss'],
                native_source=baseline['source'],native_result_sha256=baseline['result_sha256'],
                reused_topology=True,promotion_authorized=False)
