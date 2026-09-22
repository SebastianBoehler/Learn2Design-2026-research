"""Preserve native main search; replace only the proposal-stage hypothesis."""
import numpy as np
from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.patch import load as native
from lab.public_reference.screen_audit import retain
from lab.cma_population.population import centers
from .evolution import DifferentialEvolution as Population
from lab.cma_population.policy import build as reference
from .protocol import GENERATIONS, ISLANDS, POPULATION, PROPOSAL_LIMIT


def build(path, method, directory, row, seed):
    if method in ('N','U'):return reference(path,method,directory,row,seed)
    if method!='D':raise ValueError('unknown method')
    module=native(path,False)
    algorithm=FreshAlgorithm(module)
    row['algorithm_source']=module.source_fork
    screen=algorithm._screen_once
    gradient=algorithm._chunked_vg_aux

    def observe_screen(obj,*args,**kwargs):
        before=len(obj.loss_history)
        result=screen(obj,*args,**kwargs)
        if len(result)!=3 or result[2] is None:raise ValueError('native behavior fingerprints missing')
        candidates,merits,fingerprints=(np.asarray(x) for x in result)
        losses=np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        feasible=np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if len(candidates)!=1024 or len(losses)!=1024:raise ValueError('native screen incomplete')
        row['initial_screen']=retain(directory/'initial-screen.npz',dict(
            candidates=candidates,merits=merits,losses=losses,feasible=feasible,fingerprints=fingerprints))
        row['proposal']=dict(generations=0,evaluations=0,seconds=0.)
        initial=centers(candidates,merits)
        engine=Population(initial,method,seed)
        xs,ms,ls,fs,fps,events=[],[],[],[],[],[]
        started=float(obj.time_elapsed)
        try:
            for generation in range(GENERATIONS):
                for island in range(ISLANDS):
                    if obj.budget_exceeded or obj.time_elapsed-started>=PROPOSAL_LIMIT:
                        raise ValueError('proposal work exceeds registered feasibility limit')
                    points=engine.ask(island)
                    first=len(obj.loss_history)
                    fitness,behavior=algorithm.inner._merit_chunked(obj,points,collect_fp=True)
                    fitness=np.asarray(fitness)
                    if behavior is None:raise ValueError('proposal behavior fingerprints missing')
                    values=np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[first:]])
                    flags=np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[first:]])
                    if len(values)!=POPULATION:raise ValueError('proposal evaluations not fully logged')
                    engine.tell(island,points,fitness)
                    xs.append(points.copy());ms.append(fitness);ls.append(values);fs.append(flags);fps.append(np.asarray(behavior))
                    events.append((generation,island,float(obj.time_elapsed)))
        finally:
            if xs:
                row['proposal_arrays']=retain(directory/'proposals.npz',dict(
                    candidates=np.stack(xs),merits=np.stack(ms),losses=np.stack(ls),
                    feasible=np.stack(fs),fingerprints=np.stack(fps),events=np.asarray(events),centers=initial))
                row['evolution']=retain(directory/'evolution.npz',engine.arrays())
                row['proposal']=dict(generations=len(events),evaluations=sum(len(x) for x in xs),
                    seconds=float(obj.time_elapsed)-started,start_seconds=started,
                    end_seconds=float(obj.time_elapsed),method=method,strategies=engine.summary())
        pool=np.concatenate([candidates,*xs]);scores=np.concatenate([merits,*ms])
        keep=np.argsort(scores,kind='stable')[:1024]
        behavior=np.concatenate([fingerprints,*fps])
        row['handoff_pool']=retain(directory/'handoff-pool.npz',dict(candidates=pool[keep],merits=scores[keep],fingerprints=behavior[keep]))
        return pool[keep],scores[keep],behavior[keep]

    def observe_gradient(obj,candidates,*args,**kwargs):
        if 'selected_starts' not in row:
            row['selected_starts']=retain(directory/'selected-starts.npz',dict(candidates=np.asarray(candidates)))
            row['main_started_seconds']=float(obj.time_elapsed)
        return gradient(obj,candidates,*args,**kwargs)

    algorithm._screen_once=observe_screen
    algorithm._chunked_vg_aux=observe_gradient
    return algorithm
