"""Real public-objective rescue, all-power feasibility, and local correction age."""
import json
from types import SimpleNamespace

import jax
import jax.numpy as jnp
import numpy as np
import pytest
from dfbench import ContinuousProblem, Objective

from lab.fifth_lane_method.algorithm import load, fork_text
from lab.fifth_lane_method.policy import Policy
from lab.fifth_lane_method.proposals import propose, insertions, coordinates
from lab.reset_age.state import CorrectionAge

jax.config.update('jax_enable_x64', True)


class Constrained(ContinuousProblem):
    optimization_pairs = [('laser', 'power'), ('mirror', 'tuning'), ('splitter', 'reflectivity')]

    @property
    def bounds(self):
        return jnp.array([[0., 0., 0.], [1., 1., 1.]])

    @property
    def power_thresholds(self):
        return dict(hard=1., soft=1., detector=1.)

    def to_spec(self):
        return dict(type='F5AnalyticConstraint', params={})

    def objective_function(self, x):
        return -x[0]-.5*x[1]-.2*x[2]

    def objective_function_aux(self, x):
        loss = self.objective_function(x)
        return loss, dict(sensitivity_loss=loss, penalty=jnp.maximum(x[0]-.501, 0.),
            is_feasible=x[0] <= .501, violations=jnp.zeros(3),
            power_values=dict(hard=jnp.array([x[0]/.501]), soft=jnp.array([.1]),
                              detector=jnp.array([.1])))


def produce_rescue_evidence(tmp_path, empty_archives=False):
    obj = Objective(Constrained(), max_time=30, unbounded=True,
        save=['batched_loss', 'batched_is_feasible', 'is_feasible'], verbose=0,
        checkpoint_dir=tmp_path/'objective', display_mode='log')
    for size in (1, 3):
        obj.warmup_vmap_value_aux(batch_size=size)
    obj.start_logging()
    age = CorrectionAge(3, True)
    age.advance(1)
    algorithm = SimpleNamespace(correction_age=age, _ws_index=None,
        best_feasible_loss_algo=float('inf'), b1=.9, b2=.999)
    policy = Policy(tmp_path/'state', {'fork_sha256':'analytic-F5'}, True)
    policy.thresholds = (0.,)
    X = jnp.array([[0., 0., 0.], [-2., -2., -2.], [-1., -1., -1.]])
    m, v = jnp.ones_like(X), jnp.ones_like(X)*2
    best_x = np.asarray(X).copy()
    best_merit = np.array([-.85, float('inf'), float('inf')]) if empty_archives else np.array([-.85, -.2026, -.4572])
    key = jax.random.PRNGKey(123)
    out_x, out_m, out_v = policy.boundary(obj, algorithm, X, m, v, best_x, best_merit, set(), key, 1, 3)
    assert policy.accepted == 2 and policy.trials == 7
    np.testing.assert_array_equal(out_x[0], X[0])
    np.testing.assert_array_equal(out_m[0], m[0])
    np.testing.assert_array_equal(out_v[0], v[0])
    slots = policy.pending['slots']
    np.testing.assert_array_equal(np.asarray(out_m)[slots], 0.)
    np.testing.assert_array_equal(np.asarray(out_v)[slots], 0.)
    np.testing.assert_array_equal(age.ages[slots], 0)
    record = json.loads((policy.directory/'event-00.json').read_text())
    assert record['incumbent_slot'] == 0 and record['sibling_points_identical']
    infeasible = [c['call'] for c in record['calls'] if not c['feasible']]
    assert infeasible and all(i['child_call'] not in infeasible for i in record['insertions'])
    assert all(i['new_parent_improvement'] for i in record['insertions'])
    with np.load(policy.directory/'event-00.npz') as arrays:
        np.testing.assert_array_equal(arrays['before_rng_key'], arrays['after_rng_key'])
        for call in record['calls']:
            prefix = f'call_{call["call"]}_'
            assert float(arrays[prefix+'loss']) == call['loss']
            assert float(arrays[prefix+'sensitivity']) == call['sensitivity']
            assert bool(arrays[prefix+'feasible']) == call['feasible']
            np.testing.assert_array_equal(arrays[prefix+'utilization'],
                np.concatenate([arrays[prefix+'power_'+g] for g in ('hard', 'soft', 'detector')]))
    correction = age.advance(2)
    gradient = jnp.ones_like(X)*.4
    moment = .9*out_m+.1*gradient
    variance = .999*out_v+.001*gradient*gradient
    update = .01*jnp.ones_like(X)
    policy.next_update(obj, algorithm, out_x-update, moment, variance, gradient, update,
                       2, correction, key, set(), best_x, best_merit)
    assert policy.report()['mechanism_executed'] and not policy.report()['pending_next_update']
    policy.finalize(obj)
    assert (policy.directory/'summary.json').is_file()


def test_real_rescue_preserves_incumbent_and_verifies_local_age_update(tmp_path):
    produce_rescue_evidence(tmp_path)


def test_archive_rescue_is_distinct_from_global_improvement():
    sample = dict(admitted=True, feasible=True, utilization=np.array([.3]),
                  loss=.1, call=0, x=np.zeros(2))
    assert insertions([sample], np.array([.1, .5, .7]), 0, 0)[0][0] == 2
    bad = dict(sample, utilization=np.array([1.01]), loss=-10.)
    assert insertions([bad], np.array([.1, .5, .7]), 0, 0) == []
    assert insertions([dict(sample, admitted=False)], np.array([.1, .5, .7]), 0, 0) == []


def test_proposals_respect_physical_bounds_and_do_not_duplicate_floor_points():
    points, descriptors = propose(np.array([-100., 100., .2]), Constrained.optimization_pairs, 0)
    assert np.isfinite(points).all() and len(points) == len(descriptors)
    assert len({p.tobytes() for p in points}) == len(points)
    moved = [d for d in descriptors if d['kind'] == 'physical_coordinate']
    assert all(1e-12 <= d['normalized_after'] <= 1-1e-12 for d in moved)
    selected = set()
    properties = ['power']*10+['tuning']*8+['reflectivity']*8
    for event in range(4):
        selected.update(coordinates(properties, event))
    assert set(range(10)) <= selected


def test_source_fork_and_instance_controls(tmp_path):
    from pathlib import Path
    reference = Path('run_data/exp092/reference/rank4_compatible.py')
    text = fork_text(reference.read_text())
    assert 'CorrectionAge(B, corrected=True)' in text
    algorithm = load(reference)
    assert algorithm.module.source_fork['method'] == 'F5'
    assert algorithm.module.source_fork['correction_age_enabled']
    with pytest.raises(ValueError, match='explicit evidence'):
        algorithm.optimize(SimpleNamespace())
    algorithm.set_evidence_directory(tmp_path/'state')
    algorithm.set_qualification_mode()
    assert algorithm.get_execution_evidence()['qualification']
    (tmp_path/'state').mkdir()
    with pytest.raises(FileExistsError, match='must be new'):
        algorithm.optimize(SimpleNamespace())
    with pytest.raises(ValueError, match='source differs'):
        fork_text(reference.read_text()+'\n')
