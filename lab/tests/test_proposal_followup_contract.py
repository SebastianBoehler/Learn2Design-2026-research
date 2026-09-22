"""Actual native integration, unchanged controls, and bounded schedule."""
from pathlib import Path
import numpy as np
import pytest
from lab.proposal_followup import policy
from lab.proposal_followup.plan import prepare
from lab.cma_population.policy import build as old_build
from lab.tests.test_cma_population_contract import Objective
@pytest.mark.parametrize('method',['N','U','D'])
def test_real_native_screen_contract_preserves_auxiliary_fingerprints(tmp_path,method):
    # Exercise the actual attributed native class; only the costly Objective is synthetic.
    path=Path(__file__).resolve().parents[2]/'run_data/exp092/reference/rank4_compatible.py'
    class PublicObjective(Objective):
        def vmap_value_aux(self,x):
            x=np.asarray(x);loss=self.evaluate(x)
            return loss,dict(is_feasible=np.ones(len(x),bool),penalty=np.zeros(len(x)),
                power_values=dict(hard=x,soft=x,detector=x),violations=np.zeros((len(x),1)))
    row={};alg=policy.build(path,method,tmp_path,row,300)
    assert alg.screen_diverse>alg.n_chains  # Native optimize therefore requests three return values.
    alg.inner.best_feasible_loss_algo=np.inf
    base=np.random.RandomState(90).normal(size=(16,3));obj=PublicObjective()
    result=alg._screen_once(obj,base,np.random.default_rng(92),1024,(.15,.4,.9),collect_fp=True)
    assert len(result)==3
    points,merits,fingerprints=result
    assert points.shape==(1024,3) and fingerprints.shape==(1024,10)
    if method=='N':
        ref=policy.native(path,False).ParallelAdamSubmission();ref.best_feasible_loss_algo=np.inf
        expected=ref._screen_once(PublicObjective(),base,np.random.default_rng(92),1024,(.15,.4,.9),collect_fp=True)
        for actual,wanted in zip(result,expected,strict=True):np.testing.assert_array_equal(actual,wanted)
    else:
        initial=np.load(tmp_path/'initial-screen.npz');proposals=np.load(tmp_path/'proposals.npz')
        values=np.concatenate([initial['merits'],proposals['merits'].ravel()])
        behavior=np.concatenate([initial['fingerprints'],proposals['fingerprints'].reshape(-1,10)])
        np.testing.assert_array_equal(fingerprints,behavior[np.argsort(values,kind='stable')[:1024]])
        assert row['proposal']['evaluations']==8192
        if method=='D':
            from lab.proposal_followup.validation import pools
            row.update(method=method,assignment=dict(proposal_seed=300))
            pools(tmp_path,row)


@pytest.mark.parametrize('method',['N','U'])
def test_controls_are_exact_reference_factory(tmp_path,method):
    path=Path(__file__).resolve().parents[2]/'run_data/exp092/reference/rank4_compatible.py'
    row={};other={}
    a=policy.build(path,method,tmp_path,row,991)
    b=old_build(path,method,tmp_path,other,991)
    assert row['algorithm_source']==other['algorithm_source']
    assert type(a)==type(b)


def test_four_then_two_allocation_limits_and_deadline(tmp_path):
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/test')
    parents=[str(123400+i) for i in range(4)]
    gate=prepare(tmp_path/'gate',remote,'test-gate','a'*64,'/usr/bin/python3',parents=parents)
    for lane in range(6):
        spec=prepare(tmp_path/str(lane),remote,f'test-{lane}','a'*64,'/usr/bin/python3',lane=lane)
        assert spec.time_limit==('04:35:00' if lane<4 else '08:35:00')
        assert '--deadline=2026-09-22T03:00:00' in (tmp_path/str(lane)/'job.sbatch').read_text()
    with pytest.raises(ValueError):prepare(tmp_path/'bad',remote,'bad','a'*64,'/usr/bin/python3',lane=6)
    with pytest.raises(ValueError):prepare(tmp_path/'bad',remote,'bad','a'*64,'/usr/bin/python3',parents=parents[:3])


def test_smoke_queue_wait_does_not_exhaust_its_five_minute_gpu_budget(tmp_path):
    from lab.proposal_followup.plan import smoke_plan
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/test')
    spec=smoke_plan(tmp_path/'smoke',task_id='smoke',submission_nonce='smoke',
        cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
        remote_campaign=remote/'smoke',remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256='a'*64)
    assert spec.controller_timeout_seconds==86400 and spec.time_limit=='00:05:00'
