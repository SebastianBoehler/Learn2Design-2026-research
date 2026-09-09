"""Identical small MLPs with topology-balanced sampling and validation."""
import time
import jax,jax.numpy as jnp,numpy as np,optax
from lab.surrogate_pilot.train import initialize,predict
from lab.campaigns.durable_json import write_json_durable as save
from .features import group_weights


def fit(x,y,groups,vx,vy,vg,seed,out,deadline):
    parameters=initialize(x.shape[1],seed);optimizer=optax.adamw(.001,weight_decay=.0001)
    state=optimizer.init(parameters);weights=group_weights(groups);vw=jnp.asarray(group_weights(vg))
    x,y,vx,vy=map(jnp.asarray,(x,y,vx,vy));rng=np.random.default_rng(seed)
    @jax.jit
    def step(p,s,bx,by):
        loss,grad=jax.value_and_grad(lambda q:jnp.mean((predict(q,bx)-by)**2))(p)
        updates,s=optimizer.update(grad,s,p)
        return optax.apply_updates(p,updates),s,loss
    evaluate=jax.jit(lambda p:jnp.sum(vw*jnp.mean((predict(p,vx)-vy)**2,axis=1)))
    started=time.monotonic();best=float('inf');best_epoch=-1;chosen=None;history=[]
    batch_count=(len(x)+255)//256
    for epoch in range(500):
        if time.monotonic()>deadline:raise TimeoutError('training deadline reached')
        indices=rng.choice(len(x),size=batch_count*256,replace=True,p=weights).reshape(-1,256)
        for batch in indices:parameters,state,loss=step(parameters,state,x[batch],y[batch])
        val=float(evaluate(parameters))
        if not np.isfinite(val):raise ValueError('nonfinite validation loss')
        if val<best:
            best,best_epoch=val,epoch
            chosen=jax.tree.map(lambda a:np.asarray(a).copy(),parameters)
        if epoch%20==0:
            history.append(dict(epoch=epoch,validation_mse=val,train_batch_mse=float(loss),seconds=time.monotonic()-started))
            save(out/'progress.json',dict(seed=seed,history=history))
        if epoch-best_epoch>=80:break
    np.savez_compressed(out/f'model-{seed}.npz',**{f'{i}_{j}':a for i,layer in enumerate(chosen) for j,a in enumerate(layer)})
    return chosen,dict(seed=seed,epochs=epoch+1,best_epoch=best_epoch,validation_mse=best,
        parameters=sum(a.size for layer in chosen for a in layer),seconds=time.monotonic()-started,history=history)
