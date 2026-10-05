"""Protect physical slice identity and chain-rule gradients for real replay."""
import jax.numpy as jnp
import numpy as np
import pytest

from lab.rounds_visualization.slice_objective import SliceObjective


class CoupledObjective:
    n_params = 4
    bounds = jnp.asarray([[0., 0., 0., 0.], [2., 3., 4., 5.]])
    optimization_pairs = [('a','reflectivity'),('b','power'),('c','reflectivity'),('d','mass')]
    started = False

    @property
    def problem_spec(self):
        return {'params': {'topology':'test'}}

    def set_space_mode(self, unbounded):
        if self.started:
            raise RuntimeError('already started')
        assert unbounded is False

    def value_and_grad_aux(self,p):
        # The fixed fourth coordinate affects both gradients and feasibility.
        v=p[0]*p[3]+p[2]**2+p[1]
        return v,jnp.array([p[3],1.,2*p[2],p[0]]),{'is_feasible':p[0]+p[3]<5}

    def vmap_value_and_grad_aux(self,p):
        rows=[self.value_and_grad_aux(q) for q in p]
        return jnp.array([r[0] for r in rows]),jnp.stack([r[1] for r in rows]),{}


def test_slice_preserves_every_other_physical_coordinate():
    obj=SliceObjective(CoupledObjective(),[.4,1.,2.,3.],[0,2])
    mapped=np.asarray(obj.full(jnp.array([[.8,1.5],[1.1,.7]])))
    np.testing.assert_allclose(mapped[:,[1,3]],[[1.,3.],[1.,3.]])
    np.testing.assert_allclose(mapped[:,[0,2]],[[.8,1.5],[1.1,.7]])
    value,grad,aux=obj.value_and_grad_aux(jnp.array([.8,1.5]))
    assert float(value)==pytest.approx(5.65)
    np.testing.assert_allclose(grad,[3.,3.])
    assert bool(aux['is_feasible'])


def test_unbounded_gradient_matches_finite_difference_of_physical_slice():
    obj=SliceObjective(CoupledObjective(),[.4,1.,2.,3.],[0,2])
    obj.set_space_mode(True)
    z=jnp.array([.4,-.7])
    _,gradient,_=obj.value_and_grad_aux(z)
    h=.002
    for i in range(2):
        delta=jnp.eye(2)[i]*h
        a=obj.value_and_grad_aux(z+delta)[0]
        b=obj.value_and_grad_aux(z-delta)[0]
        assert float(gradient[i])==pytest.approx(float((a-b)/(2*h)),rel=2e-4)
    _,batch,_=obj.vmap_value_and_grad_aux(jnp.stack([z,z]))
    np.testing.assert_allclose(batch,np.vstack([gradient,gradient]))


def test_slice_cannot_rebind_after_scoring_or_mutate_original_spec():
    base=CoupledObjective()
    obj=SliceObjective(base,[.4,1.,2.,3.],[0,2])
    assert 'visualization_slice' in obj.problem_spec
    assert 'visualization_slice' not in base.problem_spec
    base.started=True
    with pytest.raises(RuntimeError,match='already started'):
        obj.set_space_mode(True)
    with pytest.raises(MemoryError,match='eight'):
        obj.warmup_vmap_value_aux(64)


def test_invalid_slice_cannot_silently_repeat_a_coordinate():
    with pytest.raises(ValueError,match='distinct'):
        SliceObjective(CoupledObjective(),[.4,1.,2.,3.],[0,0])
