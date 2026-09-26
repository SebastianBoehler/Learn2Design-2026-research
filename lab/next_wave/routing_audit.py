"""Source-specific R audits: scored probes, coherent children and freeze/release."""
import json
from types import SimpleNamespace
import numpy as np
from .routing_operator import context, proposals, powers, choose, read, TIMES, CAP, GROUPS


def require(test, message):
    if not test:
        raise ValueError('R '+message)


def equal(a, b, message):
    require(np.array_equal(a, b, equal_nan=True), message)


def match_curve(trace, seconds, losses, feasible):
    values = [float(v) if np.isfinite(v) else None for v in losses]
    return any(call['seconds'] == seconds and call['losses'] == values
        and call['feasible'] == feasible.tolist() for call in trace)


def verify(row, directory, pilot=False):
    from .routing import ORIGINAL_SHA
    audit = row['routing']
    require(row['algorithm_source']['original_sha256'] == ORIGINAL_SHA, 'source differs')
    require(row['algorithm_source']['method'] == 'R', 'method differs')
    require(audit['schedule'] == list(TIMES) and audit['cap_seconds'] == CAP, 'schedule differs')
    ctx = audit['context']
    rebuilt = context(SimpleNamespace(bounds=ctx['bounds'], optimization_pairs=ctx['pairs'],
                                      power_thresholds=ctx['thresholds']))
    require(rebuilt == ctx, 'role classification differs')
    starts = read(directory, row['selected_starts'])['candidates']
    require(starts.shape == (16, len(ctx['pairs'])), 'native start shape differs')
    trace = json.loads((directory/'curve.json').read_text())
    for state in audit['states']:
        read(directory, state['artifact'])
    require(len(audit['episodes']) == (1 if pilot else 4), 'episode count differs')
    stages_seen, children = [], []
    previous_spent = 0.
    for number, event in enumerate(audit['episodes']):
        require(event['episode'] == number and event['scheduled'] == TIMES[number], 'episode order differs')
        require(TIMES[number] <= event['started'] <= event['finished'], 'episode clock differs')
        require(event['spent_before'] >= previous_spent, 'profile charge reversed')
        previous_spent = event['spent_before']+event['finished']-event['started']
        state = read(directory, event['artifact'])
        parents = state['parent_slots'].tolist()
        ranked = [i for i in range(16) if np.isfinite(state['archive_losses'][i])]
        ranked.sort(key=lambda i: (state['archive_losses'][i], i))
        require(parents == ranked[:4], 'feasible parent ranking differs')
        require(len(parents) <= 4 and len(set(parents)) == len(parents), 'parent slots differ')
        order = [i for i in range(16) if i not in parents and state['protect_before'][i] <= event['started']]
        order.sort(key=lambda i: (-state['current_merit'][i], i))
        equal(state['replacement_order'], order, 'weak-slot ordering differs')
        qualified = []
        episode_stages = [(i, s) for i, s in enumerate(audit['stages']) if s['episode'] == number]
        for index, stage in episode_stages:
            stages_seen.append(index)
            require(stage['parent_slot'] in parents, 'probe parent missing')
            data = read(directory, stage['artifact'])
            slot = stage['parent_slot']
            for key in ('x', 'm', 'v', 'age'):
                equal(data['parent_'+key], state['archive_'+key][slot], 'archived parent '+key+' differs')
            equal(data['parent_loss'], state['archive_losses'][slot], 'archived parent loss differs')
            local = stage['parent_call_index']
            require(any(call['seconds'] == stage['parent_seconds'] and local < len(call['losses'])
                and call['losses'][local] == float(data['parent_loss']) and call['feasible'][local]
                for call in trace), 'archived parent lacks actual feasible Objective call')
            proposed = proposals(data['parent_x'], ctx, number)
            equal(data['candidates'], proposed, 'routing proposals differ')
            offset = 0
            overrun = 0.
            for call, count in enumerate(data['requested']):
                require(count == min(8, len(proposed)-offset) and count > 0, 'probe prefix differs')
                part = proposed[offset:offset+count]
                expected = np.concatenate((part, np.repeat(part[-1:], 8-count, axis=0)))
                equal(data['x'][8*call:8*(call+1)], expected, 'evaluated probe differs')
                before, after, logged = data['times'][call]
                require(event['started'] <= before <= logged <= after <= event['finished'], 'probe clock differs')
                require(event['spent_before']+before-event['started'] < CAP, 'probe admitted beyond cap')
                require(match_curve(trace, logged, data['loss'][8*call:8*(call+1)],
                                    data['feasible'][8*call:8*(call+1)]), 'probe lacks actual Objective call')
                overrun = max(overrun, event['spent_before']+after-event['started']-CAP)
                offset += count
            require(np.isclose(stage['cap_overrun_seconds'], overrun, atol=1e-9, rtol=0), 'call overrun differs')
            eligible = np.concatenate([np.arange(8) < count for count in data['requested']])
            eligible &= np.repeat(data['times'][:, 2] <= 14400., 8)
            equal(data['eligible'], eligible, 'probe eligibility differs')
            _, utilization = powers({'power_values': {k: data['power_'+k] for k in GROUPS}},
                                     ctx['thresholds'], len(data['x']))
            equal(data['utilization'], utilization, 'headroom differs')
            selected = choose(data['x'], data['loss'], data['feasible'], utilization, eligible, ctx)
            require(selected == stage['selected'] == int(data['selected']), 'selected child differs')
            require(stage['accepted'] == bool(selected), 'acceptance flag differs')
            if selected:
                qualified.append((index, data, stage))
        require(len(event['installed']) == min(len(qualified), len(order)), 'child count differs')
        expected = {key: state[key+'_before'].copy() for key in
                    ('x', 'm', 'v', 'age', 'lineage', 'until', 'protect', 'best_x', 'best_merit')}
        for insertion, (index, data, stage), slot in zip(event['installed'], qualified, order):
            require(insertion['stage'] == index and insertion['slot'] == slot, 'child order differs')
            require(insertion['parent_slot'] == stage['parent_slot'], 'parent identity differs')
            require(insertion['parent_lineage'] == stage['lineage'], 'parent lineage differs')
            require(slot not in parents, 'parent overwritten')
            selected = stage['selected']
            mask = data['x'][selected] != data['parent_x']
            require(mask.sum() == 1 and insertion['coordinate'] == int(np.flatnonzero(mask)[0]), 'changed coordinate differs')
            require(insertion['coordinate'] in ctx['reflectivity'], 'nonreflectivity changed')
            for key in ('m', 'v', 'age'):
                expected[key][slot] = data['parent_'+key]
                expected[key][slot, mask] = 0
            expected['x'][slot] = expected['best_x'][slot] = data['x'][selected]
            expected['best_merit'][slot] = data['loss'][selected]
            expected['lineage'][slot] = insertion['lineage']
            now = insertion['seconds']
            require(event['started'] <= now <= event['finished'], 'insertion clock differs')
            require(insertion['release'] == now+300 and insertion['protected_until'] == now+600, 'protection duration differs')
            expected['until'][slot] = np.where(mask, now+300, 0.)
            expected['protect'][slot] = now+600
            children.append(dict(**insertion, value=float(data['x'][selected, insertion['coordinate']])))
        for key, value in expected.items():
            equal(state[key+'_after'], value, 'installed '+key+' differs')
        if event['installed'] and event['finished'] < (2400 if pilot else 14400)-30:
            matches = [e for e in audit['events'] if e['kind'] == 'installed_evaluated' and e['step'] == event['step']+1]
            require(bool(matches), 'installed child never evaluated')
            first = read(directory, matches[0]['artifact'])
            for key in ('x', 'm', 'v', 'age', 'lineage'):
                equal(first[key], state[key+'_after'], 'first child evaluation '+key+' differs')
    require(stages_seen == list(range(len(audit['stages']))), 'unattached stage')
    require(audit['spent_seconds'] >= previous_spent, 'final charge incomplete')
    for event in audit['events']:
        if event['kind'] in ('installed_evaluated', 'release_evaluated'):
            data = read(directory, event['artifact'])
            require(data['grad'].shape == data['x'].shape, 'evaluated gradient shape differs')
            for seconds in np.unique(data['times']):
                indices = np.flatnonzero(data['times'] == seconds)
                require(match_curve(trace, float(seconds), data['loss'][indices], data['feasible'][indices]),
                        'continued child lacks actual Objective call')
        if event['kind'] in ('kick', 'selection'):
            state = read(directory, event['artifact'])
            protected = np.zeros(16, bool)
            for child in children:
                if child['seconds'] <= event['seconds'] < child['protected_until']:
                    protected[child['slot']] = True
            equal(state['x_before'][protected], state['x_after'][protected], 'native event moved protected child')
    freeze = read(directory, audit['freeze_trace'])['trace']
    require(freeze.ndim == 2 and freeze.shape[1] == 8, 'freeze trace shape differs')
    for child in children:
        slot, coord = child['slot'], child['coordinate']
        rows = freeze[(freeze[:, 2] == slot) & (freeze[:, 3] == coord)
                      & (freeze[:, 1] >= child['seconds']) & (freeze[:, 1] < child['release'])]
        if child['release'] < (2400 if pilot else 14400):
            require(len(rows) > 0, 'child never frozen')
        if len(rows):
            equal(rows[:, 4], np.full(len(rows), child['value']), 'frozen coordinate moved')
            equal(rows[:, 5:], np.zeros((len(rows), 3)), 'frozen memory or age advanced')
        for event in audit['events']:
            if event['kind'] in ('kick', 'selection', 'rescue'):
                require(not (slot in event['slots'] and child['seconds'] <= event['seconds'] < child['protected_until']),
                        'protected child replaced')
        releases = [event for event in audit['events'] if event['kind'] == 'release'
                    and event['seconds'] >= child['release'] and read(directory, event['artifact'])['mask'][slot, coord]]
        if child['release'] < (2400 if pilot else 14400)-30:
            require(bool(releases), 'release missing')
            release = releases[0]
            data = read(directory, release['artifact'])
            require(data['x'][slot, coord] == child['value'], 'release moved physical point')
            for key in ('m', 'v'):
                expected = data[key+'_before'].copy()
                expected[data['mask']] = 0
                equal(data[key+'_after'], expected, 'release changed other memory')
            require(data['age'][slot, coord] == 0, 'release lifetime not reset')
            continuation = [event for event in audit['events'] if event['kind'] == 'release_evaluated'
                            and event['step'] == release['step']+1]
            require(bool(continuation), 'released state never evaluated')
            point = read(directory, continuation[0]['artifact'])
            require(slot in point['slots'], 'release continuation slot missing')
            equal(point['x'][slot], data['x'][slot], 'released evaluation moved before scoring')
            for key in ('m', 'v'):
                equal(point[key][slot], data[key+'_after'][slot], 'released evaluation memory differs')
    return dict(passed=True, episodes=len(audit['episodes']), stages=len(stages_seen),
                accepted=len(children), charged_seconds=audit['spent_seconds'])
