"""Finite-relaxation basin transitions; optimization, not a stationary sampler."""
import json
from types import SimpleNamespace
import numpy as np
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import clean
from . import relax_state as rs


def transition(current, parent, best, rng, block):
    before = rs.copy(current)
    prior_parent = rs.copy(parent)
    uniform = rng.random(8)
    accepted = rs.acceptance(parent, best, uniform)
    rs.assign(parent, best, rs.WALKERS[accepted])
    if not parent['valid'][rs.WALKERS].all():
        raise ValueError('no finite parent after relaxation')
    mask = np.ones((8, current['x'].shape[1]), dtype=bool)
    if block % 2 == 0:
        mask[:] = False
        count = max(1, (current['x'].shape[1] + 3) // 4)
        for row in mask:
            row[rng.choice(len(row), count, replace=False)] = True
    noise = rng.normal(size=mask.shape) * mask
    rms = np.sqrt(np.sum(noise * noise, axis=1) / mask.sum(axis=1))
    if np.any(rms == 0.):
        raise ValueError('zero proposal direction')
    noise *= rs.SIGMA / rms[:, None]
    rs.assign(current, parent, rs.WALKERS)
    current['x'][rs.WALKERS] += noise
    current['m'][rs.WALKERS] = 0.
    current['v'][rs.WALKERS] = 0.
    current['age'][rs.WALKERS] = 0
    current['valid'][rs.WALKERS] = False
    arrays = rs.snapshot(before=before, after=current, prior_parent=prior_parent,
                         parent=parent, best=best)
    arrays.update(uniform=uniform, accepted=accepted, mask=mask, noise=noise)
    return arrays


def run(evaluator, starts, candidates, merits, rng):
    starts = np.asarray(starts, dtype=float)
    if starts.ndim != 2 or starts.shape[0] != 16 or not np.isfinite(starts).all():
        raise ValueError('RELAX requires sixteen finite starts')
    current = rs.state(starts)
    parent, best, archive = (rs.copy(current) for _ in range(3))
    iterations = blocks = count = 0
    frozen = False
    evaluator.record('relax_start', steps=rs.STEPS, freeze_seconds=rs.FREEZE,
                     initial=evaluator.retain('relax-initial', rs.snapshot(current=current)))
    try:
        while not evaluator.exhausted:
            result = evaluator.evaluate(current['x'].copy(), gradients=True)
            update_seconds = float(evaluator.elapsed)
            rs.observe(current, result)
            rs.improve(best, current)
            rs.improve(archive, current)
            iterations += 1
            count += 1
            rs.update(current, result.grad, update_seconds, rng)
            evaluator.record('relax_step', iteration=iterations, update_seconds=update_seconds)
            if not frozen and update_seconds >= rs.FREEZE:
                before = rs.copy(current)
                if not archive['valid'][rs.WALKERS].all():
                    raise ValueError('no finite archive for final refinement')
                rs.assign(current, archive, rs.WALKERS)
                frozen = True
                arrays = rs.snapshot(before=before, after=current, archive=archive)
                evaluator.record('relax_freeze', iteration=iterations, block_steps=count,
                    update_seconds=update_seconds,
                    retained=evaluator.retain('relax-freeze', arrays))
            elif not frozen and count == rs.STEPS:
                blocks += 1
                arrays = transition(current, parent, best, rng, blocks)
                evaluator.record('relax_transition', block=blocks, iteration=iterations,
                    block_steps=count, update_seconds=update_seconds,
                    retained=evaluator.retain(f'relax-transition-{blocks}', arrays))
                best = rs.state(starts)
                count = 0
    finally:
        evaluator.record('relax_finish', iterations=iterations, transitions=blocks,
            frozen=frozen, partial_block_steps=count,
            retained=evaluator.retain('relax-final', rs.snapshot(
                current=current, parent=parent, best=best, archive=archive)))


def validate(directory, row):
    """Replay every gradient, update clock, random draw and transition snapshot."""
    events = [json.loads(line) for line in (directory / 'events.jsonl').read_text().splitlines()]
    events = [event for event in events if event['event'].startswith('relax_')]
    if not events or events[0]['event'] != 'relax_start' or events[-1]['event'] != 'relax_finish':
        raise ValueError('RELAX event boundary missing')
    steps = [event for event in events if event['event'] == 'relax_step']
    def rows():
        for item in row['search_evidence']['evaluation_shards']:
            with np.load(directory / item['file'], allow_pickle=False) as data:
                for offset in range(0, len(data['loss']), 4):
                    yield {key: data[key][offset:offset + 4].copy() for key in data.files}
    iterator = iter(rows())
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
                    raise ValueError('RELAX requires useful gradient batches')
                parts.append(pending)
                pending = next(iterator, None)
            if self.step_index >= len(steps):
                raise ValueError('unrecorded RELAX completed wave')
            step = steps[self.step_index]
            seconds = step['update_seconds']
            if (not np.isfinite(seconds) or seconds < self.elapsed or
                    seconds < max(float(p['seconds'].max()) for p in parts) or
                    seconds > step['seconds']):
                raise ValueError('RELAX update clock differs')
            self.elapsed = seconds
            self.step_index += 1
            return SimpleNamespace(**{key: np.concatenate([p[key] for p in parts])
                for key in ('loss', 'grad', 'feasible', 'penalty')})
        def retain(self, name, arrays):
            filename = name + '.npz'
            with np.load(directory / filename, allow_pickle=False) as saved:
                if set(saved.files) != set(arrays):
                    raise ValueError('RELAX snapshot fields differ')
                for key, value in arrays.items():
                    np.testing.assert_array_equal(saved[key], value)
            return next(e[key] for e in events for key in ('initial', 'retained')
                        if key in e and e[key]['file'] == filename)
        def record(self, event, **data):
            expected = dict(events[self.event_index])
            expected.pop('seconds')
            if expected != clean(dict(event=event, **data)):
                raise ValueError('RELAX event replay differs')
            self.event_index += 1
    with np.load(directory / 'relax-initial.npz', allow_pickle=False) as initial:
        starts = initial['current_x'].copy()
    with np.load(directory / row['selected_starts']['file'], allow_pickle=False) as selected:
        np.testing.assert_array_equal(starts, selected['candidates'])
    replay = Replay()
    try:
        run(replay, starts, None, None, np.random.default_rng(row['assignment']['proposal_seed']))
    except BudgetDone:
        pass
    if replay.event_index != len(events) or replay.step_index != len(steps):
        raise ValueError('RELAX replay incomplete')
    finish = events[-1]
    return dict(iterations=finish['iterations'], transitions=finish['transitions'],
                frozen=finish['frozen'], protected_anchors=8, replay='all_gradients_and_states')
