"""Persistent physical block refinement with incumbent-protected donor renewal."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from .space import Space,merit,select
from .donors import Donors
from .evidence import Evidence


def source_identity():
    files = {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(Path(__file__).parent.glob('*.py'))}
    digest = hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    return dict(method='PBS',fork_sha256=digest,implementation='new physical block search',
                inherited_optimizer=False,files=files)


class Algorithm:
    def __init__(self, assets):
        self.assets = Path(assets); self.directory = None; self.qualification = False
        self.module = SimpleNamespace(source_fork=source_identity())
        self.report = dict(method='PBS',mechanism_executed=False,qualification=False)

    def set_qualification_mode(self): self.qualification = True
    def set_evidence_directory(self,directory): self.directory = Path(directory)
    def get_execution_evidence(self): return self.report

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        import jax.numpy as jnp
        if kwargs or init_params is not None:
            raise ValueError('PBS does not accept undeclared initialization or overrides')
        if self.directory is None: raise ValueError('explicit evidence directory required')
        evidence = Evidence(self.directory); rng = np.random.default_rng(random_seed)
        # Only documented public context and Objective-provided JIT before logging.
        space = Space(objective.bounds,objective.optimization_pairs)
        donors = Donors(self.assets)
        try:
            starts,lineage = donors.starts(objective.problem_spec,objective.optimization_pairs,objective.bounds)
        finally: donors.close()
        objective.set_space_mode(False)
        objective.warmup_vmap_value_aux(batch_size=8)
        objective.start_logging()
        calls = 0
        def evaluate(points):
            nonlocal calls
            values = np.full(len(points),np.inf)
            losses = values.copy(); flags = np.zeros(len(points),bool); violations = values.copy()
            for offset in range(0,len(points),8):
                if objective.budget_exceeded: break
                batch = space.decode(points[offset:offset+8])
                loss,aux = objective.vmap_value_aux(jnp.asarray(batch))
                loss = np.asarray(loss,dtype=np.float64); feasible = np.asarray(aux['is_feasible'])
                utilization = [np.asarray(v,dtype=np.float64).reshape(len(batch),-1)/objective.power_thresholds[g]
                               for g,v in aux['power_values'].items()]
                violation = sum(np.maximum(u-1,0).sum(axis=1) for u in utilization)
                physical = np.logical_and.reduce([np.isfinite(u).all(axis=1) for u in utilization])
                values[offset:offset+8] = merit(loss,feasible & physical,violation)
                losses[offset:offset+8]=loss; flags[offset:offset+8]=feasible & physical
                violations[offset:offset+8]=violation
                calls += 1
            return values,losses,flags,violations
        pool = space.encode(starts)
        initial = evaluate(pool[:64])[0]; chosen = np.argsort(initial,kind='stable')[:32]
        population,scores = pool[chosen].copy(),initial[chosen].copy()
        radii = np.full((32,len(space.groups)),.02)
        idle = np.zeros(32,dtype=int); step = accepted = restarts = 0; next_snapshot = 1800.
        restart_cursor = 64; renewal_rows = []
        self.report = dict(method='PBS',qualification=self.qualification,
            source=self.module.source_fork,mechanism_executed=False,gradient_calls=0,
            initialization='public nearest donors, charged 64-candidate screening',
            donor_topologies=lineage,blocks=[g.tolist() for g in space.groups])
        try:
            while not objective.budget_exceeded:
                random_state = json.dumps(rng.bit_generator.state)
                trials,blocks = space.proposals(population,radii,step,rng)
                values,losses,flags,violations = [v.reshape(32,2) for v in evaluate(trials.reshape(-1,population.shape[1]))]
                after,new_scores,scale,picks,improved = select(population,scores,trials,values,radii,blocks)
                if step<64 or objective.time_elapsed>=next_snapshot:
                    evidence.transition(step,float(objective.time_elapsed),before=population,scores=scores,
                        trials=trials,trial_scores=values,radii=radii,blocks=blocks,
                        after=after,after_scores=new_scores,after_radii=scale,picks=picks,improved=improved,
                        losses=losses,feasible=flags,violations=violations,rng_state=np.asarray(random_state))
                    if objective.time_elapsed>=next_snapshot: next_snapshot += 1800
                population,scores,radii = after,new_scores,scale
                accepted += int(improved.sum()); idle = np.where(improved,0,idle+1); step += 1
                if objective.budget_exceeded: break
                incumbent = int(np.argmin(scores))
                # Renew one stagnant non-incumbent basin; preserve the best chain.
                stale = np.flatnonzero((idle>=4*len(space.groups)) & (np.arange(32)!=incumbent))
                if len(stale):
                    slot = int(stale[np.argmax(scores[stale])])
                    index = restart_cursor%len(pool); restart_cursor += 1
                    points = np.repeat(pool[index:index+1],8,axis=0)
                    renewed = evaluate(points)[0]
                    if np.isfinite(renewed[0]):
                        renewal_rows.append([step,slot,index,incumbent,float(scores[slot]),float(renewed[0])])
                        population[slot]=pool[index]; scores[slot]=renewed[0]
                        radii[slot]=.02; idle[slot]=0; restarts += 1
        finally:
            self.report.update(mechanism_executed=step>=2,steps=step,accepted_moves=accepted,
                               donor_renewals=restarts,value_batches=calls)
            self.report = evidence.finish(self.report,population=population,scores=scores,
                                          radii=radii,idle=idle,renewals=np.asarray(renewal_rows).reshape(-1,6),rng_state=np.asarray(json.dumps(rng.bit_generator.state)))
        return space.decode(population[int(np.argmin(scores))])
