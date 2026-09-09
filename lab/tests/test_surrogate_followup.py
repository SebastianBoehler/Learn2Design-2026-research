"""Regress unseen constant-coordinate scaling and topology-balanced weighting."""
from pathlib import Path
import numpy as np
import pytest
from lab.surrogate_followup.features import normalize,group_weights,encode
from lab.surrogate_followup.plan import prepare_plan


def test_unseen_constant_topology_indicator_does_not_explode():
    x=np.array([[0.,.2],[0.,.8],[1.,.5]],dtype=np.float32);train=np.array([True,True,False])
    bounded,_,_=normalize(x,train,'bounded');legacy,_,_=normalize(x,train,'standardized')
    assert legacy[-1,0]==100 and bounded[-1,0]==1
    with pytest.raises(ValueError):normalize(np.array([[1.1]]),np.array([True]),'bounded')


def test_each_topology_has_equal_sampling_weight():
    groups=np.array([0,0,0,1,2,2]);weights=group_weights(groups)
    np.testing.assert_allclose([weights[groups==i].sum() for i in range(3)],[1/3]*3)


def test_physical_encoding_preserves_phase_periodicity_and_amplitudes():
    roles=[(('phase','tuning'),),(('mirror','reflectivity'),)]
    schema=dict(topology='AAAAAAAAA-LLLLLLLLLLLD',roles=roles,bounds=[[-360,0],[360,1]])
    _,a=encode(schema,np.array([-180.,.25]),roles);_,b=encode(schema,np.array([180.,.25]),roles)
    np.testing.assert_allclose(a[-6:],b[-6:],atol=1e-12)
    np.testing.assert_allclose(a[-3:-1],[.5,np.sqrt(.75)])


def test_allocation_with_smoke_is_capped_at_thirty_minutes(tmp_path):
    spec=prepare_plan(tmp_path,Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp100-test'),
                      'exp100-test-science','a'*64)
    assert spec.time_limit=='00:25:00' and spec.gpus==1
