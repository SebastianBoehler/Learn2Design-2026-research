"""Replay public proposals, admitted calls, feasible acceptance and memory edits."""
import hashlib
import json
import numpy as np
from lab.public_reference.screen_audit import array_identity
from .drive_profiles import TIMES, CAP
from .drive_roles import candidates, roles, winner


def require(condition, message):
    if not condition:
        raise ValueError('DRIVE '+message)


def equal(actual, expected, message):
    require(np.array_equal(actual, expected, equal_nan=True), message)


def read(directory, record):
    name = record['file']
    require(directory.joinpath(name).name == name, 'artifact path differs')
    require(hashlib.sha256((directory/name).read_bytes()).hexdigest() == record['sha256'], 'artifact hash differs')
    with np.load(directory/name, allow_pickle=False) as data:
        require(set(data.files) == set(record['arrays']), 'array inventory differs')
        result = {key: data[key] for key in data.files}
    for key, value in result.items():
        require(array_identity(value) == record['arrays'][key], 'array identity differs')
    return result


def verify(row, directory, pilot=False):
    from types import SimpleNamespace
    from .drive import ORIGINAL_SHA
    audit = row['drive']
    require(row['algorithm_source']['original_sha256'] == ORIGINAL_SHA, 'source differs')
    require(row['algorithm_source']['profile_coordinate_reset'] is True, 'memory policy differs')
    require(audit['schedule'] == list(TIMES) and audit['cap_seconds'] == CAP, 'schedule differs')
    context = audit['context']
    # Re-parse retained public metadata rather than trusting asserted affected indices.
    rebuilt = roles(SimpleNamespace(bounds=context['bounds'], optimization_pairs=context['pairs'],
                                    problem_spec=context['problem_spec']))
    require(rebuilt == context, 'public role classification differs')
    trace = json.loads((directory/'curve.json').read_text())
    by_time = {}
    for event in trace:
        by_time.setdefault(event['seconds'], []).append(event)
    expected_episodes = 2 if pilot else 4
    require(len(audit['episodes']) == expected_episodes, 'registered episodes missing')
    initial = read(directory, row['selected_starts'])['candidates']
    require(initial.shape == (16, len(context['pairs'])), 'native starts differ')
    previous_offset = np.zeros(initial.shape, dtype=np.int64)
    previous_step, total, calls, accepted = -1, 0., 0, 0
    visited = []
    for number, event in enumerate(audit['episodes']):
        require(event['episode'] == number and event['scheduled'] == TIMES[number], 'episode order differs')
        require(event['started'] >= TIMES[number] and event['finished'] >= event['started'], 'episode clock differs')
        require(event['step'] >= previous_step, 'optimizer steps reversed')
        require(event['spent_before'] == total, 'profile charging differs')
        total += event['finished']-event['started']
        require(np.isclose(event['spent_after'], total, rtol=0, atol=1e-9), 'episode charge differs')
        state = read(directory, event['artifact'])
        for reset in audit['native_resets']:
            if previous_step < reset['step'] <= event['step']:
                previous_offset[reset['slots']] = 0
        equal(state['offset_before'], previous_offset, 'profile lifetime lost at native reset')
        x = state['x_before'].copy()
        stages = [(index, stage) for index, stage in enumerate(audit['stages']) if stage['episode'] == number]
        stage_order = [(slot, kind) for slot in (8+2*number, 9+2*number) for kind in ('power', 'squeeze')]
        last_order = -1
        last_call = event['started']
        for index, stage in stages:
            visited.append(index)
            key = (stage['slot'], stage['kind'])
            require(key in stage_order and stage_order.index(key) > last_order, 'profile order differs')
            last_order = stage_order.index(key)
            data = read(directory, stage['artifact'])
            equal(data['parent'], x[stage['slot']], 'stage parent differs')
            proposed = candidates(data['parent'], context, stage['kind'], number)
            equal(data['candidates'], proposed, 'physical proposals differ')
            requested = data['requested']
            require(len(requested) == stage['calls'] and len(requested) > 0, 'call count differs')
            require(data['evaluated'].shape == (8*len(requested), x.shape[1]), 'call shapes differ')
            expected, count = [], 0
            for i, requested_count in enumerate(requested):
                require(requested_count == min(8, len(proposed)-count), 'proposal prefix differs')
                part = proposed[count:count+requested_count]
                expected.extend([*part, *np.repeat(part[-1:], 8-requested_count, axis=0)])
                count += requested_count
                before, after, logged = data['times'][i]
                require(last_call <= before <= logged <= after <= event['finished'], 'call clock differs')
                require(event['spent_before']+before-event['started'] < CAP, 'call admitted beyond cap')
                last_call = after
                values = data['losses'][8*i:8*(i+1)]
                flags = data['feasible'][8*i:8*(i+1)]
                losses = [float(value) if np.isfinite(value) else None for value in values]
                matches = [candidate for candidate in by_time.get(float(logged), [])
                           if candidate['losses'] == losses and candidate['feasible'] == flags.tolist()]
                require(len(matches) >= 1, 'profile lacks matching actual Objective call')
            equal(data['evaluated'], np.asarray(expected), 'evaluated proposals differ')
            eligible = np.concatenate([np.arange(8) < count for count in requested])
            logged = np.repeat(data['times'][:, 2] <= 14400, 8)
            selected = winner(data['losses'], data['feasible'] & eligible & logged)
            require(int(data['selected']) == selected and stage['accepted'] == bool(selected), 'acceptance differs')
            equal(data['after'], data['evaluated'][selected], 'accepted coordinates differ')
            x[stage['slot']] = data['after']
            calls += stage['calls']; accepted += bool(selected)
        equal(state['x_after'], x, 'installed profile coordinates differ')
        mask = x != state['x_before']
        equal(state['changed'], mask, 'reset mask differs')
        require(not mask[:8].any(), 'profile modified untreated slot')
        for name in ('m', 'v', 'offset'):
            expected = state[name+'_before'].copy()
            expected[mask] = event['step'] if name == 'offset' else 0
            equal(state[name+'_after'], expected, 'selective '+name+' reset differs')
        if event['finished'] < (2400 if pilot else 14400):
            require('continuation' in event, 'profile state was not subsequently evaluated')
        if 'continuation' in event:
            continuation = read(directory, event['continuation'])
            for name in ('x', 'm', 'v', 'offset'):
                equal(continuation[name], state[name+'_after'], 'continued '+name+' differs')
            require(int(continuation['step']) == event['step']+1, 'continuation step differs')
            require(sum(continuation['counts']) == 16, 'continuation was not fully scored')
            begin = 0
            for seconds, count in zip(continuation['times'], continuation['counts'], strict=True):
                loss = continuation['losses'][begin:begin+count]
                flags = continuation['feasible'][begin:begin+count]
                matches = [call for call in by_time.get(float(seconds), [])
                    if call['losses'] == [float(v) if np.isfinite(v) else None for v in loss]
                    and call['feasible'] == flags.tolist()]
                require(bool(matches), 'continuation lacks actual Objective calls')
                begin += count
        previous_offset, previous_step = state['offset_after'].copy(), event['step']
    require(visited == list(range(len(audit['stages']))), 'unattached profile stage')
    require(np.isclose(audit['spent_seconds'], total, rtol=0, atol=1e-9), 'total profile charge differs')
    return dict(passed=True, episodes=expected_episodes, calls=calls, accepted=accepted,
                profile_seconds=total, role_counts=dict(power=len(context['power']), squeezers=len(context['squeezers'])))
