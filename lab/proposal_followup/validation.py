"""Reconstruct the complete handoff pool and every DE transition."""
import numpy as np
from lab.cma_population.validate import arrays
from lab.cma_population.population import centers
from .evolution import DifferentialEvolution


def pools(directory,row):
    initial=np.load(directory/'initial-screen.npz',allow_pickle=False)
    if row['method']=='N':return
    proposal=np.load(directory/'proposals.npz',allow_pickle=False)
    handoff=np.load(directory/'handoff-pool.npz',allow_pickle=False)
    if proposal['candidates'].shape[:2]!=(256,32):raise ValueError('proposal population incomplete')
    np.testing.assert_array_equal(proposal['events'][:,:2],[(g,i) for g in range(64) for i in range(4)])
    np.testing.assert_array_equal(proposal['centers'],centers(initial['candidates'],initial['merits']))
    scores=np.concatenate([initial['merits'],proposal['merits'].reshape(-1)])
    keep=np.argsort(scores,kind='stable')[:1024]
    for name in ('candidates','merits','fingerprints'):
        whole=np.concatenate([initial[name],proposal[name].reshape((-1,)+initial[name].shape[1:])])
        np.testing.assert_array_equal(handoff[name],whole[keep])
    if row['method']!='D':return
    arrays(directory,row['evolution'])
    actual=np.load(directory/'evolution.npz',allow_pickle=False)
    engine=DifferentialEvolution(proposal['centers'],'D',row['assignment']['proposal_seed'])
    for n,event in enumerate(proposal['events']):
        island=int(event[1]);points=engine.ask(island)
        np.testing.assert_array_equal(points,proposal['candidates'][n])
        engine.tell(island,points,proposal['merits'][n])
    for key,values in engine.arrays().items():np.testing.assert_array_equal(values,actual[key])
