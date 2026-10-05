"""Charged public Objective calls with fixed memory-bounded batch shapes."""
import numpy as np
from .policy import merit


class BudgetDone(Exception):
    pass


class Evaluator:
    def __init__(self, objective, space, horizon=None):
        self.objective,self.space = objective,space
        self.horizon = min(float(objective.max_time),float(horizon)) if horizon is not None else float(objective.max_time)
        self.gradient_batches = self.value_batches = 0
        self.best_loss,self.best_point = np.inf,None
        self.best_eval_count = -1
        self.gradient_seconds = self.value_seconds = 0.

    def evaluate(self, unit, gradients=False):
        import jax.numpy as jnp
        result = []
        raw_gradients = []
        calls = []
        batch_size = 4 if gradients else 8
        for offset in range(0,len(unit),batch_size):
            if self.objective.budget_exceeded or float(self.objective.time_elapsed)>=self.horizon: raise BudgetDone()
            part = unit[offset:offset+batch_size]
            padded = np.concatenate((part,np.repeat(part[-1:],batch_size-len(part),axis=0)))
            physical = self.space.decode(padded)
            before,count = float(self.objective.time_elapsed),int(self.objective.eval_count)
            if gradients:
                loss,grad,aux = self.objective.vmap_value_and_grad_aux(jnp.asarray(physical))
            else:
                loss,aux = self.objective.vmap_value_aux(jnp.asarray(physical))
                grad = np.zeros_like(physical)
            if int(self.objective.eval_count)==count and self.objective.budget_exceeded:
                raise BudgetDone()
            if int(self.objective.eval_count)-count != batch_size:
                raise ValueError('Objective evaluation accounting differs')
            loss,grad = np.asarray(loss,dtype=float),np.asarray(grad,dtype=float)
            if gradients: raw_gradients.append(grad[:len(part)].copy())
            flags = np.asarray(aux['is_feasible'],dtype=bool).copy()
            raw_flags = flags.copy()
            utilization = [np.asarray(v).reshape(batch_size,-1)/self.objective.power_thresholds[k]
                           for k,v in aux['power_values'].items()]
            violation = sum(np.maximum(u-1,0).sum(axis=1) for u in utilization)
            flags &= np.logical_and.reduce([np.isfinite(u).all(axis=1) for u in utilization])
            elapsed = float(self.objective.time_elapsed)-before
            if gradients:
                self.gradient_batches += 1; self.gradient_seconds += elapsed
            else:
                self.value_batches += 1; self.value_seconds += elapsed
            timely = float(self.objective.time_steps[-1]) <= self.horizon
            calls.append((count+1,float(self.objective.time_steps[-1]),loss.copy(),raw_flags,
                          flags.copy()))
            if not timely: raise BudgetDone()
            # Scoring uses the Objective's public feasibility flag independently
            # of stricter finite-power requirements for subsequent search steps.
            valid = raw_flags & np.isfinite(loss)
            if timely and valid.any():
                index = int(np.argmin(np.where(valid,loss,np.inf)))
                if loss[index]<self.best_loss:
                    self.best_loss,self.best_point = float(loss[index]),padded[index].copy()
                    self.best_eval_count = count+index+1
            result.append((loss[:len(part)],self.space.gradient(padded,grad)[:len(part)],
                           flags[:len(part)],violation[:len(part)]))
        loss,grad,flags,violation = (np.concatenate([r[i] for r in result]) for i in range(4))
        if gradients: self.last_physical_gradient = np.concatenate(raw_gradients)
        self.last_calls = dict(call_start=np.asarray([r[0] for r in calls]),
            call_seconds=np.asarray([r[1] for r in calls]),call_loss=np.asarray([r[2] for r in calls]),
            call_raw_flags=np.asarray([r[3] for r in calls]),call_flags=np.asarray([r[4] for r in calls]))
        return loss,grad,flags,violation,merit(loss,flags,violation)
