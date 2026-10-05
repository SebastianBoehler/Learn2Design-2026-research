"""Real public Objective/JAX mechanics, insertion lineage and native next update."""
from types import SimpleNamespace
import json

import jax
import jax.numpy as jnp
import numpy as np
import pytest
from dfbench import ContinuousProblem, Objective

from lab.experiment_scoring import endpoint, objective_trace
from lab.final_round_sg.policy import Policy
from lab.final_round_sg.model import Model
from lab.final_round_sg import records
from lab.final_round_sg.algorithm import load
from lab.reset_age.state import CorrectionAge

jax.config.update('jax_enable_x64',True)


class AnalyticPhysics(ContinuousProblem):
    optimization_pairs = [('laser','power'),('mirror','tuning'),('splitter','reflectivity')]

    @property
    def bounds(self):
        return jnp.array([[0.,0.,0.],[1.,1.,1.]])

    @property
    def power_thresholds(self):
        return dict(hard=1.,soft=1.,detector=1.)

    def to_spec(self):
        return dict(type='AnalyticSGMechanics',params={})

    def objective_function(self,x):
        return -2*x[0]-x[1]-.1*x[2]

    def objective_function_aux(self,x):
        loss = self.objective_function(x)
        powers = dict(hard=jnp.array([.1+.1*x[0]]),soft=jnp.array([.05+.01*x[1]]),
                      detector=jnp.array([.1+.03*x[2]]))
        return loss,dict(sensitivity_loss=loss,penalty=jnp.array(0.),is_feasible=jnp.array(True),
                         power_values=powers,violations=jnp.zeros(3))


def objective(tmp_path):
    return Objective(AnalyticPhysics(),max_time=30,unbounded=True,
        save=['batched_loss','batched_is_feasible','is_feasible'],verbose=0,
        checkpoint_dir=tmp_path,display_mode='log')


def native():
    return SimpleNamespace(correction_age=CorrectionAge(2,False),_ws_index=None,
        best_feasible_loss_algo=float('inf'),b1=.9,b2=.999,eps=1e-8,
        phase_log=[],_chain_hist=[],_donor_cycle=0)


def test_real_objective_derivatives_trial_insertion_and_inherited_global_clock(tmp_path):
    obj = objective(tmp_path/'objective')
    obj.warmup_vmap_value_aux(batch_size=2)
    obj.start_logging()
    algorithm = native()
    policy = Policy(tmp_path/'method-state',{'fork_sha256':'analytic-mechanics'},True)
    policy.thresholds = (0.,)  # mechanics fixture only; production thresholds are tested separately
    X = jnp.array([[-.1,.2,.3],[.1,.2,.3]])
    m,v = jnp.ones_like(X),jnp.ones_like(X)*2
    best_x,best_merit = np.asarray(X).copy(),np.full(2,np.inf)
    key = jax.random.PRNGKey(123)
    out_X,out_m,out_v = policy.boundary(obj,algorithm,X,m,v,best_x,best_merit,set(),key,0,2)
    evidence = policy.report()
    assert evidence['mechanism_executed'] and evidence['actual_models'] > 0
    assert evidence['actual_trials'] > 0 and evidence['accepted'] > 0
    slot = policy.pending['slot']
    other = 1-slot
    np.testing.assert_array_equal(out_X[other],X[other])
    np.testing.assert_array_equal(out_m[other],m[other])
    np.testing.assert_array_equal(out_v[other],v[other])
    np.testing.assert_array_equal(out_m[slot],0)
    np.testing.assert_array_equal(out_v[slot],0)
    assert algorithm.correction_age.global_step == 0
    assert np.isfinite(endpoint(objective_trace(obj),budget_seconds=30)['score'])
    record = json.loads((policy.directory/'event-00.json').read_text())
    assert all(s['accepted'] for s in record['steps'] if 'trial_call' in s)
    assert record['steps'][0]['lp']['constraints'] == 3
    with np.load(policy.directory/'event-00.npz') as arrays:
        np.testing.assert_array_equal(arrays['before_rng_key'],arrays['after_rng_key'])
    gradient = jnp.ones_like(X)*.4
    moment = algorithm.b1*out_m+(1-algorithm.b1)*gradient
    variance = algorithm.b2*out_v+(1-algorithm.b2)*gradient*gradient
    correction = algorithm.correction_age.advance(1)
    update = jnp.ones_like(X)*.01
    policy.next_update(obj,algorithm,out_X-update,moment,variance,gradient,update,1,correction,key,set(),best_x,best_merit)
    assert policy.report()['next_updates'][0]['next_update_verified']
    assert not policy.report()['pending_next_update']
    policy.finalize(obj)
    assert (policy.directory/'summary.json').is_file()


def test_public_raw_getter_lifecycle_remains_enforced(tmp_path):
    obj = objective(tmp_path)
    with pytest.raises(RuntimeError,match='start_logging'):
        Model(obj,np.asarray(obj.bounds),obj.power_thresholds)


def test_science_schedule_is_not_rescaled_and_exhaustion_only_skips_sg(tmp_path):
    science = Policy(tmp_path/'science',{},False)
    mechanics = Policy(tmp_path/'mechanics',{},True)
    assert science.thresholds == (7200.,10800.,12960.)
    assert mechanics.thresholds == (30.,60.,90.)
    science.spent = 181.
    obj = SimpleNamespace(time_elapsed=7201.)
    X=m=v=np.array([[1.]])
    result = science.boundary(obj,None,X,m,v,None,None,None,None,0,1)
    assert all(a is X for a in result)
    assert science.next_event == 3 and len(science.skipped) == 3
    assert not science.directory.exists()


def test_a_feasible_rejected_trial_remains_in_archive(tmp_path):
    policy = Policy(tmp_path,{},False)
    algorithm = native()
    positions,merits = np.zeros((2,3)),np.array([.5,.8])
    sample = dict(admitted=True,feasible=True,loss=.2,x=np.array([.1,.2,.3]),accepted=False)
    policy.archive(algorithm,positions,merits,1,sample)
    assert algorithm.best_feasible_loss_algo == .2 and merits[1] == .2
    np.testing.assert_array_equal(positions[1],sample['x'])


def test_next_update_rejects_accidentally_reset_local_clock(tmp_path):
    policy = Policy(tmp_path,{},False)
    policy.pending = dict(slot=0,point=np.zeros(3),event=0,global_step=10)
    algorithm = native()
    with pytest.raises(ValueError,match='next-update'):
        policy.next_update(SimpleNamespace(time_elapsed=1.),algorithm,np.zeros((2,3)),
            np.zeros((2,3)),np.zeros((2,3)),np.ones((2,3)),np.zeros((2,3)),11,1,
            jax.random.PRNGKey(1),set(),np.zeros((2,3)),np.ones(2))


def test_complete_native_controller_and_typed_donor_keys_are_auditable(tmp_path):
    algorithm = load('run_data/exp092/reference/rank4_compatible.py').inner
    algorithm.correction_age = CorrectionAge(16,False)
    algorithm.best_feasible_loss_algo = float('inf')
    algorithm._donor_used = {('donor-topology',np.int64(123)):2}
    X = np.zeros((16,3))
    arrays, controller = records.snapshot(algorithm,X,X,X,X,np.full(16,np.inf),set(),jax.random.PRNGKey(7),0)
    assert set(vars(algorithm))-{'_sg','_ws_index','correction_age'} <= controller.keys()
    entry = controller['_donor_used']['typed_mapping'][0]
    assert entry['key']['type'] == 'tuple'
    assert entry['key']['items'][1] == dict(type='numpy_scalar',dtype='int64',value=123)
    assert entry['value'] == 2 and arrays['X'].shape == (16,3)
    assert 'Not a validated resume checkpoint' in controller['evidence_encoding']
    json.dumps(controller,allow_nan=False)
    receipt = records.persist(tmp_path,0,arrays,dict(controller=controller))
    with np.load(tmp_path/receipt['npz']['file']) as reopened:
        assert set(reopened.files) == set(arrays)
        for name,value in arrays.items():
            np.testing.assert_array_equal(reopened[name],value)
            assert reopened[name].dtype == value.dtype
    retained = json.loads((tmp_path/receipt['json']['file']).read_text())
    assert retained['controller'] == controller
