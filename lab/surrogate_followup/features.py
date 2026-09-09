"""Stable physical inputs and topology-balanced preprocessing."""
import numpy as np


def encode(schema, x, vocabulary):
    indices={r:i for i,r in enumerate(vocabulary)}
    bounds=np.asarray(schema['bounds']);values=np.zeros(len(vocabulary));mask=values.copy()
    physics=np.zeros((len(vocabulary),3))
    for j,role in enumerate(schema['roles']):
        k=indices[role];mask[k]=1;values[k]=(x[j]-bounds[0,j])/(bounds[1,j]-bounds[0,j])
        prop=role[0][1]
        if prop in ('angle','tuning'):
            physics[k,:2]=[np.sin(np.deg2rad(x[j])),np.cos(np.deg2rad(x[j]))]
        elif prop=='reflectivity':physics[k,:2]=[np.sqrt(x[j]),np.sqrt(1-x[j])]
        elif prop in ('mass','length','power'):physics[k,2]=np.log1p(x[j])/np.log1p(bounds[1,j])
    inside,outside=schema['topology'].split('-')
    topo=np.r_[np.eye(8)[[ord(c)-65 for c in inside]].ravel(),
               np.eye(4)[['LSDH'.index(c) for c in outside]].ravel()]
    raw=np.r_[values,mask,topo]
    return raw,np.r_[raw,physics.ravel()]


def group_weights(groups):
    _,inverse,counts=np.unique(groups,return_inverse=True,return_counts=True)
    weights=1/counts[inverse]
    return weights/weights.sum()


def normalize(x, train, scaling):
    if scaling=='bounded':
        # Already dimensionless: normalized bounds, masks, one-hot, periodic amplitudes.
        if np.any(np.abs(x)>1.000001):raise ValueError('physical input bound exceeded')
        return x.astype(np.float32),np.zeros(x.shape[1]),np.ones(x.shape[1])
    if scaling!='standardized':raise ValueError('unknown frozen scaling arm')
    mean=x[train].mean(0);scale=np.maximum(x[train].std(0),.01)
    return ((x-mean)/scale).astype(np.float32),mean,scale
