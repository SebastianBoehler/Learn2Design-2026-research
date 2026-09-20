"""EXP124 finite schedule; numeric candidates require the prior-use gate."""
from pathlib import Path
from lab.probe_allocation.protocol import ROOT, PACKAGES, LIMIT, NOMINAL, PUBLIC

HERE = Path(__file__).resolve().parent
RUN_DIR = ROOT / 'run_data/exp124'
PREFIX = 'exp124-correlated-proposals-'
FRESH_SEEDS = (411, 412, 413, 414)
PRIOR_PATH = 'lab/correlated_proposals/prior.json'
REFINED_METHODS = ('R',)


def assignments(index):
    diagnostics = [('N', 'N', 3), ('C', 'Q', 3), ('N', 'C', 8), ('Q', 'N', 8)]
    full = [('C', 'N', 411), ('N', 'C', 411), ('S', 'R', 411),
            ('N', 'C', 412), ('C', 'N', 412), ('R', 'S', 412),
            ('C', 'N', 413), ('S', 'R', 413), ('N', 'C', 414), ('R', 'S', 414)]
    if not 0 <= index < 14:
        raise ValueError('unregistered block')
    if index < 4:
        first, second, public = diagnostics[index]
        topology, optimizer = PUBLIC[public]
        proposal, seconds = optimizer, 1800
    else:
        first, second, topology = full[index - 4]
        optimizer, proposal, seconds = 170101 + topology - 411, 171101 + topology - 411, NOMINAL
    return {lane: dict(method=method, topology_seed=topology, optimizer_seed=optimizer,
                       proposal_seed=proposal, stop_seconds=seconds)
            for lane, method in zip(('a', 'b'), (first, second), strict=True)}


def required_seconds(index):
    if not 0 <= index < 14:
        raise ValueError('unregistered block')
    if index in (4, 10):
        return (6 if index == 4 else 4) * (NOMINAL + 900) + 900
    return (1800 if index < 4 else NOMINAL) + 1500
