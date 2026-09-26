"""Origin admission protects coverage without inventing scores or provenance."""
import numpy as np
import pytest
from lab.next_search.selection import select, ORIGINS, INPUT_COUNTS, START_QUOTAS, POOL_QUOTAS


def population():
    rng = np.random.default_rng(92)
    x = rng.normal(size=(9216, 5))
    origin = np.repeat(ORIGINS, INPUT_COUNTS)
    # The strongest origin would crowd every other origin out of a global top1024.
    merit = np.where(origin == 0, -100., 10.+origin) + np.arange(len(x))*1e-6
    bounds = np.array([[-2., 0., -10., 0., 0.], [2., 1., 10., 100., 1000.]])
    return x, merit, origin, bounds


def test_quotas_survive_raw_merit_crowdout_without_changing_inputs():
    args = population(); before = [a.copy() for a in args]
    x, merit, origin, _ = args
    assert np.all(origin[np.argsort(merit)[:1024]] == 0)
    chosen = select(*args)
    for got, expected in zip(args, before, strict=True):
        np.testing.assert_array_equal(got, expected)
    assert [sum(chosen['selected_origins'] == k) for k in ORIGINS] == list(START_QUOTAS)
    assert [sum(chosen['pool_origins'] == k) for k in ORIGINS] == list(POOL_QUOTAS)
    assert chosen['selected_origins'].tolist() == list(ORIGINS)*3+[-1]
    assert len(np.unique(chosen['selected_indices'])) == 16
    assert len(np.unique(chosen['pool_indices'])) == 1024
    assert np.isin(chosen['selected_indices'], chosen['pool_indices']).all()
    np.testing.assert_array_equal(chosen['pool_origins'], origin[chosen['pool_indices']])
    assert np.all(np.diff(merit[chosen['pool_indices']]) >= 0)


def test_native_scaled_coordinate_metric_and_best_point_are_preserved():
    x, merit, origin, bounds = population()
    chosen = select(x, merit, origin, bounds)
    for label, count in zip(ORIGINS, START_QUOTAS, strict=True):
        indices = np.flatnonzero(origin == label)
        indices = indices[np.argsort(merit[indices], kind='stable')][:64]
        metric = (x[indices]-bounds[0])/(bounds[1]-bounds[0])
        selected = [0]
        while len(selected) < count:
            distance = np.linalg.norm(metric[:, None]-metric[selected][None], axis=2).min(axis=1)
            distance[selected] = -np.inf
            selected.append(int(np.argmax(distance)))
        np.testing.assert_array_equal(chosen['selected_indices'][chosen['selected_origins'] == label], indices[selected])


def test_exact_duplicates_keep_first_finite_provenance_and_are_not_selected_twice():
    x, merit, origin, bounds = population()
    native = 0; duplicate = 1024
    x[duplicate] = x[native]; merit[duplicate] = -1000.
    chosen = select(x, merit, origin, bounds)
    assert duplicate not in chosen['pool_indices']
    assert native in chosen['pool_indices']
    assert len(np.unique(x[chosen['pool_indices']], axis=0)) == 1024
    # An invalid first observation cannot suppress a later finite observation.
    merit[native] = np.inf
    chosen = select(x, merit, origin, bounds)
    assert duplicate in chosen['pool_indices'] and native not in chosen['pool_indices']


def test_merit_ties_use_original_order_and_deterministic_distance_ties():
    x, merit, origin, bounds = population()
    merit[:] = 1.
    a, b = select(x, merit, origin, bounds), select(x, merit, origin, bounds)
    for key in a:
        np.testing.assert_array_equal(a[key], b[key])
    for label in ORIGINS:
        assert a['selected_indices'][a['selected_origins'] == label][0] == np.flatnonzero(origin == label)[0]


def test_origin_shortfall_fails_instead_of_donating_quota():
    x, merit, origin, bounds = population()
    indices = np.flatnonzero(origin == 2)
    merit[indices[191:]] = np.inf
    with pytest.raises(ValueError, match='origin 2'):
        select(x, merit, origin, bounds)


@pytest.mark.parametrize('problem', ['labels', 'bounds', 'nonfinite', 'incomplete'])
def test_invalid_contract_rejected(problem):
    x, merit, origin, bounds = population()
    if problem == 'labels':
        origin[0] = 0
    elif problem == 'bounds':
        bounds[1, 0] = bounds[0, 0]
    elif problem == 'nonfinite':
        x[0, 0] = np.nan
    else:
        x, merit, origin = x[:-1], merit[:-1], origin[:-1]
    with pytest.raises(ValueError):
        select(x, merit, origin, bounds)
