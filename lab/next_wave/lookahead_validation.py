"""Offline replay of Lookahead coordinates, clocks, actual evaluations and resets."""
import hashlib
import json
import numpy as np
from lab.public_reference.screen_audit import array_identity


def read(directory, item):
    path = directory/item['file']
    if path.name != item['file'] or hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
        raise ValueError('Lookahead array file identity differs')
    with np.load(path, allow_pickle=False) as data:
        if set(data.files) != set(item['arrays']):
            raise ValueError('Lookahead array inventory differs')
        values = {k: data[k].copy() for k in data.files}
    if any(array_identity(v) != item['arrays'][k] for k, v in values.items()):
        raise ValueError('Lookahead array bytes differ')
    return values


def replay(row, directory, losses, feasible):
    audit = row['lookahead_audit']
    if not audit['finished'] or audit['waves'] < 6:
        raise ValueError('Lookahead continuation incomplete')
    starts = read(directory, row['selected_starts'])['candidates']
    anchor, count = starts.copy(), np.zeros(16, dtype=np.int64)
    records = []
    for chunk in audit['chunks']:
        values = read(directory, chunk)
        records.extend((int(sequence), chunk['kind'], {k: v[i] for k, v in values.items()})
                       for i, sequence in enumerate(values['sequence']))
    records.sort(key=lambda item: item[0])
    if [r[0] for r in records] != list(range(len(records))):
        raise ValueError('Lookahead record sequence differs')
    cursor, interpolated, resets, evaluated_after = 0, 0, 0, 0
    expected = None
    expected_step = None
    first = False
    for _, kind, frame in records:
        step = int(frame['step'])
        target = step-1 if kind == 'evaluated' else step
        if target < cursor:
            raise ValueError('Lookahead state order differs')
        count += target-cursor
        cursor = target
        if kind == 'interpolation':
            np.testing.assert_array_equal(frame['anchor_before'], anchor)
            np.testing.assert_array_equal(frame['count_before'], count)
            if np.any(count > 5) or not (count == 5).any():
                raise ValueError('Lookahead synchronization period differs')
            due = count == 5
            np.testing.assert_array_equal(frame['due'], due)
            output = frame['fast'].copy()
            output[due] = anchor[due]+.5*(output[due]-anchor[due])
            np.testing.assert_array_equal(frame['x'], output)
            anchor[due], count[due] = output[due], 0
            interpolated += int(due.sum())
            expected, expected_step = frame, step
        elif kind == 'reset':
            np.testing.assert_array_equal(frame['anchor_before'], anchor)
            np.testing.assert_array_equal(frame['count_before'], count)
            event = audit['events'][resets]
            mask = np.isin(np.arange(16), event['slots'])
            np.testing.assert_array_equal(frame['mask'], mask)
            if event['step'] != step or event['reason'] not in ('selection', 'kick', 'rescue'):
                raise ValueError('Lookahead reset event differs')
            if event['reason'] == 'selection' and not mask.all():
                raise ValueError('submitted global clear must reset all anchors')
            if event['reason'] != 'rescue':
                for key in ('m', 'v', 'age'):
                    if np.any(frame[key][mask] != 0):
                        raise ValueError('submitted event state clear differs')
            anchor[mask], count[mask] = frame['x'][mask], 0
            resets += 1
            expected, expected_step = frame, step
        elif kind == 'evaluated':
            if np.any(count >= 5):
                raise ValueError('missing Lookahead interpolation')
            np.testing.assert_array_equal(frame['anchor'], anchor)
            np.testing.assert_array_equal(frame['count'], count)
            if expected_step == step-1:
                for key in ('x', 'm', 'v', 'age'):
                    np.testing.assert_array_equal(frame[key], expected[key],
                        err_msg='Lookahead/event state handoff differs: '+key)
                evaluated_after += 1
            before, after = int(frame['eval_before']), int(frame['eval_after'])
            if not 0 <= after-before <= 16 or frame['x'].shape != frame['grad'].shape:
                raise ValueError('Lookahead evaluated batch shape differs')
            np.testing.assert_allclose(frame['loss'][:after-before], losses[before:after],
                                       rtol=0, atol=0, equal_nan=True)
            np.testing.assert_array_equal(frame['feasible'][:after-before], feasible[before:after])
            if step == 1:
                if before != 1024:
                    raise ValueError('extra acquisition evaluations')
                np.testing.assert_array_equal(frame['x'], starts)
                first = True
        else:
            raise ValueError('unknown Lookahead record kind')
    if (not first or interpolated != audit['interpolated_slots'] or
            resets != len(audit['events']) or evaluated_after == 0):
        raise ValueError('Lookahead mechanism evidence incomplete')
    return dict(interpolated_slots=interpolated, state_handoffs=evaluated_after,
                reset_events=resets)


def verify(row, directory, pilot=False):
    from .lookahead import MECHANISM
    if row['method_mechanism'] != MECHANISM or row['proposal'] != dict(method='none', evaluations=0, generations=0):
        raise ValueError('Lookahead mechanism configuration differs')
    initial = read(directory, row['initial_screen'])
    starts = read(directory, row['selected_starts'])['candidates']
    if len(initial['candidates']) != 1024 or len(starts) != 16:
        raise ValueError('Lookahead acquisition count differs')
    bounds = np.asarray(row['lookahead_audit']['bounds'])
    shortlist = np.argsort(initial['merits'])[:64]
    metric = (initial['candidates'][shortlist]-bounds[0])/(bounds[1]-bounds[0])
    chosen = [0]
    distance = np.linalg.norm(metric-metric[0], axis=1)
    while len(chosen) < 16:
        choice = int(np.argmax(distance))
        chosen.append(choice)
        distance = np.minimum(distance, np.linalg.norm(metric-metric[choice], axis=1))
    np.testing.assert_array_equal(starts, initial['candidates'][shortlist[chosen]])
    trace = json.loads((directory/'curve.json').read_text())
    losses = np.asarray([np.nan if x is None else x for e in trace for x in e['losses']])
    flags = np.asarray([x for e in trace for x in e['feasible']])
    times = np.asarray([e['seconds'] for e in trace for _ in e['losses']])
    np.testing.assert_allclose(initial['losses'], losses[:1024], rtol=0, atol=0, equal_nan=True)
    np.testing.assert_array_equal(initial['feasible'], flags[:1024])
    result = replay(row, directory, losses, flags)
    eligible = (flags & np.isfinite(losses) & (times <= 14400))[1024:]
    best = float(losses[1024:][eligible].min()) if eligible.any() else None
    names = ['last_evaluated'] + (['incumbent'] if best is not None else [])
    if best is None and 'incumbent' in row['lookahead_audit']:
        raise ValueError('unobserved feasible continuation incumbent')
    for name in names:
        if name not in row['lookahead_audit']:
            raise ValueError('Lookahead terminal/incumbent evidence missing')
        frame = read(directory, row['lookahead_audit'][name])
        before, after = int(frame['eval_before']), int(frame['eval_after'])
        np.testing.assert_allclose(frame['loss'][:after-before], losses[before:after],
                                   rtol=0, atol=0, equal_nan=True)
        np.testing.assert_array_equal(frame['feasible'][:after-before], flags[before:after])
        np.testing.assert_array_equal(frame['logged_seconds'][:after-before], times[before:after])
        if name == 'last_evaluated' and after != len(losses):
            raise ValueError('last actual Lookahead evaluation missing')
        if name == 'incumbent':
            slot = int(frame['slot'])
            if frame['loss'][slot] != best or not frame['feasible'][slot]:
                raise ValueError('Lookahead continuation incumbent differs from raw curve')
    if not pilot and sum(e['reason'] == 'selection' for e in row['lookahead_audit']['events']) != 2:
        raise ValueError('full submitted selection schedule incomplete')
    return dict(valid=True, method='L', scope='pilot' if pilot else 'full14400', **result)
