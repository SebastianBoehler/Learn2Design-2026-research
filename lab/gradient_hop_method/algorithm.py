"""Persistent conjugate-gradient basins and privately refined hop challengers."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from lab.block_basin_method.donors import Donors
from lab.block_basin_method.evidence import Evidence
from .policy import Space,directions,acceptable,hop
from .evaluation import Evaluator,BudgetDone


def source_identity():
    root = Path(__file__).parents[1]
    paths = list((root/'gradient_hop_method').glob('*.py'))
    paths += [root/'block_basin_method'/name for name in ('__init__.py','space.py','donors.py','evidence.py')]
    files = {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(paths)}
    digest = hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    return dict(method='GHB',fork_sha256=digest,files=files,inherited_optimizer=False,
                implementation='projected Polak-Ribiere plus refined component hops')


class Algorithm:
    def __init__(self,assets):
        self.assets,self.directory,self.qualification = Path(assets),None,False
        self.module = SimpleNamespace(source_fork=source_identity())
        self.report = dict(method='GHB',mechanism_executed=False)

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
        evaluator = Evaluator(objective,space)
        pool = space.encode(starts)
        step = accepted = hops = hop_admissions = refined = 0
        hop_active = False; age = 0; slot = -1; parent = None
        previous_gradient = previous_direction = None
        x = pool[:8].copy(); losses = scores = np.full(8,np.inf)
        next_snapshot = 1800.; transition_rows = []; next_trial = 0
        self.report = dict(method='GHB',source=self.module.source_fork,
            qualification=self.qualification,mechanism_executed=False,
            donor_topologies=lineage,blocks=[g.tolist() for g in space.groups],
            initialization='charged 64 donors; eight ranked diverse basins',
            hop_refinement_steps=32,local_solver='projected Polak-Ribiere+',adam_steps=0)
        try:
            initial = evaluator.evaluate(pool[:64])[4]
            order = np.argsort(initial,kind='stable')
            # Rank then maximize separation among the best 32 screened donors.
            selected = [int(order[0])]
            while len(selected)<8:
                eligible = [int(i) for i in order[:32] if i not in selected]
                distance = [min(np.linalg.norm(pool[i]-pool[j]) for j in selected) for i in eligible]
                selected.append(eligible[int(np.argmax(distance))])
            x = pool[selected].copy()
            previous_gradient = previous_direction = np.zeros_like(x)
            reset = np.ones(8,bool)
            while not objective.budget_exceeded:
                loss,gradient,flags,violation,score = evaluator.evaluate(x,True)
                physical_gradient = evaluator.last_physical_gradient.copy()
                losses,scores = loss.copy(),score.copy()
                before = x.copy()
                direction,projected,beta = directions(x,gradient,previous_gradient,previous_direction,reset)
                after = x.copy(); new_loss,new_score = loss.copy(),score.copy()
                moved = np.zeros(8,bool); trials = []; measures = []
                for halving in range(8):
                    if moved.all() or objective.budget_exceeded: break
                    candidate = np.clip(x+(2.**-halving)*direction,0,1)
                    candidate[moved] = after[moved]
                    tl,tg,tf,tv,ts = evaluator.evaluate(candidate)
                    keep = acceptable(loss,score,gradient,candidate-x,tl,ts)&~moved
                    after[keep] = candidate[keep]; new_loss[keep] = tl[keep]; new_score[keep] = ts[keep]
                    moved |= keep
                    trials.append(candidate); measures.append((tl,tf,tv,ts,keep.copy()))
                    if not np.any(direction[~moved]): break
                if step<64 or objective.time_elapsed>=next_snapshot:
                    evidence.transition(step,float(objective.time_elapsed),before=before,loss=loss,
                        gradient=gradient,physical_gradient=physical_gradient,flags=flags,violation=violation,score=score,
                        previous_gradient=previous_gradient,previous_direction=previous_direction,reset=reset,
                        direction=direction,projected=projected,beta=beta,trials=np.asarray(trials),
                        trial_loss=np.asarray([r[0] for r in measures]),trial_flags=np.asarray([r[1] for r in measures]),
                        trial_violation=np.asarray([r[2] for r in measures]),trial_score=np.asarray([r[3] for r in measures]),
                        trial_keep=np.asarray([r[4] for r in measures]),after=after,after_loss=new_loss,
                        after_score=new_score,moved=moved,hop_slot=np.asarray(slot if hop_active else -1))
                    if objective.time_elapsed>=next_snapshot: next_snapshot += 1800
                previous_gradient,previous_direction = projected,direction
                reset = ~moved
                x,losses,scores = after,new_loss,new_score
                accepted += int(moved.sum()); step += 1
                if hop_active:
                    refined += 1; age += 1
                    if age>=32:
                        admit = bool(scores[slot]<parent[2])
                        transition_rows.append([step,slot,age,int(admit),parent[2],scores[slot]])
                        hop_admissions += int(admit)
                        evidence.transition(-2,float(objective.time_elapsed),population=x,scores=scores,
                            parent_point=parent[0],parent_loss=np.asarray(parent[1]),parent_score=np.asarray(parent[2]),
                            slot=np.asarray(slot),age=np.asarray(age),admit=np.asarray(admit))
                        if not admit: x[slot],losses[slot],scores[slot] = parent
                        previous_gradient[slot] = previous_direction[slot] = 0; reset[slot] = True
                        hop_active = False; next_trial = step+8
                if not hop_active and step>=8 and step>=next_trial and not objective.budget_exceeded:
                    state = json.dumps(rng.bit_generator.state)
                    slot,incumbent,donor,block,radius,candidate = hop(x,scores,space.groups,hops,rng)
                    evidence.transition(-1,float(objective.time_elapsed),population=x,scores=scores,
                        candidate=candidate,slot=np.asarray(slot),incumbent=np.asarray(incumbent),
                        donor=np.asarray(donor),block=np.asarray(block),radius=np.asarray(radius),
                        serial=np.asarray(hops),rng_state=np.asarray(state))
                    parent = (x[slot].copy(),float(losses[slot]),float(scores[slot]))
                    x[slot] = candidate; previous_gradient[slot] = previous_direction[slot] = 0
                    reset[slot] = True; hop_active = True; age = 0; hops += 1
        except BudgetDone:
            pass
        finally:
            self.report.update(steps=step,accepted_moves=accepted,hop_proposals=hops,
                hop_refinement_updates=refined,hop_admissions=hop_admissions,
                gradient_calls=evaluator.gradient_batches,value_batches=evaluator.value_batches,
                gradient_seconds=evaluator.gradient_seconds,value_seconds=evaluator.value_seconds,
                mechanism_executed=step>=2 and accepted>0 and hops>0 and refined>=2)
            evidence.finish(self.report,population=x,losses=losses,scores=scores,
                previous_gradient=np.zeros_like(x) if previous_gradient is None else previous_gradient,
                previous_direction=np.zeros_like(x) if previous_direction is None else previous_direction,
                hop_closures=np.asarray(transition_rows).reshape(-1,6),
                pending_parent=np.asarray([]) if parent is None else parent[0],
                pending_parent_loss=np.asarray(np.inf if parent is None else parent[1]),
                pending_parent_score=np.asarray(np.inf if parent is None else parent[2]),
                pending_slot=np.asarray(slot if hop_active else -1),
                best_point=np.asarray([]) if evaluator.best_point is None else evaluator.best_point)
        if evaluator.best_point is None: raise ValueError('no measured feasible incumbent')
        return space.decode(evaluator.best_point)
