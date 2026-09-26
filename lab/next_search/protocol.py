"""Frozen six-arm, three-lane experiment on two untouched topologies."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/next-search'
EXPERIMENT = 'NEXT-SEARCH-001'
METHODS = (('Q', 'S', 'U'), ('U', 'Q', 'S'))
FRESH_SEEDS = (427, 428)
SECONDS = 14_400
PILOT_SECONDS = 1_200


def assignment(index):
    if type(index) is not int or not 0 <= index < 6:
        raise ValueError('unregistered next-search arm')
    stage, lane = divmod(index, 3)
    topology = FRESH_SEEDS[stage]
    return dict(index=index, method=METHODS[stage][lane], topology_seed=topology,
                optimizer_seed=200109 + stage, proposal_seed=201109 + stage,
                seconds=SECONDS)


def pilot_assignment():
    return dict(index='pilot', method='Q', topology_seed=425,
                optimizer_seed=200109, proposal_seed=201109, seconds=SECONDS)


def compare(rows):
    if sorted(r['assignment']['index'] for r in rows) != list(range(6)):
        raise ValueError('incomplete paired study')
    by_case = {(r['method'], r['assignment']['topology_seed']): r['loss'] for r in rows}
    effects = []
    for seed in FRESH_SEEDS:
        q, s, u = (by_case[m, seed] for m in METHODS[0])
        effects.append(dict(topology_seed=seed, q_minus_s=q-s, q_minus_u=q-u,
                            q=q, s=s, u=u))
    return dict(effects=effects,
                mean_q_minus_s=sum(r['q_minus_s'] for r in effects)/2,
                mean_q_minus_u=sum(r['q_minus_u'] for r in effects)/2,
                worst_harm_s=max(r['q_minus_s'] for r in effects),
                worst_harm_u=max(r['q_minus_u'] for r in effects),
                promotion_authorized=False,
                scope='two exact-topology-disjoint A100 cases, one seed each; no rank inference')
