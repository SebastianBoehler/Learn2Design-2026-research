"""A radius-floor rejection must leave native continuation time for new points."""
import json

import jax
import jax.numpy as jnp
import numpy as np

from lab.final_round_sg import geometry
from lab.final_round_sg.model import Model
from lab.final_round_sg.policy import Policy
from lab.tests.test_final_round_sg_policy import native, objective


def run_floor_event(tmp_path):
    obj = objective(tmp_path/'objective')
    obj.warmup_vmap_value_aux(batch_size=2)
    obj.start_logging()
    algorithm = native()
    policy = Policy(tmp_path/'method-state',{},True)
    policy.thresholds = (0.,)
    policy.radius = geometry.MIN_RADIUS
    positions = jnp.array([[-.1,.2,.3],[.1,.2,.3]])
    moments, variances = jnp.ones_like(positions), jnp.ones_like(positions)*2
    archives = np.asarray(positions).copy()
    merits = np.full(2,np.inf)
    result = policy.boundary(obj,algorithm,positions,moments,variances,
        archives,merits,set(),jax.random.PRNGKey(123),0,2)
    record = json.loads((policy.directory/'event-00.json').read_text())
    return policy,record,result,(positions,moments,variances)


def test_rejected_floor_point_is_evaluated_once(tmp_path,monkeypatch):
    derivative = Model.derivative
    def wrong_prediction(self,*args,**kwargs):
        matrix,base = derivative(self,*args,**kwargs)
        matrix = matrix.copy()
        matrix[0] *= -1
        return matrix,base
    monkeypatch.setattr(Model,'derivative',wrong_prediction)
    policy,record,result,original = run_floor_event(tmp_path)
    assert policy.models == policy.trials == 1
    assert policy.accepted == 0 and record['steps'][0]['actual_gain'] < 0
    assert record['steps'][0]['termination_reason'] == 'minimum_radius_rejection'
    for after,before in zip(result,original):
        np.testing.assert_array_equal(after,before)


def test_no_proposal_at_floor_stops_without_physical_trial(tmp_path,monkeypatch):
    monkeypatch.setattr(geometry,'solve',lambda *args:(None,{'status':2}))
    policy,record,result,original = run_floor_event(tmp_path)
    assert policy.models == 1 and policy.trials == 0
    assert record['steps'][0]['termination_reason'] == 'minimum_radius_without_proposal'
    for after,before in zip(result,original):
        np.testing.assert_array_equal(after,before)


def test_accepted_floor_proposals_continue_from_changed_parent(tmp_path):
    policy,record,_,_ = run_floor_event(tmp_path)
    assert policy.models == policy.trials == policy.accepted == 4
    assert all(step['accepted'] for step in record['steps'])
    assert all('termination_reason' not in step for step in record['steps'])
    with np.load(policy.directory/'event-00.npz') as arrays:
        points = [arrays[f'call_{step["trial_call"]}_x'] for step in record['steps']]
        assert all(not np.array_equal(a,b) for a,b in zip(points,points[1:]))
