"""Four initial lanes, two conditional pairs, forty additional GPU-hour cap."""
from datetime import datetime, timezone
from pathlib import Path
from lab.cma_population.protocol import (WHEEL,WHEEL_SHA,CMA_VERSION,GENERATIONS,
    ISLANDS,POPULATION,SIGMA,PROPOSAL_LIMIT,SCIENCE_LIMIT,FOLLOWUP_LIMIT)
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'run_data/proposal-followup'
EXPERIMENT='PROPOSAL-FOLLOWUP-001'
DEADLINE=datetime(2026,9,22,1,0,tzinfo=timezone.utc)
RESERVATION_HOURS=36+5/60


def assignment(index):
    if type(index) is not int or not 0<=index<8:raise ValueError('unregistered arm')
    group,offset=divmod(index,2)
    method=(('N','U'),('N','D'),('U','N'),('D','N'))[group][offset]
    return dict(index=index,topology_seed=419+group,optimizer_seed=200101+group,
                proposal_seed=201101+group,method=method,seconds=14400)


def enough_time(arms,now=None):
    now=now or datetime.now(timezone.utc)
    return (DEADLINE-now).total_seconds()>=arms*14400+1800


def decision(rows):
    if len(rows)!=4 or {r['assignment']['index'] for r in rows}!=set(range(4)):
        raise ValueError('incomplete first wave')
    families={}
    for group,method in enumerate(('U','D')):
        pair={r['method']:r for r in rows if r['assignment']['topology_seed']==419+group}
        if set(pair)!={'N',method} or any(r['status']!='success' for r in pair.values()):
            raise ValueError('invalid pair')
        for key in ('base_hash',):
            if len({r['identity'][key] for r in pair.values()})!=1:raise ValueError('paired bases differ')
        if len({r['initial_screen']['arrays']['candidates']['sha256'] for r in pair.values()})!=1:
            raise ValueError('paired starting pools differ')
        q=pair[method]['proposal']
        if q['evaluations']!=8192 or q['generations']!=256:raise ValueError('incomplete proposals')
        delta=pair[method]['loss']-pair['N']['loss']
        families[method]=dict(run=delta<=.02,candidate_minus_native=delta,
            reason='eligible for fresh replication' if delta<=.02 else 'harm gate rejected')
    return dict(families=families,promotion_authorized=False,
                statistical_significance_established=False)
