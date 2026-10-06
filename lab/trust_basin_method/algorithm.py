"""Measured radius-capped Armijo L-BFGS with archived-best basin renewal."""
import hashlib
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from lab.block_basin_method.donors import Donors
from lab.block_basin_method.evidence import Evidence
from .evaluation import Evaluator,BudgetDone
from .policy import (CHAINS,LIMIT,encode,new_state,proposal,advance,healthy,
                     renewal_targets,renew,initial_selection,direction_models)


def source_identity():
    root = Path(__file__).parents[1]
    paths = list((root/'trust_basin_method').glob('*.py'))
    paths += [root/'block_basin_method'/n for n in ('__init__.py','donors.py','evidence.py','space.py')]
    files = {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(paths)}
    return dict(method='MTB',fork_sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),
                files=files,inherited_optimizer=False)


def arrays(prefix,state):
    return {prefix+key:value for key,value in state.items()}


class Algorithm:
    def __init__(self,assets):
        self.assets,self.directory,self.qualification = Path(assets),None,False
        self.module = SimpleNamespace(source_fork=source_identity())
        self.report = dict(method='MTB',mechanism_executed=False)

    def set_qualification_mode(self): self.qualification = True
    def set_evidence_directory(self,directory): self.directory = Path(directory)
    def get_execution_evidence(self): return self.report

    def optimize(self,objective,init_params=None,random_seed=None,**kwargs):
        if kwargs or init_params is not None:
            raise ValueError('declared method required')
        directory = self.directory
        if directory is None:
            directory = Path(tempfile.mkdtemp(prefix='learn2design-mtb-'))/'method-state'
        import jax.numpy as jnp
        import jax.nn
        from lab.block_basin_method.space import Space
        rng = np.random.default_rng(random_seed)
        donors = Donors(self.assets)
        try: starts,lineage = donors.starts(objective.problem_spec,objective.optimization_pairs,objective.bounds)
        finally: donors.close()
        groups = Space(objective.bounds,objective.optimization_pairs).groups
        base = encode(starts,objective.bounds)
        evidence = Evidence(directory)
        def inverse(u):
            u = jnp.clip(u,1e-12,1.-1e-12)
            return jnp.log(u/(1.-u))
        objective.set_space_mode(True,unit_mapping=jax.nn.sigmoid,inverse_unit_mapping=inverse)
        objective.warmup_vmap_value_aux(batch_size=8)
        objective.warmup_vmap_value_and_grad_aux(batch_size=4)
        objective.start_logging()
        evaluator = Evaluator(objective,600 if self.qualification else objective.max_time)
        self.report = dict(method='MTB',source=self.module.source_fork,qualification=self.qualification,
            mechanism_executed=False,coordinate_policy='Objective sigmoid;bounded logits24',
            initial_screen=1024,chains=CHAINS,memory=6,donor_topologies=lineage,
            floating_replay='exact same-runtime arithmetic;raw decisions and copied states exact')
        state = None; steps = accepted = curvatures = renewed = rejected = invalid = 0
        renew_attempts = curvature_continued = 0; initial_best = np.inf; last = None
        try:
            pool = [*base]
            for i in range(896):
                scale = (.05,.2,.6)[i%3]
                pool.append(np.clip(base[i%len(base)]+rng.normal(0,scale,base.shape[1]),-LIMIT,LIMIT))
            pool = np.asarray(pool)
            losses,_,flags = evaluator.evaluate(pool)
            initial_best = evaluator.best_loss
            order = np.argsort(np.where(flags&np.isfinite(losses),losses,np.inf),kind='stable')
            shortlist = pool[order[:64]]
            evidence.transition(-3,float(objective.time_elapsed),pool=pool,loss=losses,flags=flags,
                selected=order[:64],initial_best=np.asarray(initial_best),**evaluator.last_calls)
            loss,gradient,feasible = evaluator.evaluate(shortlist,True)
            chosen = initial_selection(shortlist,loss,gradient,feasible)
            state = new_state(shortlist[chosen],loss[chosen],gradient[chosen])
            evidence.transition(-4,float(objective.time_elapsed),points=shortlist,loss=loss,
                gradient=gradient,flags=feasible,chosen=chosen,**arrays('after_',state),**evaluator.last_calls)
            while not objective.budget_exceeded:
                before = state
                trial = proposal(before)
                loss,gradient,feasible = evaluator.evaluate(trial,True)
                state,keep,curvature = advance(before,trial,loss,gradient,feasible)
                accepted += int(keep.sum()); curvatures += int(curvature.sum())
                curvature_continued += int((keep & (before['count']>0) & ~direction_models(before)[1]).sum())
                rejected += int((~keep).sum()); invalid += int((~np.isfinite(gradient).all(axis=1)).sum())
                last = dict(**arrays('before_',before),trial=trial,loss=loss,gradient=gradient,flags=feasible,
                            accepted=keep,curvature=curvature,**arrays('after_',state),**evaluator.last_calls)
                if self.qualification or steps<32 or steps%32==0:
                    evidence.transition(steps,float(objective.time_elapsed),kind=np.asarray('local'),**last)
                targets = renewal_targets(state)
                if len(targets):
                    points = []
                    incumbent = state['x'][int(np.argmin(state['loss']))]
                    rng_state = json.dumps(rng.bit_generator.state)
                    for i in range(len(targets)):
                        number = renew_attempts+i
                        if number%2==0:
                            point = pool[order[(16+number//2)%len(order)]].copy()
                            point += rng.normal(0,.1,len(point))
                        else:
                            point = incumbent.copy(); group = groups[int(rng.integers(len(groups)))]
                            point[group] += rng.normal(0,.5,len(group))
                        points.append(np.clip(point,-LIMIT,LIMIT))
                    points = np.asarray(points); before = state
                    loss,gradient,feasible = evaluator.evaluate(points,True)
                    state,valid = renew(before,targets,points,loss,gradient,feasible)
                    evidence.transition(steps,float(objective.time_elapsed),kind=np.asarray('renewal'),
                        targets=targets,points=points,rng_state=np.asarray(rng_state),
                        renewal_number=np.asarray(renew_attempts),**arrays('before_',before),
                        **arrays('after_',state),loss=loss,gradient=gradient,flags=feasible,
                        accepted=valid,**evaluator.last_calls)
                    renew_attempts += len(targets); renewed += int(valid.sum())
                    last = None
                steps += 1
        except BudgetDone:
            pass
        finally:
            productive = bool(accepted>0 and curvatures>0 and curvature_continued>0 and np.isfinite(initial_best)
                and initial_best-evaluator.best_loss>1e-6*max(1.,abs(initial_best)))
            self.report.update(mechanism_executed=bool(state is not None and steps>=2),
                qualification_productive=productive,steps=steps,accepted_steps=accepted,
                curvature_pairs=curvatures,rejected_steps=rejected,invalid_gradient_trials=invalid,
                curvature_continued_steps=curvature_continued,
                renewal_attempts=renew_attempts,renewals=renewed,
                initial_best=None if not np.isfinite(initial_best) else initial_best,
                gradient_batches=evaluator.gradient_batches,value_batches=evaluator.value_batches)
            evidence.finish(self.report,**({} if state is None else arrays('state_',state)),
                best_point=np.asarray([]) if evaluator.best_point is None else evaluator.best_point,
                best_loss=np.asarray(evaluator.best_loss),best_eval_count=np.asarray(evaluator.best_eval_count),
                **evaluator.best_receipt,
                **({} if last is None else arrays('last_',last)))
        if evaluator.best_point is None: raise ValueError('no feasible measured incumbent')
        # The public Objective has already logged/scored every feasible visit.
        lower,upper = np.asarray(objective.bounds,dtype=float)
        return lower+(upper-lower)/(1.+np.exp(-evaluator.best_point))
