"""Public unbounded Objective calls; invalid derivatives never become zero."""
import numpy as np


class BudgetDone(Exception):
    pass


class Evaluator:
    def __init__(self,objective,horizon):
        self.objective,self.horizon = objective,float(horizon)
        self.best_loss,self.best_point,self.best_eval_count = np.inf,None,-1
        self.gradient_batches = self.value_batches = 0
        self.best_receipt = {}

    def evaluate(self,points,gradients=False):
        import jax.numpy as jnp
        points = np.asarray(points,dtype=float)
        if points.ndim != 2 or not len(points) or not np.isfinite(points).all():
            raise ValueError('evaluation requires finite nonempty point matrix')
        batch = 4 if gradients else 8
        parts,calls = [],[]
        for offset in range(0,len(points),batch):
            if self.objective.budget_exceeded or self.objective.time_elapsed>=self.horizon:
                raise BudgetDone()
            part = points[offset:offset+batch]
            padded = np.concatenate((part,np.repeat(part[-1:],batch-len(part),axis=0)))
            count = int(self.objective.eval_count)
            if gradients:
                loss,gradient,aux = self.objective.vmap_value_and_grad_aux(jnp.asarray(padded))
                self.gradient_batches += 1
            else:
                loss,aux = self.objective.vmap_value_aux(jnp.asarray(padded))
                gradient = np.zeros_like(padded); self.value_batches += 1
            if int(self.objective.eval_count)-count!=batch:
                if self.objective.budget_exceeded: raise BudgetDone()
                raise ValueError('Objective accounting differs')
            loss,gradient = np.asarray(loss,dtype=float),np.asarray(gradient,dtype=float)
            flags = np.asarray(aux['is_feasible'],dtype=bool).copy()
            if loss.shape != (batch,) or gradient.shape != padded.shape or flags.shape != (batch,):
                raise ValueError('Objective batch shape differs')
            seconds = float(self.objective.time_steps[-1])
            if seconds>self.horizon: raise BudgetDone()
            valid = flags&np.isfinite(loss)
            if valid.any():
                index = int(np.argmin(np.where(valid,loss,np.inf)))
                if loss[index]<self.best_loss:
                    self.best_loss,self.best_point = float(loss[index]),padded[index].copy()
                    self.best_eval_count = count+index+1
                    self.best_receipt = dict(best_call_start=np.asarray(count+1),
                        best_call_seconds=np.asarray(seconds),best_call_points=padded.copy(),
                        best_call_loss=loss.copy(),best_call_flags=flags.copy())
            calls.append((count+1,seconds,loss.copy(),flags.copy(),padded.copy()))
            parts.append((loss[:len(part)],gradient[:len(part)],flags[:len(part)]))
        self.last_calls = dict(call_start=np.asarray([c[0] for c in calls]),
            call_seconds=np.asarray([c[1] for c in calls]),
            call_loss=np.asarray([c[2] for c in calls]),call_flags=np.asarray([c[3] for c in calls]),
            call_points=np.asarray([c[4] for c in calls]))
        return tuple(np.concatenate([p[i] for p in parts]) for i in range(3))
