"""Equal-point refinement; preserve probe states and every visited incumbent."""
import hashlib
from types import ModuleType
import numpy as np


def select(merits, method):
    if method == 'C':
        return np.argsort(merits,kind='stable')[:32]
    if method == 'U':
        return np.random.default_rng(130201).choice(64,32,replace=False)
    raise ValueError('selection requires C or U')


def load(path, method):
    from lab.reset_age.algorithm import FreshAlgorithm
    from lab.reset_age.mixed import load as mixed_load, source_text
    from lab.reset_age.patch import load as native_load
    if method == 'N':
        return FreshAlgorithm(native_load(path,False))
    if method == 'S':
        return FreshAlgorithm(mixed_load(path))
    if method not in ('R','C','U'):
        raise ValueError('unknown probe policy')
    original = path.read_text()
    source = source_text(original)
    anchor = '            if self.screen_diverse > B:\n'
    if source.count(anchor) != 1:
        raise ValueError('refinement source anchor differs')
    source = source.replace(anchor,
        '            from lab.probe_allocation.variants import refine\n'
        f'            C, merits, fps = refine(self,obj,C,merits,cs,{method!r})\n'+anchor,1)
    module = ModuleType('probe_allocation_'+method)
    module.__file__ = str(path)
    exec(compile(source,str(path)+':'+method,'exec'),module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(),method=method,
        correction_age_enabled='mixed')
    return FreshAlgorithm(module)


def refine(algorithm,obj,candidates,merits,chunk_size,method):
    import jax.numpy as jnp
    from lab.public_reference.screen_audit import array_identity
    if obj.eval_count < 1024 or obj.time_elapsed <= 0:
        raise ValueError('refinement requires timed screen')
    initial = np.argsort(merits,kind='stable')[:64]
    positions = np.arange(64)
    current = jnp.asarray(candidates[initial])
    best = np.asarray(current).copy()
    best_merit = np.asarray(merits[initial]).copy()
    before = dict(candidates=array_identity(best),merits=array_identity(best_merit))
    moment,variance = jnp.zeros_like(current),jnp.zeros_like(current)
    started,count = float(obj.time_elapsed),int(obj.eval_count)
    steps = 24 if method=='R' else 36
    selected = None
    rung = None
    for step in range(1,steps+1):
        if obj.budget_exceeded:
            raise RuntimeError('refinement exhausted scored budget')
        if step==13 and method!='R':
            selected = select(best_merit,method)
            rung = dict(current=array_identity(current),moment=array_identity(moment),
                        variance=array_identity(variance),age=12)
            positions = selected
            current,moment,variance = current[positions],moment[positions],variance[positions]
        losses,gradient,feasible,penalty = type(algorithm)._chunked_vg_aux(obj,current,chunk_size)
        merit = np.where(np.asarray(feasible),np.asarray(losses),1000+np.asarray(penalty))
        merit = np.where(np.isfinite(merit),merit,np.inf)
        improved = merit < best_merit[positions]
        target = positions[improved]
        best[target],best_merit[target] = np.asarray(current)[improved],merit[improved]
        gradient = jnp.where(jnp.isfinite(gradient),gradient,0.)
        norm = jnp.linalg.norm(gradient,axis=1,keepdims=True)
        gradient *= jnp.minimum(1.,algorithm.grad_clip/(norm+1e-12))
        moment = algorithm.b1*moment+(1-algorithm.b1)*gradient
        variance = algorithm.b2*variance+(1-algorithm.b2)*gradient*gradient
        current -= algorithm.lr*(moment/(1-algorithm.b1**step))/(
            jnp.sqrt(variance/(1-algorithm.b2**step))+algorithm.eps)
    algorithm.refinement_evidence = dict(method=method,steps=steps,candidates=64,
        seconds=float(obj.time_elapsed)-started,evaluated_points=int(obj.eval_count)-count,
        before=before,best_x=best,best_merit=best_merit,rung=rung,
        selected=None if selected is None else selected.tolist(),chunk_size=chunk_size)
    return best,best_merit,None
