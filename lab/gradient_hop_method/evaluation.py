"""Charged public Objective calls with fixed memory-bounded batch shapes."""
import numpy as np
from .policy import merit


class BudgetDone(Exception):
    pass


class Evaluator:
    def __init__(self, objective, space):
        self.objective,self.space = objective,space
        self.gradient_batches = self.value_batches = 0
        self.best_loss,self.best_point = np.inf,None
        self.gradient_seconds = self.value_seconds = 0.

    def evaluate(self, unit, gradients=False):
        import jax.numpy as jnp
        result = []
        raw_gradients = []
        batch_size = 4 if gradients else 8
        for offset in range(0,len(unit),batch_size):
            if self.objective.budget_exceeded: raise BudgetDone()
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
            utilization = [np.asarray(v).reshape(batch_size,-1)/self.objective.power_thresholds[k]
                           for k,v in aux['power_values'].items()]
            violation = sum(np.maximum(u-1,0).sum(axis=1) for u in utilization)
            flags &= np.logical_and.reduce([np.isfinite(u).all(axis=1) for u in utilization])
            elapsed = float(self.objective.time_elapsed)-before
            if gradients:
                self.gradient_batches += 1; self.gradient_seconds += elapsed
            else:
                self.value_batches += 1; self.value_seconds += elapsed
            timely = float(self.objective.time_steps[-1]) <= self.objective.max_time
            valid = flags & np.isfinite(loss)
            if timely and valid.any():
                index = int(np.argmin(np.where(valid,loss,np.inf)))
                if loss[index]<self.best_loss:
                    self.best_loss,self.best_point = float(loss[index]),padded[index].copy()
            result.append((loss[:len(part)],self.space.gradient(padded,grad)[:len(part)],
                           flags[:len(part)],violation[:len(part)]))
        loss,grad,flags,violation = (np.concatenate([r[i] for r in result]) for i in range(4))
        if gradients: self.last_physical_gradient = np.concatenate(raw_gradients)
        return loss,grad,flags,violation,merit(loss,flags,violation)
