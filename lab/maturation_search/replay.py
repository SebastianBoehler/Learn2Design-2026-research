"""Exact replay of MATURE's full gradient stream, states, clocks and random draws."""
import json
from types import SimpleNamespace
import numpy as np
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import clean
from .solver import run


def validate(directory, row):
    events = [json.loads(line) for line in (directory / 'events.jsonl').read_text().splitlines()]
    events = [event for event in events if event['event'].startswith('mature_')]
    if not events or events[0]['event'] != 'mature_start' or events[-1]['event'] != 'mature_finish':
        raise ValueError('MATURE event boundary missing')
    steps = [event for event in events if event['event'] == 'mature_step']
    def batches():
        for item in row['search_evidence']['evaluation_shards']:
            with np.load(directory / item['file'], allow_pickle=False) as data:
                if len(data['loss']) % 4:
                    raise ValueError('partial MATURE fixed batch')
                for offset in range(0, len(data['loss']), 4):
                    yield {key: data[key][offset:offset + 4].copy() for key in data.files}
    iterator = iter(batches())
    pending = next(iterator, None)
    class Replay:
        elapsed = events[0]['local_started_seconds']
        event_index = step_index = 0
        @property
        def exhausted(self):
            return pending is None
        def evaluate(self, points, gradients=False):
            nonlocal pending
            parts = []
            for offset in range(0, 16, 4):
                if pending is None:
                    raise BudgetDone()
                np.testing.assert_array_equal(pending['points'], points[offset:offset + 4])
                if not gradients or not pending['gradient_call'].all() or not pending['requested'].all():
                    raise ValueError('MATURE requires useful gradient batches')
                if not np.all(pending['request_id'] == self.step_index + 1):
                    raise ValueError('MATURE request identity differs')
                parts.append(pending)
                pending = next(iterator, None)
            if self.step_index >= len(steps):
                raise ValueError('unrecorded MATURE completed wave')
            step = steps[self.step_index]
            seconds = step['update_seconds']
            if (not np.isfinite(seconds) or seconds < self.elapsed or
                    seconds < max(float(p['seconds'].max()) for p in parts) or
                    seconds > step['seconds']):
                raise ValueError('MATURE update clock differs')
            self.elapsed = seconds
            self.step_index += 1
            return SimpleNamespace(**{key: np.concatenate([p[key] for p in parts])
                for key in ('loss', 'grad', 'feasible', 'penalty')})
        def retain(self, name, arrays):
            filename = name + '.npz'
            with np.load(directory / filename, allow_pickle=False) as saved:
                if set(saved.files) != set(arrays):
                    raise ValueError('MATURE snapshot fields differ')
                for key, value in arrays.items():
                    np.testing.assert_array_equal(saved[key], value)
            return next(e[key] for e in events for key in ('initial', 'retained')
                        if key in e and e[key]['file'] == filename)
        def record(self, event, **data):
            if self.event_index >= len(events):
                raise ValueError('missing MATURE event')
            expected = dict(events[self.event_index])
            expected.pop('seconds')
            if expected != clean(dict(event=event, **data)):
                raise ValueError('MATURE event replay differs')
            self.event_index += 1
    with np.load(directory / row['selected_starts']['file'], allow_pickle=False) as selected:
        starts = selected['candidates'].copy()
    with np.load(directory / row['initial_screen']['file'], allow_pickle=False) as screen:
        candidates, merits = screen['candidates'].copy(), screen['merits'].copy()
    replay = Replay()
    try:
        run(replay, starts, candidates, merits, np.random.default_rng(row['assignment']['proposal_seed']))
    except BudgetDone:
        pass
    if replay.event_index != len(events) or replay.step_index != len(steps):
        raise ValueError('MATURE replay incomplete')
    finish = events[-1]
    return dict(waves=finish['waves'], phase=finish['phase'], birth_seconds=finish['birth_seconds'],
                second_due=finish['second_due'], replay='all_gradients_archives_admissions_and_noise')
