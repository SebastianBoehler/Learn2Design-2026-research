"""EXP-090: one prospective topology, fixed equal-time continuation arms."""
EXPERIMENT = 'EXP-091-local-versus-wide-exploration'
TOPOLOGIES = (376,)
PREFIX_SECONDS = 720
TAIL_SECONDS = 2400
BRANCH_SIGMAS = (0., .02, .05, .1)
EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'
GPU = 'NVIDIA A100-PCIE-40GB'


def seeds(t):
    if t not in TOPOLOGIES:
        raise ValueError('unregistered topology')
    return 91101, 91201, 91301


def arms(t):
    seeds(t)
    return ('wide', 'local')
