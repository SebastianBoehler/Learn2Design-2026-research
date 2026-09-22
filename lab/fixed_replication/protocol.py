"""Two fresh matched comparisons; no changes to the running predecessor."""
from datetime import datetime, timezone
from pathlib import Path
from lab.cma_population.protocol import (WHEEL,WHEEL_SHA,CMA_VERSION,GENERATIONS,
    ISLANDS,POPULATION,SIGMA,PROPOSAL_LIMIT,SCIENCE_LIMIT,FOLLOWUP_LIMIT)
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'run_data/fixed-replication'
EXPERIMENT='FIXED-REPLICATION-002'
DEADLINE=datetime(2026,9,22,4,0,tzinfo=timezone.utc)  # noon Shanghai, queue tolerance
RESERVATION_HOURS=18  # one8:35 pair, two4:35 arms, three5min probes
PREDECESSOR_SOURCE='3e0a0f024858399cd55fafc9728aba9a4896cc3562ba3b53ea4c3f7f8e063138'
PREDECESSOR_JOB='2902214'
PREDECESSOR_ROOT='/mnt/lustre/work/gehler/gfh527/learn2design/proposal-followup-20260921-075618-3e0a0f02'


def assignment(index):
    if type(index) is not int or not 0<=index<4:raise ValueError('unregistered arm')
    group,offset=divmod(index,2)
    return dict(index=index,topology_seed=423+group,optimizer_seed=200105+group,
        proposal_seed=201105+group,method=('N','U')[offset],seconds=14400)


def lane_indices(lane):
    if type(lane) is not int or lane not in (0,1,2):raise ValueError('unregistered lane')
    return ((0,1),(2,),(3,))[lane]


def enough_time(arms,now=None):
    return (DEADLINE-(now or datetime.now(timezone.utc))).total_seconds()>=arms*14400+1800


def paired(rows):
    if len(rows)!=2:raise ValueError('incomplete pair')
    a,b=sorted(rows,key=lambda r:r['assignment']['index'])
    if (a['method'],b['method'])!=('N','U'):raise ValueError('methods differ')
    for key in ('topology_seed','optimizer_seed','proposal_seed','seconds'):
        if a['assignment'][key]!=b['assignment'][key]:raise ValueError('pair assignment differs')
    if a['identity']['base_hash']!=b['identity']['base_hash']:raise ValueError('pair base differs')
    if a['initial_screen']['arrays']['candidates']['sha256']!=b['initial_screen']['arrays']['candidates']['sha256']:
        raise ValueError('pair initial pool differs')
    return dict(topology_seed=a['assignment']['topology_seed'],native=a['loss'],fixed=b['loss'],
                fixed_minus_native=b['loss']-a['loss'],promotion_authorized=False)
