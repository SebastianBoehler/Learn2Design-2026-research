"""fused_runner glue for the zero-shot arms (Oct 23): flags, algorithm choice, top-design dump.

Every flag defaults to S2fTX's behaviour; with all defaults fused_runner builds plain S2fTX (not
ZeroShot) and adds no result.json keys.
"""
from __future__ import annotations

import hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZS_SOURCES = ('zero_shot.py', 'zs_samplers.py', 'zs_audition.py', 'zs_deflate.py', 'zs_cli.py')
TOP_MIN_U = 0.05  # RMS u-distance between dumped designs (= s2ft_base.LINEAGE_MIN_U)


def add_args(ap):
    g = ap.add_argument_group('zero-shot arms (defaults = S2fTX)')
    g.add_argument('--start-sampler', default='uniform', choices=['uniform', 'physics', 'structure', 'resonant'])
    g.add_argument('--screen-scale', type=int, default=1, help='screen pool = scale x 1024 rows')
    g.add_argument('--natives', type=int, default=16, help='diverse natives kept from the screen')
    g.add_argument('--screen-cap', type=float, default=0.25, help='budget fraction the wide screen may use')
    g.add_argument('--dedup', default=None, choices=['mlsl'], help='MLSL dedup before rungs and admission (Z4)')
    g.add_argument('--deflate', action='store_true', help='basin deflation + archive commit (Z5)')
    g.add_argument('--deflate-sigma', type=float, default=0.03)
    g.add_argument('--deflate-height', type=float, default=1.0)
    g.add_argument('--deflate-patience', type=float, default=0.03)
    g.add_argument('--deflate-min-steps', type=int, default=50)
    g.add_argument('--allow-own-topology', action='store_true',
                   help="keep library entries of the target's own C4 orbit (self-generated libraries, Z2)")
    g.add_argument('--native-slots', type=int, default=0,
                   help='chains reserved for the best natives; the library walk fills the rest (mixed pools, H2H)')
    g.add_argument('--dump-top', type=int, default=0, help='write top_designs.json with the best N distinct designs')


def zs_kwargs(a) -> dict:
    return dict(start_sampler=a.start_sampler, screen_scale=a.screen_scale, natives=a.natives, dedup=a.dedup,
                deflate=a.deflate, allow_own_topology=a.allow_own_topology, native_slots=a.native_slots)


def make_algorithm(a, base_kwargs: dict):
    """(algorithm, result.json extra dict or None)."""
    from zero_shot import ZeroShot, zero_shot_active
    from s2ftx import S2fTX
    kw = zs_kwargs(a)
    if not zero_shot_active(**kw):
        return S2fTX(**base_kwargs), None
    alg = ZeroShot(**kw, screen_cap=a.screen_cap, deflate_sigma=a.deflate_sigma, deflate_height=a.deflate_height,
                   deflate_patience=a.deflate_patience, deflate_min_steps=a.deflate_min_steps, **base_kwargs)
    h = hashlib.sha256()
    for p in ZS_SOURCES:
        h.update(p.encode()); h.update((HERE / p).read_bytes())
    return alg, dict(alg.config(), sources_sha256=h.hexdigest())


def top_designs(objective, n: int, min_u: float = TOP_MIN_U) -> list:
    """Best n feasible logged designs (bounded), pairwise RMS u-distance >= min_u."""
    import numpy as np
    import jax.numpy as jnp
    L, F, P = objective.loss_history, objective.is_feasible_history, objective.params_history
    rows = []
    for i in range(min(len(L), len(F), len(P))):
        if L[i] is None or F[i] is None:
            continue
        l, f = np.atleast_1d(np.asarray(L[i], float)), np.atleast_1d(np.asarray(F[i], bool))
        if len(l) != len(f):
            continue
        for j in np.flatnonzero(f & np.isfinite(l)):
            rows.append((float(l[j]), i, int(j)))
    rows.sort()
    b = np.asarray(objective.bounds, float)
    lb, span = b[0], b[1] - b[0]
    out, us = [], []
    for loss, i, j in rows:
        if len(out) >= n:
            break
        p = np.asarray(P[i], float)
        z = p[j] if p.ndim == 2 else p
        x = np.asarray(objective._map_unbounded_to_bounded(jnp.asarray(z)), float)
        u = (x - lb) / span
        if all(np.sqrt(np.mean((u - q) ** 2)) >= min_u for q in us):
            out.append(dict(loss=loss, x=x.tolist())); us.append(u)
    return out


def dump_top(objective, n: int, out: Path, topology_seed: int) -> dict:
    designs = top_designs(objective, n)
    keys = [f"{repr(p[0])}|{repr(p[1])}" for p in objective.optimization_pairs]
    doc = dict(topology=str(objective.problem_spec['params']['topology']), topology_seed=topology_seed,
               keys=keys, designs=designs)
    (Path(out) / 'top_designs.json').write_text(json.dumps(doc))
    return dict(n=len(designs), best=designs[0]['loss'] if designs else None, file='top_designs.json')
