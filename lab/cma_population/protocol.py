"""Frozen assignment, budget and decision contract for the next two waves."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / 'run_data/cma-population-repair'
EXPERIMENT = 'CMA-POPULATION-001R'
WHEEL = 'run_data/cma-population/dependencies/cma-4.4.4-py3-none-any.whl'
WHEEL_SHA = 'edb6d02eb2aac2d54650f16a8f0c70711ff17445957de7c9de92ff7fd4b7ef38'
CMA_VERSION = '4.4.4'
METHODS = ('N', 'U', 'C')
DEVELOPMENT = (415, 416)
FOLLOWUP = (417, 418)
GENERATIONS = 64
ISLANDS = 4
POPULATION = 32
SIGMA = .4
PROPOSAL_LIMIT = 1440
SCIENCE_LIMIT = '04:35:00'
FOLLOWUP_LIMIT = '08:35:00'


def assignment(index):
    if type(index) is not int or not 0 <= index < 10:
        raise ValueError('unregistered arm')
    if index < 6:
        group, method = index // 3, METHODS[index % 3]
        topology = DEVELOPMENT[group]
    else:
        group, offset = divmod(index - 6, 2)
        topology = FOLLOWUP[group]
        method = (('C','N') if group == 0 else ('S','C'))[offset]
    return dict(index=index, topology_seed=topology, optimizer_seed=190101+group,
                proposal_seed=191101+group, method=method, seconds=14400)


def decision(rows):
    if len(rows) != 6 or {r['assignment']['index'] for r in rows} != set(range(6)):
        raise ValueError('incomplete development panel')
    effects = []
    for topology in DEVELOPMENT:
        arms = {r['method']: r for r in rows if r['assignment']['topology_seed']==topology}
        if set(arms) != set(METHODS) or any(r['status']!='success' for r in arms.values()):
            raise ValueError('invalid comparator panel')
        if len({r['identity']['base_hash'] for r in arms.values()})!=1:
            raise ValueError('paired bases differ')
        if len({r['initial_screen']['arrays']['candidates']['sha256'] for r in arms.values()})!=1:
            raise ValueError('initial candidate pools differ')
        for method in ('C','U'):
            p=arms[method]['proposal']
            if p['generations']!=GENERATIONS*ISLANDS or p['evaluations']!=GENERATIONS*ISLANDS*POPULATION:
                raise ValueError('proposal work incomplete')
        effects.append(dict(topology=topology, c_minus_n=arms['C']['loss']-arms['N']['loss'],
                            c_minus_u=arms['C']['loss']-arms['U']['loss']))
    dn=sum(p['c_minus_n'] for p in effects)/2
    du=sum(p['c_minus_u'] for p in effects)/2
    run=dn<=-.02 and du<=-.01 and max(p['c_minus_n'] for p in effects)<=.10
    return dict(run=run, effects=effects, mean_c_minus_n=dn, mean_c_minus_u=du,
                reason='development gate passed' if run else 'development gate failed',
                promotion_authorized=False, statistical_significance_established=False)
