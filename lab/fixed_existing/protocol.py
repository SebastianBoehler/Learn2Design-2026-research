"""One authorized four-hour U420 diagnostic; no follow-up allocations."""
from datetime import datetime,timezone
from pathlib import Path
from lab.cma_population.protocol import (WHEEL,WHEEL_SHA,CMA_VERSION,GENERATIONS,
    ISLANDS,POPULATION,SIGMA,PROPOSAL_LIMIT,SCIENCE_LIMIT)
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'run_data/fixed-existing'
EXPERIMENT='FIXED-EXISTING-003'
RESERVATION_HOURS=4+40/60
DEADLINE=datetime(2026,9,22,8,0,tzinfo=timezone.utc)  #16:00Shanghai latest full-run ceiling
BASELINE_SOURCE='3e0a0f024858399cd55fafc9728aba9a4896cc3562ba3b53ea4c3f7f8e063138'
BASELINE_JOB='2902208'


def assignment(index):
    if type(index) is not int or index!=0:raise ValueError('unregistered arm')
    return dict(index=0,method='U',topology_seed=420,optimizer_seed=200102,
                proposal_seed=201102,seconds=14400)


def enough_time(now=None):
    return (DEADLINE-(now or datetime.now(timezone.utc))).total_seconds()>=4*3600+1800
