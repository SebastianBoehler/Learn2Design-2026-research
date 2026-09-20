"""Frozen EXP123 finite assignments and diagnostic perturbation scale."""
from pathlib import Path
from lab.probe_allocation.protocol import ROOT,PACKAGES,LIMIT,NOMINAL

HERE = Path(__file__).resolve().parent
RUN_DIR = ROOT/'run_data/exp123'
PREFIX = 'exp123-gentle-refinement-'
FRESH_SEEDS = (408,409,410)
PRIOR_PATH = 'lab/gentle_refinement/prior.json'
REFINED_METHODS = ('D','R')
PERTURBATION = 1.0157683625691196e-15


def assignments(index):
    table = [('R','D',406,3600),('N','N',406,14400),
        ('D','N',408,14400),('N','D',408,14400),('D','R',408,14400),('S','D',408,14400),
        ('N','D',409,14400),('D','N',409,14400),('R','D',409,14400),('D','S',409,14400),
        ('D','N',410,14400),('N','D',410,14400)]
    if not 0<=index<len(table):
        raise ValueError('unknown block')
    first,second,seed,seconds = table[index]
    optimizer = 150102 if seed==406 else 160101+seed-408
    return {lane:dict(method=method,topology_seed=seed,optimizer_seed=optimizer,
        proposal_seed=optimizer,stop_seconds=seconds)
        for lane,method in zip(('a','b'),(first,second),strict=True)}
