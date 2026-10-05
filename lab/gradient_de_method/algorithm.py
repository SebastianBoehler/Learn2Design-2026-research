"""Persistent exact-gradient basins and independently refined DE children."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from lab.block_basin_method.donors import Donors
from lab.block_basin_method.evidence import Evidence
from .policy import Space, update, proposals, select
from .evaluation import Evaluator, BudgetDone


def source_identity():
    root = Path(__file__).parents[1]
    paths = list((root/'gradient_de_method').glob('*.py'))
    paths += [root/'block_basin_method'/name for name in ('__init__.py','space.py','donors.py','evidence.py')]
    files = {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(paths)}
    digest = hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    return dict(method='GADE',fork_sha256=digest,files=files,inherited_optimizer=False,
                implementation='persistent projected Adam and refined component differential evolution')


def state(points):
    return dict(x=points.copy(),m=np.zeros_like(points),v=np.zeros_like(points),
                age=np.zeros(len(points),dtype=np.int64))


def arrays(prefix, values):
    return {prefix+key:value for key,value in values.items()}


class Algorithm:
    def __init__(self,assets):
        self.assets,self.directory,self.qualification = Path(assets),None,False
        self.module = SimpleNamespace(source_fork=source_identity())
        self.report = dict(method='GADE',mechanism_executed=False)

    def set_qualification_mode(self): self.qualification = True
    def set_evidence_directory(self,directory): self.directory = Path(directory)
    def get_execution_evidence(self): return self.report

    def optimize(self,objective,init_params=None,random_seed=None,**kwargs):
        if kwargs or init_params is not None or self.directory is None:
            raise ValueError('explicit evidence and declared initialization required')
        rng = np.random.default_rng(random_seed)
        space = Space(objective.bounds,objective.optimization_pairs)
        donors = Donors(self.assets)
        try: starts,lineage = donors.starts(objective.problem_spec,objective.optimization_pairs,objective.bounds)
        finally: donors.close()
        evidence = Evidence(self.directory)
        objective.set_space_mode(False)
        objective.warmup_vmap_value_aux(batch_size=8)
        objective.warmup_vmap_value_and_grad_aux(batch_size=4)
        objective.start_logging()
        evaluator = Evaluator(objective,space,horizon=600 if self.qualification else None)
        pool = space.encode(starts)
        parents = state(pool[:16]); best = state(pool[:16])
        scores = np.full(16,np.inf)
        generation = parent_updates = child_updates = admitted = proposals_count = 0
        nonfinite_gradient_coordinates = 0
        child = state(pool[:4]); child_best = state(pool[:4]); child_scores = np.full(4,np.inf)
        targets = np.array([],dtype=np.int64); pending = False; stage = 'initialization'
        last_parent = {}
        self.report = dict(method='GADE',source=self.module.source_fork,
            qualification=self.qualification,mechanism_executed=False,
            donor_topologies=lineage,blocks=[g.tolist() for g in space.groups],
            initialization='charged 64 donors;16 ranked diverse persistent basins',
            parent_steps_per_generation=64,child_steps_per_generation=16,
            children_per_generation=4,differential_scale=.5,crossover_probability=.5,
            local_solver='projected physical/log Adam with per-trajectory counter',
            rejected_child_samples_count_for_score=True)

        def advance(current, saved, merit_scores, kind, index):
            nonlocal nonfinite_gradient_coordinates,last_parent
            loss,gradient,flags,violation,measured = evaluator.evaluate(current['x'],True)
            physical_gradient = evaluator.last_physical_gradient.copy()
            improved = measured<merit_scores
            for key in saved: saved[key][improved] = current[key][improved]
            merit_scores[improved] = measured[improved]
            progress = float(objective.budget_progress_fraction)
            after = dict(zip(('x','m','v','age'),update(**current,gradient=gradient,progress=progress)))
            if kind=='parent':
                last_parent = dict(**arrays('last_parent_before_',current),
                    last_parent_gradient=gradient,last_parent_progress=np.asarray(progress),
                    **arrays('last_parent_',evaluator.last_calls))
            nonfinite_gradient_coordinates += int((~np.isfinite(gradient)).sum())
            if generation<2 or kind=='child' or index in (0,1,63,15):
                evidence.transition(generation,float(objective.time_elapsed),
                    kind=np.asarray(kind),index=np.asarray(index),progress=np.asarray(progress),
                    **arrays('before_',current),**arrays('after_',after),
                    physical_gradient=physical_gradient,gradient=gradient,
                    loss=loss,flags=flags,violation=violation,measured=measured,
                    best_improved=improved,**arrays('best_',saved),best_scores=merit_scores,
                    **evaluator.last_calls)
            return after

        try:
            initial_loss,_,initial_flags,initial_violation,initial = evaluator.evaluate(pool[:64])
            order = np.argsort(initial,kind='stable')
            chosen = [int(order[0])]
            while len(chosen)<16:
                available = [int(i) for i in order[:32] if i not in chosen]
                distance = [min(np.linalg.norm(pool[i]-pool[j]) for j in chosen) for i in available]
                chosen.append(available[int(np.argmax(distance))])
            parents = state(pool[chosen]); best = state(pool[chosen])
            evidence.transition(-3,float(objective.time_elapsed),pool=pool[:64],
                initial_scores=initial,selected=np.asarray(chosen),**arrays('parent_',parents),
                initial_loss=initial_loss,initial_flags=initial_flags,initial_violation=initial_violation,
                **evaluator.last_calls)
            while not objective.budget_exceeded:
                stage = 'parents'
                for index in range(64):
                    parents = advance(parents,best,scores,'parent',index)
                    parent_updates += 1
                rng_state = json.dumps(rng.bit_generator.state)
                targets,points,abc,masks,incumbent = proposals(best['x'],scores,space.groups,rng)
                child = state(points); child_best = state(points); child_scores = np.full(4,np.inf)
                pending = True; proposals_count += 4; stage = 'children'
                evidence.transition(-1,float(objective.time_elapsed),generation=np.asarray(generation),
                    rng_state=np.asarray(rng_state),targets=targets,donors=abc,masks=masks,
                    incumbent=np.asarray(incumbent),points=points,parent_scores=scores,
                    **arrays('parent_',parents),**arrays('parent_best_',best))
                for index in range(16):
                    child = advance(child,child_best,child_scores,'child',index)
                    child_updates += 1
                # Score the sixteenth update before comparing its measured state.
                loss,gradient,flags,violation,measured = evaluator.evaluate(child['x'],True)
                prior_child_best = {key:value.copy() for key,value in child_best.items()}
                prior_child_scores = child_scores.copy()
                improving = measured<child_scores
                for key in child_best: child_best[key][improving] = child[key][improving]
                child_scores[improving] = measured[improving]
                after,new_scores,keep = select(parents,child_best,targets,scores,child_scores)
                after_best = {key:value.copy() for key,value in best.items()}
                for key in after_best: after_best[key][targets[keep]] = child_best[key][keep]
                evidence.transition(-2,float(objective.time_elapsed),generation=np.asarray(generation),
                    targets=targets,accepted=keep,parent_scores=scores,child_scores=child_scores,
                    after_scores=new_scores,**arrays('parent_',parents),**arrays('child_',child),
                    **arrays('child_best_',child_best),**arrays('after_',after),
                    final_loss=loss,final_gradient=gradient,final_flags=flags,
                    final_violation=violation,final_measured=measured,final_improving=improving,
                    **arrays('prior_child_best_',prior_child_best),prior_child_scores=prior_child_scores,
                    **evaluator.last_calls)
                parents,best,scores = after,after_best,new_scores
                admitted += int(keep.sum()); generation += 1; pending = False
        except BudgetDone:
            pass
        finally:
            self.report.update(generations=generation,parent_updates=parent_updates,
                child_updates=child_updates,proposals=proposals_count,admissions=admitted,
                nonfinite_gradient_coordinates=nonfinite_gradient_coordinates,
                gradient_calls=evaluator.gradient_batches,value_batches=evaluator.value_batches,
                gradient_seconds=evaluator.gradient_seconds,value_seconds=evaluator.value_seconds,
                pending_challengers=pending,final_stage=stage,
                mechanism_executed=generation>=1 and parent_updates>=65 and child_updates>=16)
            evidence.finish(self.report,**arrays('parent_',parents),**arrays('best_',best),scores=scores,
                **arrays('pending_child_',child),**arrays('pending_child_best_',child_best),
                pending_child_scores=child_scores,pending_targets=targets,
                best_point=np.asarray([]) if evaluator.best_point is None else evaluator.best_point,
                best_loss=np.asarray(evaluator.best_loss),best_eval_count=np.asarray(evaluator.best_eval_count),
                **last_parent)
        if evaluator.best_point is None: raise ValueError('no measured feasible incumbent')
        return space.decode(evaluator.best_point)
