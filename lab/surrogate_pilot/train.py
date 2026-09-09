"""Frozen small-model comparison; only validation selects epochs and ridge strength."""
import hashlib
import json
import os
from pathlib import Path
import time
import jax
import jax.numpy as jnp
import numpy as np
import optax
from scipy.stats import spearmanr
from lab.campaigns.durable_json import write_json_durable as save


def predict(parameters, x):
    for w, b in parameters[:-1]:
        x = jax.nn.gelu(x @ w + b)
    w, b = parameters[-1]
    return x @ w + b


def initialize(width, seed):
    sizes = [width, 128, 128, 4]
    keys = jax.random.split(jax.random.PRNGKey(seed), 3)
    return [(jax.random.normal(k, (a,b))*np.sqrt(2/a), jnp.zeros(b))
            for k, a, b in zip(keys, sizes[:-1], sizes[1:])]


def fit(x, y, validation_x, validation_y, seed, output, deadline):
    parameters = initialize(x.shape[1], seed)
    optimizer = optax.adamw(0.001, weight_decay=0.0001)
    state = optimizer.init(parameters)
    @jax.jit
    def step(p, s, bx, by):
        loss, gradient = jax.value_and_grad(lambda q: jnp.mean((predict(q,bx)-by)**2))(p)
        updates, s = optimizer.update(gradient, s, p)
        return optax.apply_updates(p,updates), s, loss
    evaluate = jax.jit(lambda p: jnp.mean((predict(p,validation_x)-validation_y)**2))
    x, y = jnp.asarray(x), jnp.asarray(y)
    rng = np.random.default_rng(seed); best = float('inf'); best_epoch = -1
    history = []; started = time.monotonic(); chosen = None
    for epoch in range(500):
        if time.monotonic() > deadline: raise TimeoutError('frozen training deadline reached')
        indices = rng.permutation(len(x))
        # Equal-size batches, with deterministic repeated padding of the final batch.
        indices = np.resize(indices, ((len(indices)+255)//256)*256)
        for batch in indices.reshape(-1,256):
            parameters, state, loss = step(parameters,state,x[batch],y[batch])
        val = float(evaluate(parameters))
        if not np.isfinite(val): raise ValueError('nonfinite validation loss')
        if val < best:
            best, best_epoch = val, epoch
            chosen = jax.tree.map(lambda a: np.asarray(a).copy(), parameters)
        if epoch % 20 == 0:
            history.append(dict(epoch=epoch, train_batch_mse=float(loss), validation_mse=val,
                                elapsed_seconds=time.monotonic()-started))
            save(output/'progress.json', dict(seed=seed, history=history))
        if epoch-best_epoch >= 80: break
    tensors = {f'{i}_{j}': a for i, layer in enumerate(chosen) for j,a in enumerate(layer)}
    np.savez_compressed(output/f'model-{seed}.npz', **tensors)
    return chosen, dict(seed=seed, best_epoch=best_epoch, epochs=epoch+1,
                        validation_mse=best, parameters=sum(a.size for layer in chosen for a in layer), seconds=time.monotonic()-started, history=history)


def metrics(truth, prediction):
    error = prediction-truth
    quality_rho = spearmanr(truth[:,0],prediction[:,0]).statistic
    n = max(1,int(np.ceil(len(truth)*0.1)))
    chosen = np.argsort(prediction[:,0],kind='stable')[:n]
    return dict(mae=np.abs(error).mean(0).tolist(), rmse=np.sqrt((error**2).mean(0)).tolist(),
        quality_spearman=float(quality_rho) if np.isfinite(quality_rho) else None,
        selected_decile_actual_mean=float(truth[chosen,0].mean()),
        population_actual_mean=float(truth[:,0].mean()),
        power_ratio_mae=np.abs(np.expm1(prediction[:,1:])-np.expm1(truth[:,1:])).mean(0).tolist())


def run(root):
    started = time.monotonic(); deadline = started+1800
    bundle = np.load(root/'input/data.npz', allow_pickle=False)
    labels, split = bundle['y'], bundle['split']
    train, valid, test = (split==i for i in range(3))
    ym, ys = labels[train].mean(0), np.maximum(labels[train].std(0),1e-6)
    y = ((labels-ym)/ys).astype(np.float32)
    fits, candidates, ridge_models = {}, {}, {}
    for representation in ['raw','physical']:
        output = root/'science'/representation; output.mkdir(exist_ok=False)
        x = bundle[representation]
        xm, xs = x[train].mean(0), np.maximum(x[train].std(0),0.01)
        x = ((x-xm)/xs).astype(np.float32)
        np.savez_compressed(output/'normalization.npz', xm=xm,xs=xs,ym=ym,ys=ys)
        tx = np.c_[x[train], np.ones(sum(train))]; vx = np.c_[x[valid], np.ones(sum(valid))]
        gram = tx.T@tx; cross = tx.T@y[train]; penalty = np.eye(tx.shape[1]); penalty[-1,-1]=0
        ridges = []
        for alpha in [0.1,1.,10.,100.,1000.]:
            weights = np.linalg.solve(gram+alpha*penalty,cross)
            score = float(np.mean((vx@weights-y[valid])**2))
            ridges.append((score,alpha,weights))
        score, alpha, weights = min(ridges,key=lambda r:r[0])
        ridge_models[representation] = (weights,x)
        np.savez_compressed(output/'ridge.npz',weights=weights,alpha=alpha)
        fits[representation] = dict(ridge_validation_mse=score,ridge_alpha=alpha,models=[])
        for seed in [99001,99002,99003]:
            parameters, info = fit(x[train],y[train],jnp.asarray(x[valid]),jnp.asarray(y[valid]),seed,output,deadline)
            candidates[(representation,seed)] = (parameters,x)
            fits[representation]['models'].append(info)
    # Test labels are used only after every checkpoint and baseline is fixed.
    save(root/'science/model-selection.json',fits)
    predictions = {'truth':labels[test], 'ids':bundle['ids'][test]}
    reports = {'mean':metrics(labels[test],np.tile(ym,(sum(test),1)))}
    for rep,(weights,x) in ridge_models.items():
        prediction = (np.c_[x[test],np.ones(sum(test))]@weights)*ys+ym
        predictions[rep+'_ridge']=prediction
        reports[rep+'_ridge']=metrics(labels[test],prediction)
    for (rep,seed),(parameters,x) in candidates.items():
        prediction = np.asarray(predict(parameters,jnp.asarray(x[test])))*ys+ym
        name = f'{rep}_{seed}'; predictions[name]=prediction
        reports[name]=metrics(labels[test],prediction)
    np.savez_compressed(root/'science/test-predictions.npz',**predictions)
    manifest = json.loads((root/'input/manifest.json').read_text())
    result = dict(status='success', experiment='EXP-099', objective_evaluations=0,
        training_and_evaluation_seconds=time.monotonic()-started,
        source=json.loads((root/'deployment.json').read_text())['source'],
        input_sha256=manifest['data_sha256'],split_counts=manifest['split_counts'],
        model_selection=fits,test_metrics=reports,promotion_authorized=False,
        limitations=['one held-out topology','optimized feasible corpus, not random starts',
                     '50-frequency labels','prediction only; no measured optimization benefit'])
    save(root/'science/summary.json',result)

if __name__ == '__main__':
    import sys
    run(Path(sys.argv[1]))
