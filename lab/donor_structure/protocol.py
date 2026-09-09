"""Frozen short-prefix initial-donor correlation diagnostic."""
EXPERIMENT = 'EXP-103-initial-donor-structure'
TOPOLOGIES = (377, 379)
METHODS = ('intact', 'scrambled')
ORDERS = {377: ('intact', 'scrambled'), 379: ('scrambled', 'intact')}
SECONDS = 1500
SCHEDULE_SECONDS = 14400
ARM_WALL_SECONDS = 2100
RUNNER_WALL_SECONDS = 8580
EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'
GPU = 'NVIDIA A100-PCIE-40GB'
THRESHOLDS = (0.2, 0.5, 1.0, 2.0)


def seeds(topology):
    if topology not in TOPOLOGIES:
        raise ValueError('unregistered topology')
    return {377: (92101, 92201, 103201), 379: (92103, 92203, 103203)}[topology]
