"""Source-bound replay of charged power probes, admission and insertion."""
import hashlib
import json
from pathlib import Path
import numpy as np
from .power_operator import CAP, GROUPS, TIMES, RADIUS, candidates, move


def require(ok, message):
    if not ok:
        raise ValueError('power audit: '+message)


def read(directory, receipt):
    name = receipt['file']
    require(Path(name).name == name, 'artifact path differs')
    path = directory/name
    require(hashlib.sha256(path.read_bytes()).hexdigest() == receipt['sha256'],
            'artifact hash differs')
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in data.files}


def exact(a, b, message):
    require(np.array_equal(a, b, equal_nan=True), message)


def rounded_logit_point(actual, expected, power, label='trial'):
    """Allow two libm rounding steps when replaying logit on another host."""
    other = np.ones(len(expected), bool)
    other[power] = False
    exact(actual[other], expected[other], label+' nonpower point differs')
    actual_power, expected_power = actual[power], expected[power]
    upper = np.nextafter(np.nextafter(expected_power, np.inf), np.inf)
    lower = np.nextafter(np.nextafter(expected_power, -np.inf), -np.inf)
    require(np.all((lower <= actual_power) & (actual_power <= upper)),
            label+' point differs')


def logged(curve, seconds, loss, feasible):
    values = [float(x) if np.isfinite(x) else None for x in loss]
    return any(event['seconds'] == seconds and event['losses'] == values and
               event['feasible'] == feasible.tolist() for event in curve)


def verify(row, directory, pilot=False):
    from .power_redistribution import ORIGINAL_SHA
    audit = row['power_redistribution']
    require(row['algorithm_source']['original_sha256'] == ORIGINAL_SHA and
            row['algorithm_source']['method'] == 'POWER_REDISTRIBUTION', 'source differs')
    require(audit['schedule'] == list(TIMES) and audit['cap_seconds'] == CAP,
            'profile protocol differs')
    ctx = audit['context']
    if row['assignment']['topology_seed'] == 425:
        require(len(ctx['power']) == 5, '425 must expose five source powers')
    starts = read(directory, row['selected_starts'])['candidates']
    require(starts.shape == (16, len(ctx['pairs'])), 'native starts differ')
    curve = json.loads((directory/'curve.json').read_text())
    require(len(audit['episodes']) == (1 if pilot else len(TIMES)), 'episode count differs')
    if pilot:
        require(any(stage['episode'] == 0 for stage in audit['stages']),
                'pilot never scored a power model')
    previous_spent = 0.
    stages_seen = []
    for number, episode in enumerate(audit['episodes']):
        require(episode['episode'] == number and episode['scheduled'] == TIMES[number] and
                TIMES[number] <= episode['started'] <= episode['finished'],
                'episode clock differs')
        require(episode['spent_before'] >= previous_spent and
                np.isclose(episode['spent_after'], episode['spent_before']+
                           episode['finished']-episode['started']), 'charge differs')
        previous_spent = episode['spent_after']
        require(len(episode['parent_slots']) <= 4 and
                len(set(episode['parent_slots'])) == len(episode['parent_slots']),
                'parent slots differ')
        for idx, stage in enumerate(audit['stages']):
            if stage['episode'] != number:
                continue
            stages_seen.append(idx)
            require(stage['parent_slot'] in episode['parent_slots'], 'parent differs')
            data = read(directory, stage['artifact'])
            proposed, unit, low, high = candidates(data['parent_x'], ctx)
            require(data['proposed'].shape == proposed.shape, 'candidate proposed shape differs')
            exact(data['proposed'][0], data['parent_x'], 'candidate parent differs')
            for actual, expected in zip(data['proposed'][1:], proposed[1:], strict=True):
                rounded_logit_point(actual, expected, ctx['power'], 'candidate')
            for key, expected in (('unit', unit), ('low', low), ('high', high)):
                exact(data[key], expected, 'candidate '+key+' differs')
            require(any(event['seconds'] == stage['parent_seconds'] and
                len(event['losses']) > stage['parent_slot'] % 8 and
                event['losses'][stage['parent_slot'] % 8] == float(data['parent_loss']) and
                event['feasible'][stage['parent_slot'] % 8] for event in curve),
                'archived parent missing from Objective curve')
            for kind in ('model', 'trial'):
                if not len(data[kind+'_loss']):
                    continue
                measured = np.concatenate([data[kind+'_power_'+group].reshape(
                    len(data[kind+'_loss']), -1)/ctx['thresholds'][group] for group in GROUPS], axis=1)
                exact(data[kind+'_utilization'], measured, kind+' power ratios differ')
            offset = 0
            for call, count in enumerate(data['model_requested']):
                require(0 < count <= 8, 'model batch size differs')
                part = data['proposed'][offset:offset+count]
                padded = np.concatenate((part, np.repeat(part[-1:], 8-count, axis=0)))
                exact(data['model_x'][8*call:8*(call+1)], padded,
                      'model evaluated points differ')
                before, scored, after = data['model_times'][call]
                require(episode['started'] <= before <= scored <= after <= episode['finished'],
                        'model clock differs')
                require(episode['spent_before']+before-episode['started'] < CAP,
                        'model admitted after cap')
                require(logged(curve, float(scored), data['model_loss'][8*call:8*(call+1)],
                               data['model_feasible'][8*call:8*(call+1)]),
                        'model call missing from Objective curve')
                offset += count
            require(offset <= len(proposed), 'model proposed count differs')
            eligible = np.concatenate([np.arange(8) < count for count in data['model_requested']])
            exact(data['model_eligible'], eligible, 'model padding eligibility differs')
            if len(data['delta']):
                sens, util = data['model_sensitivity'], data['model_utilization']
                gradient = np.array([(sens[2*j+2]-sens[2*j+1])/(high[j]-low[j])
                                     for j in range(len(unit))])
                jacobian = np.column_stack([(util[2*j+2]-util[2*j+1])/(high[j]-low[j])
                                            for j in range(len(unit))])
                np.testing.assert_allclose(data['gradient'], gradient, rtol=1e-10, atol=1e-10)
                np.testing.assert_allclose(data['jacobian'], jacobian, rtol=1e-10, atol=1e-10)
                delta = data['delta']
                require(np.max(np.abs(delta)) <= RADIUS+1e-10 and
                        np.all(unit+delta >= 1e-12-1e-10) and
                        np.all(unit+delta <= 1-1e-12+1e-10) and
                        np.all(util[0]+jacobian@delta <= 1+1e-8) and
                        -gradient@delta > 1e-7, 'direction violates measured model')
                trials = len(data['trial_times'])
                require(0 <= trials <= 2, 'trial count differs')
                for trial in range(trials):
                    expected = move(data['parent_x'], ctx, unit,
                                    data['delta']*(1. if trial == 0 else .5))
                    rounded_logit_point(data['trial_x'][8*trial], expected, ctx['power'])
                    exact(data['trial_x'][8*trial:8*(trial+1)],
                          np.repeat(data['trial_x'][8*trial:8*trial+1], 8, axis=0),
                          'trial padding differs')
                    before, scored, after = data['trial_times'][trial]
                    require(episode['started'] <= before <= scored <= after <= episode['finished'],
                            'trial clock differs')
                    require(episode['spent_before']+before-episode['started'] < CAP,
                            'trial admitted after cap')
                    require(logged(curve, float(scored), data['trial_loss'][8*trial:8*(trial+1)],
                                   data['trial_feasible'][8*trial:8*(trial+1)]),
                            'trial call missing from Objective curve')
                if stage['accepted']:
                    chosen = stage['selected_trial']
                    require(chosen in (0, 1) and chosen < trials, 'selected trial differs')
                    j = 8*chosen
                    require(data['trial_feasible'][j] and
                            data['trial_sensitivity'][j] < data['model_sensitivity'][0]-1e-10 and
                            data['trial_loss'][j] < data['model_loss'][0] and
                            data['trial_times'][chosen, 1] <= 14400,
                            'accepted child lacks strict feasible improvement')
                    require(np.isclose(stage['actual_gain'],
                        data['model_sensitivity'][0]-data['trial_sensitivity'][j]),
                        'actual gain differs')
                else:
                    require(stage['selected_trial'] is None, 'rejected child selected')
        state = read(directory, episode['artifact'])
        expected = {key: state[key+'_before'].copy() for key in
                    ('x', 'm', 'v', 'age', 'best_x', 'best_merit')}
        for item in episode['installed']:
            stage = audit['stages'][item['stage']]
            data = read(directory, stage['artifact'])
            require(stage['accepted'] and item['parent_slot'] == stage['parent_slot'],
                    'installation source differs')
            slot, chosen = item['slot'], stage['selected_trial']
            require(slot not in episode['parent_slots'], 'parent overwritten')
            child = data['trial_x'][8*chosen]
            changed = np.flatnonzero(child != data['parent_x'])
            exact(changed, item['changed'], 'changed roles differ')
            require(len(changed) and set(changed).issubset(ctx['power']),
                    'nonpower role changed')
            expected['x'][slot] = expected['best_x'][slot] = child
            expected['m'][slot], expected['v'][slot] = data['parent_m'], data['parent_v']
            expected['age'][slot] = data['parent_age']
            for key in ('m', 'v', 'age'):
                expected[key][slot, changed] = 0
            expected['best_merit'][slot] = data['trial_loss'][8*chosen]
        for key, value in expected.items():
            exact(state[key+'_after'], value, 'installed '+key+' differs')
    require(stages_seen == list(range(len(audit['stages']))), 'unattached stages')
    require(audit['spent_seconds'] >= previous_spent and
            np.isclose(audit['cap_overrun_seconds'], max(0., audit['spent_seconds']-CAP)),
            'total profile charge differs')
    expected_continuations = [e for e in audit['episodes'] if e['installed']]
    require(len(audit['continuations']) == len(expected_continuations),
            'installed child continuation count differs')
    for episode, continuation in zip(expected_continuations, audit['continuations']):
        state = read(directory, episode['artifact'])
        observed = read(directory, continuation['artifact'])
        require(continuation['slots'] == [item['slot'] for item in episode['installed']] and
                continuation['seconds'] >= episode['finished'] and
                int(observed['step']) > episode['step'], 'continuation order differs')
        exact(observed['slots'], [item['slot'] for item in episode['installed']],
              'continued slots differ')
        require(len(observed['times']) == 16 and
                np.all(observed['times'] > episode['finished']) and
                np.isclose(continuation['seconds'], observed['times'][-1], atol=30),
                'continuation clock differs')
        for key in ('x', 'm', 'v', 'age'):
            exact(observed[key], state[key+'_after'], 'continued '+key+' differs')
        for start in (0, 8):
            indices = slice(start, start+8)
            require(logged(curve, float(observed['times'][start]),
                observed['losses'][indices], observed['feasible'][indices]),
                'continuation lacks Objective call')
    return dict(valid=True, episodes=len(audit['episodes']), stages=len(stages_seen),
                accepted=sum(stage['accepted'] for stage in audit['stages']),
                spent_seconds=audit['spent_seconds'])
