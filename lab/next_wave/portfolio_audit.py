"""Observe fixed source populations, evaluated optimizer states and restart ancestry."""
import time
import numpy as np
from lab.public_reference.screen_audit import retain


class Audit:
    def __init__(self, directory, row):
        self.directory = directory
        self.ids = np.arange(16, dtype=np.int64)
        self.best_ids = self.ids.copy()
        self.population = np.repeat(np.arange(2), 8)
        self.next_id = 16
        self.pending = False
        self.evaluation_counts = None
        self.record = row['portfolio_audit'] = dict(events=[], states=[], seconds=0.,
            population=self.population.tolist(), corrected_slots=list(range(0, 16, 2)),
            lineage_scope='fixed source populations; donor restarts replace initial ancestry')

    def state(self, kind, step, obj, X, m, v, age, best_x, best_merit, **extra):
        started = time.perf_counter()
        arrays = dict(x=np.asarray(X), m=np.asarray(m), v=np.asarray(v),
            age=np.asarray(age), best_x=np.asarray(best_x), best_merit=np.asarray(best_merit),
            lineage=self.ids.copy(), best_lineage=self.best_ids.copy(),
            population=self.population, step=np.asarray(step), seconds=np.asarray(obj.time_elapsed))
        arrays.update({k: np.asarray(value) for k, value in extra.items()})
        number = len(self.record['states'])
        item = retain(self.directory/f'portfolio-state-{number:06d}.npz', arrays)
        self.record['states'].append(dict(kind=kind, **item))
        self.record['seconds'] += time.perf_counter()-started

    def evaluated(self, step, obj, X, m, v, age, best_x, best_merit, losses, grad, feasible, penalty):
        if step == 1 or step % 50 == 0 or self.pending:
            before, after = self.evaluation_counts
            kind = 'evaluated-before-update' if after-before == 16 else 'incomplete-return-before-update'
            self.state(kind, step, obj, X, m, v, age, best_x, best_merit,
                       loss=losses, grad=grad, feasible=feasible, penalty=penalty,
                       eval_count_before=before, eval_count_after=after)
            self.pending = False
        merit = np.where(np.asarray(feasible), np.asarray(losses), 1e3+np.asarray(penalty))
        better = np.isfinite(merit) & (merit < best_merit)
        self.best_ids[better] = self.ids[better]

    def birth(self, kind, step, slot, parent=None, donor=None):
        if parent is not None and self.population[slot] != self.population[parent]:
            raise ValueError('portfolio parent crossed protected source population')
        event = dict(kind=kind, step=int(step), slot=int(slot),
                     population=int(self.population[slot]), lineage=self.next_id)
        if parent is not None:
            event.update(parent_slot=int(parent), parent_lineage=int(self.best_ids[parent]))
        if donor is not None:
            topology, distance, loss, index = donor
            event['donor'] = dict(topology=str(topology), entry_index=int(index),
                                  distance=float(distance), loss=float(loss))
        self.ids[slot] = self.next_id
        self.next_id += 1
        self.record['events'].append(event)
        self.pending = True

    def selection(self, step, destinations, parents):
        for slot, parent in zip(destinations, parents, strict=True):
            self.birth('selection', step, int(slot), parent=int(parent))

    def donor(self, step, slot, donor):
        self.birth('donor-restart', step, int(slot), donor=donor)

    def rescue(self, step, slot, from_best):
        self.birth('best-rescue' if from_best else 'uniform-rescue', step, int(slot),
                   parent=int(slot) if from_best else None)
