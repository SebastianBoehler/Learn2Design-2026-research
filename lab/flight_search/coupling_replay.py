"""Source-specific replay of every COUPLING evaluation and coordinate reset."""
import json
from types import SimpleNamespace
import numpy as np
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import clean
from . import coupling


def validate(directory, row):
    events = [json.loads(line) for line in (directory / 'events.jsonl').read_text().splitlines()]
    events = [e for e in events if e['event'].startswith('coupling_')]
    if not events or events[0]['event'] != 'coupling_start' or events[-1]['event'] != 'coupling_finish':
        raise ValueError('COUPLING event boundary missing')
    def shards():
        for item in row['search_evidence']['evaluation_shards']:
            with np.load(directory / item['file'], allow_pickle=False) as data:
                for offset in range(0, len(data['loss']), 4):
                    yield {k:data[k][offset:offset+4].copy() for k in data.files}
    iterator = iter(shards())
    pending = next(iterator, None)
    with np.load(directory / 'coupling-initial.npz', allow_pickle=False) as data:
        mask = data['reflectivity_mask'].copy()
    # Source replay needs only role mask and valid bounds: simulator calls are absent.
    obj = SimpleNamespace(optimization_pairs=[(str(i),'reflectivity' if v else 'other')
                          for i,v in enumerate(mask)],
                          bounds=np.vstack([np.zeros(len(mask)),np.ones(len(mask))]))
    class Replay:
        event_index = 0
        obj = None
        @property
        def elapsed(self):
            event = events[self.event_index]
            return event.get('local_started_seconds',event.get('update_seconds',event['seconds']))
        @property
        def exhausted(self):
            event = events[self.event_index]
            return event['event'] == 'coupling_finish' or (
                event['event'] == 'coupling_step' and not event['updated'])
        def evaluate(self, points, gradients=False):
            nonlocal pending
            parts = []
            for offset in range(0,16,4):
                if pending is None:
                    raise BudgetDone()
                np.testing.assert_allclose(pending['points'],points[offset:offset+4],rtol=1e-13,atol=1e-13)
                if not gradients or not pending['gradient_call'].all() or not pending['requested'].all():
                    raise ValueError('COUPLING requires complete useful gradient batches')
                parts.append(pending)
                pending = next(iterator,None)
            event = events[self.event_index]
            if event['event'] != 'coupling_step' or event['update_seconds'] < max(float(p['seconds'].max()) for p in parts):
                raise ValueError('COUPLING update clock differs')
            return SimpleNamespace(**{k:np.concatenate([p[k] for p in parts])
                                      for k in ('loss','grad','feasible','penalty')})
        def retain(self,name,arrays):
            with np.load(directory / (name+'.npz'),allow_pickle=False) as saved:
                if set(saved.files) != set(arrays):
                    raise ValueError('COUPLING snapshot fields differ')
                for key in arrays:
                    np.testing.assert_allclose(saved[key],arrays[key],rtol=1e-13,atol=1e-13)
            event = events[self.event_index]
            return event.get('initial',event.get('retained'))
        def record(self,event,**data):
            expected = dict(events[self.event_index])
            expected.pop('seconds')
            if expected != clean(dict(event=event,**data)):
                raise ValueError('COUPLING replay event differs')
            self.event_index += 1
    replay = Replay()
    replay.obj = obj
    with np.load(directory / row['selected_starts']['file'],allow_pickle=False) as data:
        starts = data['candidates'].copy()
    try:
        coupling.run(replay,starts,None,None,np.random.default_rng(row['assignment']['proposal_seed']))
    except BudgetDone:
        pass
    if replay.event_index != len(events) or pending is not None:
        raise ValueError('COUPLING replay incomplete')
    finish = events[-1]
    return dict(waves=finish['waves'], transitions=finish['transitions'],
                final_a=finish['a'], replay='all_gradients_mapping_states_and_resets')
