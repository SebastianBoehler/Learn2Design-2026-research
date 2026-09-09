"""Frozen2x2 input ablation with eight wholly held-out topology groups."""
import json,time
from pathlib import Path
import numpy as np,jax.numpy as jnp
from lab.surrogate_pilot.train import predict,metrics
from lab.campaigns.durable_json import write_json_durable as save
from .features import normalize,group_weights
from .model import fit


def group_metrics(truth,prediction,groups):
    rows={str(g):metrics(truth[groups==g],prediction[groups==g]) for g in sorted(set(groups))}
    macro_mae=np.mean([v['mae'] for v in rows.values()],axis=0)
    correlations=[v['quality_spearman'] for v in rows.values() if v['quality_spearman'] is not None]
    return dict(per_topology=rows,macro_mae=macro_mae.tolist(),
        macro_power_ratio_mae=np.mean([v['power_ratio_mae'] for v in rows.values()],axis=0).tolist(),
        median_quality_spearman=float(np.median(correlations)) if correlations else None)


def run(root):
    started=time.monotonic();deadline=started+600
    b=np.load(root/'input/data.npz');labels,split,groups=b['y'],b['split'],b['groups']
    train,valid,test=(split==i for i in range(3))
    weights=group_weights(groups[train]);vw=group_weights(groups[valid])
    ym=np.sum(labels[train]*weights[:,None],axis=0)
    ys=np.maximum(np.sqrt(np.sum((labels[train]-ym)**2*weights[:,None],axis=0)),1e-6)
    y=((labels-ym)/ys).astype(np.float32)
    fits={};models={};ridges={};selection={}
    for rep in ['raw','physical']:
        for scaling in ['standardized','bounded']:
            arm=f'{rep}_{scaling}';out=root/'science'/arm;out.mkdir(exist_ok=False)
            x,xm,xs=normalize(b[rep],train,scaling)
            np.savez_compressed(out/'normalization.npz',xm=xm,xs=xs,ym=ym,ys=ys)
            tx=np.c_[x[train],np.ones(sum(train))];vx=np.c_[x[valid],np.ones(sum(valid))]
            # Weight sum equals row count; each topology contributes equal total mass.
            rw=weights*sum(train);gram=tx.T@(tx*rw[:,None]);cross=tx.T@(y[train]*rw[:,None])
            penalty=np.eye(tx.shape[1]);penalty[-1,-1]=0;choices=[]
            for alpha in [.1,1.,10.,100.,1000.]:
                coef=np.linalg.solve(gram+alpha*penalty,cross)
                score=float(np.sum(vw*np.mean((vx@coef-y[valid])**2,axis=1)))
                choices.append((score,alpha,coef))
            score,alpha,coef=min(choices,key=lambda r:r[0]);ridges[arm]=(coef,x)
            np.savez_compressed(out/'ridge.npz',weights=coef,alpha=alpha)
            fits[arm]=dict(ridge_alpha=alpha,ridge_validation_mse=score,models=[])
            for seed in [100001,100002,100003]:
                p,info=fit(x[train],y[train],groups[train],x[valid],y[valid],groups[valid],seed,out,deadline)
                models[(arm,seed)]=(p,x);fits[arm]['models'].append(info)
            selection[arm]=[r['best_epoch'] for r in fits[arm]['models']]
    save(root/'science/model-selection.json',fits)
    # Open the test only after every seed/checkpoint and baseline choice is fixed.
    predictions=dict(truth=labels[test],ids=b['ids'][test],groups=groups[test]);reports={}
    mean=np.tile(ym,(sum(test),1));predictions['mean']=mean;reports['mean']=group_metrics(labels[test],mean,groups[test])
    for arm,(coef,x) in ridges.items():
        name=arm+'_ridge';pred=(np.c_[x[test],np.ones(sum(test))]@coef)*ys+ym
        predictions[name]=pred;reports[name]=group_metrics(labels[test],pred,groups[test])
    for (arm,seed),(p,x) in models.items():
        name=f'{arm}_{seed}';pred=np.asarray(predict(p,jnp.asarray(x[test])))*ys+ym
        predictions[name]=pred;reports[name]=group_metrics(labels[test],pred,groups[test])
    np.savez_compressed(root/'science/test-predictions.npz',**predictions)
    manifest=json.loads((root/'input/manifest.json').read_text())
    save(root/'science/summary.json',dict(status='success',experiment='EXP-100',objective_evaluations=0,
        source=json.loads((root/'deployment.json').read_text())['source'],input_sha256=manifest['data_sha256'],
        training_and_evaluation_seconds=time.monotonic()-started,model_selection=fits,test_metrics=reports,
        split_counts=manifest['split_counts'],group_counts=manifest['group_counts'],promotion_authorized=False,
        limitations=['historical feasible optimized designs at50frequencies','prediction, not optimization benefit',
                     'count-selected corpus topologies, not random hidden evaluation']))

if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]))
