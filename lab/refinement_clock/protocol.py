"""Finite assignments; no data-dependent method invention or reserved seeds."""
from pathlib import Path
from lab.probe_allocation.protocol import ROOT,PACKAGES,LIMIT,NOMINAL,ZIP_SHA,ZIP_PATH

HERE = Path(__file__).resolve().parent
RUN_DIR = ROOT/'run_data/exp122'
PREFIX = 'exp122-refinement-clock-'
FRESH_SEEDS = (405,406,407)
PRIOR_PATH = 'lab/refinement_clock/prior.json'
REFINED_METHODS = ('R','F')
BLOCKS = 13


def assignments(index):
    table = {0:('R','R',402,600),1:('F','F',402,600),
        2:('R','R',402,14400),3:('F','F',402,14400),
        4:('F','R',405,14400),5:('R','F',406,14400),
        6:('F','S',405,14400),7:('S','F',406,14400),
        8:('F','N',405,14400),9:('N','F',406,14400),
        10:('F','R',407,14400),11:('S','F',407,14400),12:('F','N',407,14400)}
    if index not in table:
        raise ValueError('unregistered EXP122 block')
    first,second,topology,seconds = table[index]
    optimizer = 130101 if topology==402 else {405:150101,406:150102,407:150103}[topology]
    return {lane:dict(method=method,topology_seed=topology,optimizer_seed=optimizer,
        proposal_seed=optimizer,stop_seconds=seconds)
        for lane,method in zip(('a','b'),(first,second),strict=True)}
