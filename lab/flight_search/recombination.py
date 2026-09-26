"""Population-difference proposals with exact finite relaxation and final refinement."""
import json
from types import SimpleNamespace
import numpy as np
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import clean
from . import state as st

CHAINS = 16
RELAX_UPDATES = 128
FREEZE_SECONDS = 10800.
CROSSOVER = .5
RMS_CAP = 1.


def propose(parent, rng, generation):
    x = parent['x']
    if x.shape[0] != CHAINS or not parent['valid'].all():
        raise ValueError('recombination needs sixteen evaluated parents')
    factor = (.3, .8)[generation % 2]
    donors = np.empty((CHAINS, 3), dtype=np.int64)
    mask = rng.random(x.shape) < CROSSOVER
    mask[np.arange(CHAINS), rng.integers(x.shape[1], size=CHAINS)] = True
    for i in range(CHAINS):
        donors[i] = rng.choice(np.delete(np.arange(CHAINS), i), size=3, replace=False)
    a, b, c = donors.T
    mutation = x[a] + factor * (x[b] - x[c])
    displacement = np.where(mask, mutation - x, 0.)
    # Stable RMS preserves direction for finite coordinates of very different scales.
    scale = np.maximum(np.max(np.abs(displacement), axis=1), 1.)
    rms = scale * np.sqrt(np.mean((displacement / scale[:, None]) ** 2, axis=1))
    displacement /= np.maximum(1., rms / RMS_CAP)[:, None]
    child = st.state(x + displacement)
    arrays = dict(donors=donors, mask=mask, displacement=displacement)
    return child, arrays, factor


def run(evaluator, starts, candidates, merits, rng):
    del candidates, merits
    parent = st.state(starts)
    if len(parent['x']) != CHAINS:
        raise ValueError('DE requires sixteen starts')
    current, best = st.copy(parent), st.copy(parent)
    waves = generation = updates = 0
    initialized = frozen = False
    evaluator.record('de_start', relaxation_updates=RELAX_UPDATES,
        freeze_seconds=FREEZE_SECONDS, infeasible_order='finite_penalty',
        initial=evaluator.retain('de-initial', st.snapshot(parent=parent)))

    def birth():
        nonlocal current, best, updates
        current, arrays, factor = propose(parent, rng, generation)
        best = st.copy(current)
        updates = 0
        evaluator.record('de_birth', generation=generation, factor=factor,
            retained=evaluator.retain(f'de-birth-{generation}', dict(
                **st.snapshot(parent=parent, child=current), **arrays)))

    def select(final):
        nonlocal current, frozen, generation
        selected = st.improve(parent, best)
        evaluator.record('de_select', generation=generation, completed_updates=updates,
            final=final, selected=selected.tolist(),
            retained=evaluator.retain(f'de-select-{generation}',
                st.snapshot(parent=parent, best=best)))
        if final:
            current = st.copy(parent)
            frozen = True
        else:
            generation += 1
            birth()

    try:
        while not evaluator.exhausted:
            seconds = float(evaluator.elapsed)
            evaluator.record('de_poll', update_seconds=seconds)
            if seconds >= st.SECONDS:
                break
            if initialized and not frozen and seconds >= FREEZE_SECONDS:
                select(True)
            result = evaluator.evaluate(current['x'].copy(), gradients=True)
            seconds = float(evaluator.elapsed)
            waves += 1
            evaluator.record('de_evaluate', wave=waves, update_seconds=seconds)
            st.observe(current, result)
            if not initialized:
                st.assign(parent, current, np.arange(CHAINS))
                if not parent['valid'].all():
                    raise ValueError('nonfinite initial DE parent')
                initialized = True
                if seconds >= FREEZE_SECONDS:
                    frozen = True
                elif seconds < st.SECONDS and not evaluator.exhausted:
                    birth()
                continue
            if frozen:
                st.improve(parent, current)
            else:
                st.improve(best, current)
            if seconds >= st.SECONDS or evaluator.exhausted:
                break
            if not frozen and (seconds >= FREEZE_SECONDS or updates == RELAX_UPDATES):
                select(seconds >= FREEZE_SECONDS)
                continue
            st.update(current, result.grad, seconds, rng)
            if not frozen:
                updates += 1
            evaluator.record('de_update', wave=waves, generation=generation,
                             child_updates=updates, final=frozen, update_seconds=seconds)
    finally:
        evaluator.record('de_finish', waves=waves, generation=generation,
            child_updates=updates, initialized=initialized, frozen=frozen,
            retained=evaluator.retain('de-final',
                st.snapshot(parent=parent, current=current, best=best)))


def validate(directory, row):
    """Reexecute policy using every retained gradient and exact recorded clock."""
    events = [json.loads(line) for line in (directory / 'events.jsonl').read_text().splitlines()]
    events = [event for event in events if event['event'].startswith('de_')]
    if not events or events[0]['event'] != 'de_start' or events[-1]['event'] != 'de_finish':
        raise ValueError('DE event boundaries missing')
    evaluations = [event for event in events if event['event'] == 'de_evaluate']

    def batches():
        for item in row['search_evidence']['evaluation_shards']:
            with np.load(directory / item['file'], allow_pickle=False) as data:
                if len(data['loss']) % 4:
                    raise ValueError('partial compiled batch')
                for offset in range(0, len(data['loss']), 4):
                    yield {key: data[key][offset:offset + 4].copy() for key in data.files}
    iterator = batches()
    pending = next(iterator, None)

    class Replay:
        evaluation_seconds = events[0]['seconds']
        event_index = 0
        wave = 0
        @property
        def elapsed(self):
            event = events[self.event_index]
            return event['update_seconds'] if event['event'] == 'de_poll' else self.evaluation_seconds
        @property
        def exhausted(self):
            # A completed wave may still have a recorded update after its last
            # shard. Drain that decision before treating an empty stream as done.
            # Partial terminal requests must still validate their recorded chunks.
            return pending is None and events[self.event_index]['event'] == 'de_finish'
        def evaluate(self, points, gradients=False):
            nonlocal pending
            parts = []
            for offset in range(0, CHAINS, 4):
                if pending is None:
                    raise BudgetDone()
                np.testing.assert_array_equal(points[offset:offset + 4], pending['points'])
                if not gradients or not pending['gradient_call'].all() or not pending['requested'].all():
                    raise ValueError('DE requires useful gradient batches')
                if not np.all(pending['request_id'] == self.wave + 1):
                    raise ValueError('DE request order differs')
                parts.append(pending)
                pending = next(iterator, None)
            if self.wave >= len(evaluations):
                raise ValueError('unrecorded complete DE evaluation')
            event = evaluations[self.wave]
            seconds = event['update_seconds']
            if not np.isfinite(seconds) or not self.elapsed <= seconds <= event['seconds']:
                raise ValueError('DE clock differs')
            if seconds < max(float(part['seconds'].max()) for part in parts):
                raise ValueError('DE update precedes evaluation')
            self.evaluation_seconds = seconds
            self.wave += 1
            return SimpleNamespace(**{key: np.concatenate([p[key] for p in parts])
                for key in ('loss', 'grad', 'feasible', 'penalty')})
        def retain(self, name, arrays):
            filename = name + '.npz'
            with np.load(directory / filename, allow_pickle=False) as saved:
                if set(saved.files) != set(arrays):
                    raise ValueError('DE snapshot fields differ')
                for key, value in arrays.items():
                    np.testing.assert_array_equal(saved[key], value)
            return next(e[key] for e in events for key in ('initial', 'retained')
                        if key in e and e[key]['file'] == filename)
        def record(self, event, **data):
            expected = dict(events[self.event_index])
            if event == 'de_poll':
                seconds = data['update_seconds']
                if not np.isfinite(seconds) or not self.evaluation_seconds <= seconds <= expected['seconds']:
                    raise ValueError('DE poll clock differs')
                self.evaluation_seconds = seconds
            expected.pop('seconds')
            if expected != clean(dict(event=event, **data)):
                raise ValueError('DE event replay differs')
            self.event_index += 1
    with np.load(directory / 'de-initial.npz', allow_pickle=False) as initial:
        starts = initial['parent_x'].copy()
    with np.load(directory / row['selected_starts']['file'], allow_pickle=False) as selected:
        np.testing.assert_array_equal(starts, selected['candidates'])
    replay = Replay()
    try:
        run(replay, starts, None, None, np.random.default_rng(row['assignment']['proposal_seed']))
    except BudgetDone:
        pass
    if replay.event_index != len(events) or replay.wave != len(evaluations) or pending is not None:
        raise ValueError('DE replay incomplete')
    if row.get('horizon') == 'full14400' and not events[-1]['frozen']:
        raise ValueError('full DE policy did not enter final refinement')
    return dict(waves=replay.wave, frozen=events[-1]['frozen'],
                generations=events[-1]['generation'], replay='all_gradients_states_and_draws')
