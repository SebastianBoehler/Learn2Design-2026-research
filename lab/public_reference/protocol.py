"""Frozen six-run public recipe comparison; no automatic promotion."""
EXPERIMENT = 'EXP-092-public-reference-reproduction'
TOPOLOGIES = (377, 378, 379, 380, 381, 382)
SECONDS = 14400
ORDERS = {377: ('rank4', 'control', 'rank14'), 378: ('control', 'rank14', 'rank4'),
          379: ('rank14', 'rank4', 'control'), 380: ('control', 'rank4', 'rank14'),
          381: ('rank4', 'control'), 382: ('control', 'rank4')}
EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'
GPU = 'NVIDIA A100-PCIE-40GB'
RANK4_METHODS = ('rank4', 'rank4_fixed_lr', 'rank4_current_selection')
METHODS = ('control', 'rank4', 'rank14', 'rank4_fixed_lr', 'rank4_current_selection')


def seeds(t):
    if t not in TOPOLOGIES:
        raise ValueError('unregistered topology')
    return 92101 + TOPOLOGIES.index(t), 92201 + TOPOLOGIES.index(t)


def allowed_methods(topology):
    return (ORDERS[topology]
            + (('rank4_fixed_lr',) if topology in (377, 379) else ())
            + (('rank4_current_selection',) if topology in (377, 379, 380) else ()))
