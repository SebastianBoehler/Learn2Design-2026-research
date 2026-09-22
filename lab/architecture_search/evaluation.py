"""Public Objective batching, honest trial logging, and best-feasible archive."""
from dataclasses import dataclass
from types import SimpleNamespace
import numpy as np
from .recording import Recorder
from lab.public_reference.screen_audit import retain


class BudgetDone(Exception):
    """The real Objective clock stopped admitting evaluations."""


@dataclass
class EvalBatch:
    loss:np.ndarray
    grad:np.ndarray|None
    feasible:np.ndarray
    penalty:np.ndarray


class Evaluator:
    def __init__(self,obj,directory):
        self.obj=obj;self.directory=directory;self.recorder=Recorder(directory)
        self.archive=SimpleNamespace(best_loss=float('inf'),best_params=None)
        self.requests=0;self.calls=0;self.actual_evaluations=0;self.requested_evaluations=0;self.retained={}
    @property
    def elapsed(self):return float(self.obj.time_elapsed)
    @property
    def exhausted(self):return bool(self.obj.budget_exceeded)
    def record(self,event,**data):self.recorder.record(event,self.elapsed,**data)
    def retain(self,name,arrays):
        if not name.endswith('.npz'):name+='.npz'
        if '/' in name or name in self.retained:raise ValueError('duplicate or invalid evidence name')
        value=retain(self.directory/name,arrays);self.retained[name]=value;return value
    def evaluate(self,points,gradients=False):
        points=np.asarray(points,dtype=np.float64)
        if points.ndim!=2 or not len(points) or not np.isfinite(points).all():raise ValueError('invalid evaluation points')
        self.requests+=1
        chunk=4 if gradients else 8;ls=[];gs=[];fs=[];ps=[]
        for offset in range(0,len(points),chunk):
            if self.exhausted:raise BudgetDone()
            part=points[offset:offset+chunk];count=len(part)
            # Fixed compiled batch shapes. Padding points really are evaluated/logged.
            actual=np.concatenate((part,np.repeat(part[-1:],chunk-count,axis=0)))
            before=int(self.obj.eval_count)
            if gradients:loss,grad,aux=self.obj.vmap_value_and_grad_aux(actual)
            else:loss,aux=self.obj.vmap_value_aux(actual);grad=None
            after=int(self.obj.eval_count)
            if after==before and self.exhausted:raise BudgetDone()
            if after-before!=chunk:raise ValueError('Objective evaluation accounting differs')
            loss=np.asarray(loss,dtype=float);grad=None if grad is None else np.asarray(grad,dtype=float)
            feasible=np.asarray(aux['is_feasible'],dtype=bool);penalty=np.asarray(aux['penalty'],dtype=float)
            if loss.shape!=(chunk,) or feasible.shape!=(chunk,) or penalty.shape!=(chunk,):raise ValueError('Objective batch shape differs')
            if grad is not None and grad.shape!=actual.shape:raise ValueError('gradient shape differs')
            logged_seconds=float(self.obj.time_steps[-1])
            self.recorder.evaluation(actual,loss,grad,feasible,penalty,logged_seconds,count,self.requests)
            self.calls+=1;self.actual_evaluations+=chunk;self.requested_evaluations+=count
            valid=feasible & np.isfinite(loss)
            if valid.any() and logged_seconds<=14400:
                index=np.argmin(np.where(valid,loss,np.inf))
                if loss[index]<self.archive.best_loss:
                    self.archive.best_loss=float(loss[index]);self.archive.best_params=actual[index].copy()
                    self.record('feasible_improvement',loss=self.archive.best_loss,params=self.archive.best_params)
            ls.append(loss[:count]);fs.append(feasible[:count]);ps.append(penalty[:count])
            if gradients:gs.append(grad[:count])
        return EvalBatch(np.concatenate(ls),np.concatenate(gs) if gradients else None,np.concatenate(fs),np.concatenate(ps))
    def close(self):
        self.recorder.close()
        return dict(calls=self.calls,actual_evaluations=self.actual_evaluations,requested_evaluations=self.requested_evaluations,
                    padding_evaluations=self.actual_evaluations-self.requested_evaluations,
                    evaluation_shards=self.recorder.shards,retained=self.retained)
