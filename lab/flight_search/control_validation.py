"""Exact control recipe checks and native development-start comparison."""
import json
import numpy as np
from lab.proposal_followup.validate import arrays
from lab.cma_population.protocol import GENERATIONS, ISLANDS, POPULATION
from lab.architecture_repair.validation import compare_values
from .protocol import ROOT


def controls(directory,row):
    if row['initial_screen']['arrays']['candidates']['shape'][0]!=1024 or row['selected_starts']['arrays']['candidates']['shape'][0]!=16:
        raise ValueError('control population dimensions differ')
    if row['method']=='U':
        for key in ('proposal_arrays','handoff_pool'):arrays(directory,row[key])
        work=row['proposal']
        if work['evaluations']!=GENERATIONS*ISLANDS*POPULATION or work['generations']!=GENERATIONS*ISLANDS:
            raise ValueError('fixed proposal work incomplete')
    elif row['proposal']!=dict(generations=0,evaluations=0,seconds=0.):
        raise ValueError('unexpected control proposal work')
    from lab.reset_age.patch import fork_identity
    from lab.reset_age.mixed import fork_identity as mixed_identity
    from lab.public_reference.identity import ASSETS
    if row['method'] in ('N','U') and row['algorithm_source']!=fork_identity(ASSETS/'rank4_compatible.py',False):
        raise ValueError('native control source differs')
    if row['method']=='S' and row['algorithm_source']!=mixed_identity(ASSETS/'rank4_compatible.py'):
        raise ValueError('submitted mixed control source differs')


def development(directory,row):
    seed=row['assignment']['topology_seed']
    if seed not in (423,424) or row['method']=='JOINT':return
    prior=json.loads((ROOT/'lab/landscape_search/prior.json').read_text())['cases'][str(seed)]
    if row['identity']!=prior['identity'] or row['initialization_source']['parent_native']!=prior['algorithm_source']:
        raise ValueError('native initialization identity differs')
    for key in ('candidates','feasible','fingerprints'):
        if row['initial_screen']['arrays'][key]!=prior['initial_screen']['arrays'][key]:
            raise ValueError('native initial screen differs: '+key)
    if row['selected_starts']['arrays']!=prior['selected_starts']['arrays']:
        raise ValueError('native selected starts differ')
    with np.load(ROOT/'lab/landscape_search/control-values.npz',allow_pickle=False) as expected, np.load(directory/row['initial_screen']['file'],allow_pickle=False) as actual:
        for key in ('losses','merits'):compare_values(actual[key],expected[f'{key}_{seed}'],key)
