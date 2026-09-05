"""Frozen paired design; no promotion from this short diagnostic."""
EXPERIMENT = 'EXP-086-annealed-branching'
TOPOLOGIES = (370, 371)
PREFIX_SECONDS = 480
TAIL_SECONDS = 960
BRANCH_SIGMAS = (0., .02, .05, .1)
NOISE_SIGMAS = (0., .005, .02, .05)
EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'
GPU = 'NVIDIA A100-PCIE-40GB'


def seeds(t):
    i = TOPOLOGIES.index(t)
    return 87101 + i, 87201 + i, 87301 + i


def arms(t):
    return ('plain', 'annealed') if t == TOPOLOGIES[0] else ('annealed', 'plain')
