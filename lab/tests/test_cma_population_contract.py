"""Behavioral guards for the proposal hook and finite scheduler graph."""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from lab.cma_population import policy
from lab.cma_population.plan import prepare
from lab.reset_age.transport import dependent_plan


class Objective:
    def __init__(self):
        self.loss_history=[];self.is_feasible_history=[];self.time_elapsed=1.;self.budget_exceeded=False
    def evaluate(self,x):
        loss=np.square(x).sum(axis=1)
        self.loss_history.append(loss);self.is_feasible_history.append(np.ones(len(x),bool))
        self.time_elapsed+=.01
        return loss


class Algorithm:
    def __init__(self,module):self.inner=self
    def _screen_once(self,obj):
        points=np.random.RandomState(100).normal(size=(1024,3))
        return points,obj.evaluate(points),points.copy()
    def _chunked_vg_aux(self,obj,points):return obj.evaluate(points)
    def _merit_chunked(self,obj,points,collect_fp):
        assert collect_fp
        return obj.evaluate(points),points.copy()


@pytest.mark.parametrize('method',['N','U','C'])
def test_hook_retains_every_actual_proposal_and_returns_ranked_native_pool(monkeypatch,tmp_path,method):
    monkeypatch.setattr(policy,'native',lambda *args:SimpleNamespace(source_fork={'test':True}))
    monkeypatch.setattr(policy,'FreshAlgorithm',Algorithm)
    row={};alg=policy.build(Path('unused'),method,tmp_path,row,300);obj=Objective()
    points,merits,fingerprints=alg._screen_once(obj)
    assert points.shape==(1024,3)
    np.testing.assert_array_equal(points,fingerprints)
    initial=np.load(tmp_path/'initial-screen.npz')
    if method=='N':
        np.testing.assert_array_equal(points,initial['candidates'])
        assert sum(map(len,obj.loss_history))==1024
    else:
        proposals=np.load(tmp_path/'proposals.npz')
        assert proposals['candidates'].shape==(256,32,3)
        np.testing.assert_allclose(proposals['losses'],np.square(proposals['candidates']).sum(axis=2))
        assert sum(map(len,obj.loss_history))==9216
        whole=np.concatenate([initial['candidates'],proposals['candidates'].reshape(-1,3)])
        values=np.concatenate([initial['merits'],proposals['merits'].ravel()])
        np.testing.assert_array_equal(points,whole[np.argsort(values,kind='stable')[:1024]])
    alg._chunked_vg_aux(obj,points[:16])
    assert row['selected_starts']['arrays']['candidates']['shape']==[16,3]


def test_proposal_timeout_retains_partial_actual_evidence(monkeypatch,tmp_path):
    monkeypatch.setattr(policy,'native',lambda *args:SimpleNamespace(source_fork={'test':True}))
    monkeypatch.setattr(policy,'FreshAlgorithm',Algorithm)
    monkeypatch.setattr(policy,'PROPOSAL_LIMIT',.02)
    row={};alg=policy.build(Path('unused'),'U',tmp_path,row,300)
    with pytest.raises(ValueError,match='feasibility limit'):alg._screen_once(Objective())
    assert 0<row['proposal']['evaluations']<8192
    assert (tmp_path/'proposals.npz').exists() and not (tmp_path/'handoff-pool.npz').exists()


def test_batch_graph_has_six_parents_and_two_bounded_followup_lanes(tmp_path):
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/test')
    parents=[str(123400+i) for i in range(6)]
    gate=prepare(tmp_path/'gate',remote,'test-gate','a'*64,'/usr/bin/python3',parents=parents)
    assert gate.gpus==1 and gate.time_limit=='00:05:00'
    assert '--dependency=afterany:'+':'.join(parents) in (tmp_path/'gate/job.sbatch').read_text()
    for lane in range(8):
        local=tmp_path/str(lane)
        spec=prepare(local,remote,f'test-{lane}','a'*64,'/usr/bin/python3',lane=lane)
        prior=dict(kind='afterok',job_id=str(200000+lane),cluster='galvani',user='gfh527',account='gehler',job_name='gate')
        spec=dependent_plan(local,spec,prior)
        assert spec.time_limit==('04:35:00' if lane<6 else '08:35:00')
        assert spec.gpus==1 and spec.cpus==4 and spec.memory=='32G'
        assert '--kill-on-invalid-dep=yes' in (local/'job.sbatch').read_text()
    with pytest.raises(ValueError):prepare(tmp_path/'bad',remote,'bad','a'*64,'/usr/bin/python3',parents=parents[:5])


@pytest.mark.parametrize('method',['N','U','C'])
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
