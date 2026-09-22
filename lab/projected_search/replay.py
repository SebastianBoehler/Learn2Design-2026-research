"""Replay every gradient/value batch and exact recorded policy transition."""
import json
from types import SimpleNamespace
import numpy as np
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import clean


def validate(directory, row):
    from .solver import run
    events = [json.loads(line) for line in (directory/'events.jsonl').read_text().splitlines()]
    events = [e for e in events if e['event'].startswith('projected_')]
    if not events or events[0]['event'] != 'projected_start' or events[-1]['event'] != 'projected_finish':
        raise ValueError('projected event boundaries differ')
    phases = {True: [e for e in events if e['event'] == 'projected_gradient'],
              False: [e for e in events if e['event'] == 'projected_step']}
    def batches():
        for item in row['search_evidence']['evaluation_shards']:
            with np.load(directory/item['file'], allow_pickle=False) as data:
                offset = 0
                while offset < len(data['loss']):
                    size = 4 if data['gradient_call'][offset] else 8
                    if offset + size > len(data['loss']):
                        raise ValueError('partial projected fixed batch')
                    yield {k: data[k][offset:offset+size].copy() for k in data.files}
                    offset += size
    iterator = iter(batches())
    pending = next(iterator, None)
    class Replay:
        elapsed = events[0]['local_started_seconds']
        event_index = 0
        request_id = 0
        phase_index = {True: 0, False: 0}
        @property
        def exhausted(self):
            return pending is None
        def evaluate(self, points, gradients=False):
            nonlocal pending
            self.request_id += 1
            parts = []
            size = 4 if gradients else 8
            for offset in range(0, 16, size):
                if pending is None:
                    raise BudgetDone()
                np.testing.assert_array_equal(pending['points'], points[offset:offset+size])
                if (not np.all(pending['gradient_call'] == gradients) or not pending['requested'].all()
                        or not np.all(pending['request_id'] == self.request_id)):
                    raise ValueError('projected batch mode or identity differs')
                parts.append(pending)
                pending = next(iterator, None)
            i = self.phase_index[gradients]
            if i >= len(phases[gradients]):
                raise ValueError('unrecorded projected complete phase')
            event = phases[gradients][i]
            seconds = event['update_seconds']
            if (not np.isfinite(seconds) or seconds < self.elapsed or seconds > event['seconds']
                    or seconds < max(float(p['seconds'].max()) for p in parts)):
                raise ValueError('projected update clock differs')
            self.phase_index[gradients] += 1
            self.elapsed = seconds
            return SimpleNamespace(**{k: np.concatenate([p[k] for p in parts])
                for k in ('loss', 'grad', 'feasible', 'penalty')})
        def retain(self, name, arrays):
            filename = name+'.npz'
            with np.load(directory/filename, allow_pickle=False) as saved:
                if set(saved.files) != set(arrays):
                    raise ValueError('projected snapshot fields differ')
                for key, value in arrays.items():
                    np.testing.assert_array_equal(saved[key], value)
            return next(e[k] for e in events for k in ('initial', 'retained')
                        if k in e and e[k]['file'] == filename)
        def record(self, event, **data):
            if self.event_index >= len(events):
                raise ValueError('missing projected event')
            expected = dict(events[self.event_index])
            expected.pop('seconds')
            if expected != clean(dict(event=event, **data)):
                raise ValueError('projected event replay differs')
            self.event_index += 1
    with np.load(directory/row['selected_starts']['file'], allow_pickle=False) as initial:
        starts = initial['candidates'].copy()
    with np.load(directory/row['initial_screen']['file'], allow_pickle=False) as screen:
        candidates, merits = screen['candidates'].copy(), screen['merits'].copy()
    replay = Replay()
    try:
        run(replay, starts, candidates, merits, None)
    except BudgetDone:
        pass
    if replay.event_index != len(events) or any(replay.phase_index[k] != len(v) for k, v in phases.items()):
        raise ValueError('projected replay incomplete')
    return dict(gradient_waves=events[-1]['gradients'], completed_waves=events[-1]['waves'],
                restarts=events[-1]['restarts'], replay='all_batches_states_and_clocks')
