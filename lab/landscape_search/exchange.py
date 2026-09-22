"""Persistent hot/cold state exchange through the documented Objective adapter."""
import json
from types import SimpleNamespace
import numpy as np
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import clean
from . import exchange_state as es


def run(evaluator, starts, candidates, merits, rng):
    current = es.state(starts)
    waves = swaps = 0
    evaluator.record('exchange_start', interval=es.INTERVAL, roles=es.ROLES.tolist(),
                     initial=evaluator.retain('exchange-initial', es.snapshot(current=current)))
    try:
        while not evaluator.exhausted:
            result = evaluator.evaluate(current['x'].copy(), gradients=True)
            update_seconds = float(evaluator.elapsed)
            es.observe(current, result)
            waves += 1
            if waves % es.INTERVAL == 0:
                arrays = es.exchange(current, waves)
                swaps += int(arrays['accepted'].sum())
                evaluator.record('exchange_transition', wave=waves,
                    update_seconds=update_seconds,
                    retained=evaluator.retain(f'exchange-transition-{waves}', arrays))
            es.update(current, update_seconds, rng)
            evaluator.record('exchange_step', wave=waves, update_seconds=update_seconds)
    finally:
        evaluator.record('exchange_finish', waves=waves, swaps=swaps,
                         retained=evaluator.retain('exchange-final', es.snapshot(current=current)))


def validate(directory, row):
    """Replay all recorded gradient batches, swaps, clocks and proposal-seed noise."""
    events = [json.loads(line) for line in (directory / 'events.jsonl').read_text().splitlines()]
    events = [event for event in events if event['event'].startswith('exchange_')]
    if not events or events[0]['event'] != 'exchange_start' or events[-1]['event'] != 'exchange_finish':
        raise ValueError('EXCHANGE event boundary missing')
    steps = [event for event in events if event['event'] == 'exchange_step']
    def batches():
        for item in row['search_evidence']['evaluation_shards']:
            with np.load(directory / item['file'], allow_pickle=False) as data:
                if len(data['loss']) % 4:
                    raise ValueError('partial EXCHANGE fixed batch')
                for offset in range(0, len(data['loss']), 4):
                    yield {key: data[key][offset:offset + 4].copy() for key in data.files}
    iterator = iter(batches())
    pending = next(iterator, None)
    class Replay:
        elapsed = events[0]['seconds']
        event_index = 0
        step_index = 0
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
                    raise ValueError('EXCHANGE requires useful gradient batches')
                if not np.all(pending['request_id'] == self.step_index + 1):
                    raise ValueError('EXCHANGE request identity differs')
                parts.append(pending)
                pending = next(iterator, None)
            if self.step_index >= len(steps):
                raise ValueError('unrecorded EXCHANGE completed wave')
            step = steps[self.step_index]
            self.step_index += 1
            seconds = step['update_seconds']
            if (not np.isfinite(seconds) or seconds < self.elapsed or
                    seconds < max(float(p['seconds'].max()) for p in parts) or
                    seconds > step['seconds']):
                raise ValueError('EXCHANGE update clock differs')
            self.elapsed = seconds
            return SimpleNamespace(**{key: np.concatenate([p[key] for p in parts])
                for key in ('loss', 'grad', 'feasible', 'penalty')})
        def retain(self, name, arrays):
            filename = name + '.npz'
            with np.load(directory / filename, allow_pickle=False) as saved:
                if set(saved.files) != set(arrays):
                    raise ValueError('EXCHANGE snapshot fields differ')
                for key, value in arrays.items():
                    np.testing.assert_array_equal(saved[key], value)
            return next(e[key] for e in events for key in ('initial', 'retained')
                        if key in e and e[key]['file'] == filename)
        def record(self, event, **data):
            if self.event_index >= len(events):
                raise ValueError('missing EXCHANGE event')
            expected = dict(events[self.event_index])
            expected.pop('seconds')
            if expected != clean(dict(event=event, **data)):
                raise ValueError('EXCHANGE event replay differs')
            self.event_index += 1
    with np.load(directory / row['selected_starts']['file'], allow_pickle=False) as initial:
        starts = initial['candidates'].copy()
    replay = Replay()
    try:
        run(replay, starts, None, None, np.random.default_rng(row['assignment']['proposal_seed']))
    except BudgetDone:
        pass
    if replay.event_index != len(events) or replay.step_index != len(steps):
        raise ValueError('EXCHANGE replay incomplete')
    finish = events[-1]
    return dict(waves=finish['waves'], swaps=finish['swaps'], persistent_lineages=16,
                replay='all_gradients_updates_exchanges_and_noise')
