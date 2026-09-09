"""Frozen six-run public recipe comparison; no automatic promotion."""
EXPERIMENT = 'EXP-092-public-reference-reproduction'
TOPOLOGIES = (377, 378, 379, 380, 381, 382, 383, 384)
SECONDS = 14400
ORDERS = {377: ('rank4', 'control', 'rank14'), 378: ('control', 'rank14', 'rank4'),
          379: ('rank14', 'rank4', 'control'), 380: ('control', 'rank4', 'rank14'),
          381: ('rank4', 'control'), 382: ('control', 'rank4'),
          383: ('rank4',), 384: ('rank4',)}
EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'
GPU = 'NVIDIA A100-PCIE-40GB'
EXP104_LATEST_START = '2026-09-08T21:00:00+02:00'
RANK4_METHODS = ('rank4', 'rank4_fixed_lr', 'rank4_current_selection', 'rank4_logit_diversity')
METHODS = ('control', 'rank4', 'rank14', 'rank4_fixed_lr', 'rank4_current_selection',
           'rank4_logit_diversity')
SELECTION_REPEAT_ORDERS = {377: ('rank4_current_selection', 'rank4'),
                           379: ('rank4', 'rank4_current_selection')}
GEOMETRY_REPEAT_ORDERS = {377: ('rank4_logit_diversity', 'rank4'),
                          379: ('rank4', 'rank4_logit_diversity')}
FRESH_BASES = {
    383: 'c681b603d50cb402c92e1f686923ceea69f61869c67e9eb02aedd85114fa70cd',
    384: '0ace3154f664887880ead0b4fb74119265470944f56feba094a5f2957af0281c',
}


FRESH_GEOMETRY_ORDERS = {383: ('rank4_logit_diversity', 'rank4'),
                         384: ('rank4', 'rank4_logit_diversity')}


def run_methods(topology, method=None, selection_repeat=False, geometry_repeat=False,
                fresh_geometry_repeat=False):
    if fresh_geometry_repeat:
        if (selection_repeat or geometry_repeat or method is not None
                or topology not in FRESH_GEOMETRY_ORDERS):
            raise ValueError('unregistered fresh geometry repeat')
        return FRESH_GEOMETRY_ORDERS[topology]
    if geometry_repeat:
        if selection_repeat or method is not None or topology not in GEOMETRY_REPEAT_ORDERS:
            raise ValueError('unregistered geometry repeat')
        return GEOMETRY_REPEAT_ORDERS[topology]
    if selection_repeat:
        if method is not None or topology not in SELECTION_REPEAT_ORDERS:
            raise ValueError('unregistered selection repeat')
        return SELECTION_REPEAT_ORDERS[topology]
    methods = ORDERS[topology] if method is None else (method,)
    if any(m not in allowed_methods(topology) for m in methods):
        raise ValueError('unregistered method')
    return methods


def seeds(t):
    if t not in TOPOLOGIES:
        raise ValueError('unregistered topology')
    return 92101 + TOPOLOGIES.index(t), 92201 + TOPOLOGIES.index(t)


def allowed_methods(topology):
    return (ORDERS[topology]
            + (('rank4_fixed_lr',) if topology in (377, 379) else ())
            + (('rank4_current_selection',) if topology in (377, 379, 380) else ())
            + (('rank4_logit_diversity',)
               if topology in GEOMETRY_REPEAT_ORDERS or topology in FRESH_BASES else ()))
