"""Load the exact submitted N policy, or a coordinate-map variant of it.

N's donor transplant maps bounded starts to logit space with a 1e-12 clip, so a
donor coordinate at a bound gets |z|~27.6 and Adam can no longer move it.
'loose' clips at 1e-4 (|z|<=9.2).  'triangle' additionally maps tuning/angle
coordinates through a reflecting triangle wave (constant slope, never saturates,
continuous at the bounds).  A sawtooth wrap would be discontinuous: the simulated
phase is 2*tuning*n*cos(alpha), so beamsplitter tunings are not 180-degree periodic.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from types import ModuleType

TIGHT = '1e-12, 1.0 - 1e-12'
SPACE_MODE = ('            obj.set_space_mode(True, unit_mapping=jax.nn.sigmoid, '
              'inverse_unit_mapping=_tight_inv)')
TO_UNBOUNDED = '                return jnp.log(u / (1.0 - u))\n\n        # --- resume fast path'

TRIANGLE_SPACE = '''            from lab.r3_replay.variants import triangle_maps
            _fwd, _inv, _to_z = triangle_maps(obj)
            obj.set_space_mode(True, unit_mapping=_fwd, inverse_unit_mapping=_inv)'''
TRIANGLE_TO_Z = ('                return _to_z(u)\n\n        # --- resume fast path')

VARIANTS = ('N', 'loose', 'triangle', 'sqz10', 'sqzloose')


def triangle_maps(obj, clip=1e-4, scale=0.25):
    """Elementwise maps over the full parameter vector (Objective vmaps batches)."""
    import jax
    import jax.numpy as jnp
    import numpy as np
    props = [q[1] if isinstance(q[0], str) else q[0][1] for q in obj.optimization_pairs]
    mask = jnp.asarray(np.array([p in ('tuning', 'angle') for p in props]))

    def forward(z):
        t = scale * z
        tri = jnp.abs(t - 2.0 * jnp.floor(t / 2.0) - 1.0)  # u(0)=1, u(1/scale)=0
        return jnp.where(mask, tri, jax.nn.sigmoid(z))

    def inverse(u):
        c = jnp.clip(u, clip, 1.0 - clip)
        return jnp.where(mask, (1.0 - jnp.clip(u, 0.0, 1.0)) / scale, jnp.log(c / (1.0 - c)))

    return forward, inverse, inverse


def squeeze_maps(obj, clip=1e-12):
    """N's sigmoid/tight-logit maps, except squeezer db is pinned at its 10 dB bound."""
    import jax
    import jax.numpy as jnp
    import numpy as np
    props = [q[1] if isinstance(q[0], str) else q[0][1] for q in obj.optimization_pairs]
    pinned = jnp.asarray(np.array([p == 'db' for p in props]))

    def forward(z):
        return jnp.where(pinned, 1.0, jax.nn.sigmoid(z))

    def inverse(u):
        c = jnp.clip(u, clip, 1.0 - clip)
        return jnp.where(pinned, 0.0, jnp.log(c / (1.0 - c)))

    return forward, inverse, inverse


SQZ_SPACE = TRIANGLE_SPACE.replace('triangle_maps', 'squeeze_maps')
SQZ_LOOSE_SPACE = SQZ_SPACE.replace('squeeze_maps(obj)', 'squeeze_maps(obj, clip=1e-4)')


def source_for(original: str, variant: str) -> str:
    if variant not in VARIANTS:
        raise ValueError(f'unknown variant {variant!r}')
    if variant == 'N':
        return original
    if variant == 'sqz10':  # identical to N except the pinned squeezing level
        text = original
        for before, after in ((SPACE_MODE, SQZ_SPACE), (TO_UNBOUNDED, TRIANGLE_TO_Z)):
            if text.count(before) != 1:
                raise ValueError('sqz10 anchor differs: ' + before[:50])
            text = text.replace(before, after, 1)
        return text
    if original.count(TIGHT) != 2:
        raise ValueError('expected exactly two tight logit clips')
    text = original.replace(TIGHT, '1e-4, 1.0 - 1e-4')
    if variant == 'sqzloose':  # pinned 10 dB squeezing and unfrozen saturated coordinates
        for before, after in ((SPACE_MODE, SQZ_LOOSE_SPACE), (TO_UNBOUNDED, TRIANGLE_TO_Z)):
            if text.count(before) != 1:
                raise ValueError('sqzloose anchor differs: ' + before[:50])
            text = text.replace(before, after, 1)
        return text
    if variant == 'triangle':
        for before, after in ((SPACE_MODE, TRIANGLE_SPACE), (TO_UNBOUNDED, TRIANGLE_TO_Z)):
            if text.count(before) != 1:
                raise ValueError('triangle anchor differs: ' + before[:50])
            text = text.replace(before, after, 1)
    return text


def load(assets_dir: Path, variant: str):
    """Return an OptimizationAlgorithm equivalent to the submitted entry for 'N'.

    The N package's lab/reset_age modules are byte-identical to this repository's,
    so only its assets directory (source, dataset.h5, canonical_index.npz) is needed.
    """
    from jax import config
    config.update('jax_enable_x64', True)
    from lab.reset_age.algorithm import FreshAlgorithm
    from lab.reset_age.patch import source_text
    path = assets_dir.resolve() / 'rank4_compatible.py'
    original = path.read_text()
    text = source_for(source_text(original, False), variant)
    module = ModuleType('r3_replay_' + variant)
    module.__file__ = str(path)
    exec(compile(text, f'{path}:{variant}', 'exec'), module.__dict__)
    module.source_fork = dict(variant=variant, sha256=hashlib.sha256(text.encode()).hexdigest())
    return FreshAlgorithm(module)
