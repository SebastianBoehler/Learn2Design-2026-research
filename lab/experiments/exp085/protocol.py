"""Frozen profile, not a performance-selection tournament."""
EXPERIMENT = 'EXP-085R-isolated-parallel-depth-profile'
SIZES = (1, 2, 4, 8)
TOPOLOGIES = (350, 351)
SECONDS = 480
EXPECTED_EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'
GPU_KIND = 'NVIDIA A100-PCIE-40GB'


def tasks():
    return [(t, n) for i, t in enumerate(TOPOLOGIES) for n in (SIZES if i == 0 else SIZES[::-1])]


def task_id(t, n):
    if (t, n) not in tasks():
        raise ValueError('outside profile matrix')
    return f'exp085-t{t}-n{n}'
