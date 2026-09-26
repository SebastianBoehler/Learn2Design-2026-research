"""PORTFOLIO interaction test: retain survivor moments and ages at selection.

EXP113 lost with this switch on submitted S; retention is not a correctness fix.
The shared verifier reconstructs acquisition and checks actual state transitions.
"""
import json
import numpy as np
from lab.second_wave import portfolio
from lab.proposal_followup.validate import arrays


def build(path, directory, row, seed):
    algorithm = portfolio.build(path, directory, row, seed)
    algorithm.inner.select_keep_moments = True
    row['method_mechanism'].update(method='MEMORY', select_keep_moments=True)
    row['algorithm_source'] = dict(row['algorithm_source'], select_keep_moments=True)
    row['memory_prior'] = 'EXP113: submitted S retention lost 0.41168858 vs 0.07199746 on 395'
    return algorithm


def read(directory, record):
    arrays(directory, record)
    with np.load(directory/record['file'], allow_pickle=False) as archive:
        return {name: archive[name].copy() for name in archive.files}


def selection_state(before, after, replaced, keep_moments):
    """Survivors retain exact state; overwritten chains start with zero history."""
    replaced = np.asarray(replaced, dtype=int)
    if len(replaced) != len(np.unique(replaced)):
        raise ValueError('selection replacement inventory differs')
    if np.any((replaced < 0) | (replaced >= 16)):
        raise ValueError('selection replacement outside population')
    kept = np.setdiff1d(np.arange(16), replaced)
    np.testing.assert_array_equal(np.sort(replaced), np.flatnonzero(after['lineage'] != before['lineage']))
    np.testing.assert_array_equal(after['x'][kept], before['x'][kept])
    for name in ('m', 'v', 'age'):
        cleared = replaced if keep_moments else np.arange(16)
        if np.any(after[name][cleared] != 0):
            raise ValueError('selection failed to clear replacement state')
        if keep_moments:
            np.testing.assert_array_equal(after[name][kept], before[name][kept],
                                          err_msg='selection changed survivor '+name)


def verify_policy(row, directory, pilot, method, selector):
    memory = method == 'MEMORY'
    proposals = 8192 if memory else 0
    mechanism = dict(method=method, expected_native=1024, expected_proposals=proposals,
        admission_complete=True, protected_population_sizes=[8, 8], corrected_per_population=[4, 4],
        select_keep_moments=memory)
    if row['method_mechanism'] != mechanism or row['portfolio_admission_called'] != 1:
        raise ValueError('overnight admission mechanism incomplete')
    if row['proposal']['evaluations'] != proposals or row['proposal']['generations'] != (256 if memory else 0):
        raise ValueError('overnight acquisition count differs')
    names = ['initial_screen', 'portfolio_selection', 'selected_starts', 'handoff_pool']
    data = {key: read(directory, row[key]) for key in names}
    initial = data['initial_screen']
    if len(initial['candidates']) != 1024:
        raise ValueError('native screen incomplete')
    joined = {name: initial[name] for name in ('candidates', 'merits', 'fingerprints')}
    losses, flags = initial['losses'], initial['feasible']
    origins = np.full(1024, -1, dtype=int)
    if memory:
        proposal = read(directory, row['proposal_arrays'])
        if proposal['candidates'].shape[:2] != (256, 32):
            raise ValueError('proposal shape differs')
        expected = [(generation, island) for generation in range(64) for island in range(4)]
        np.testing.assert_array_equal(proposal['events'][:, :2], expected)
        joined = {name: np.concatenate([value, proposal[name].reshape((-1, *value.shape[1:]))])
                  for name, value in joined.items()}
        losses = np.concatenate([losses, proposal['losses'].reshape(-1)])
        flags = np.concatenate([flags, proposal['feasible'].reshape(-1)])
        origins = np.r_[origins, np.repeat(proposal['events'][:, 1].astype(int), 32)]
    elif 'proposal_arrays' in row or row['proposal']['method'] != 'none':
        raise ValueError('native twin contains proposal work')
    trace = json.loads((directory/'curve.json').read_text())
    logged = [np.nan if x is None else x for event in trace for x in event['losses']]
    feasible = [x for event in trace for x in event['feasible']]
    np.testing.assert_allclose(losses, logged[:1024+proposals], rtol=0, atol=0, equal_nan=True)
    np.testing.assert_array_equal(flags, feasible[:1024+proposals])
    selected = selector(joined['candidates'], joined['merits'], joined['fingerprints'])
    selection = data['portfolio_selection']
    population = np.repeat(np.arange(2), 8)
    np.testing.assert_array_equal(selection['selected_indices'], selected)
    np.testing.assert_array_equal(selection['selected_merits'], joined['merits'][selected])
    np.testing.assert_array_equal(selection['selected_origins'], origins[selected])
    np.testing.assert_array_equal(selection['population'], population)
    starts = joined['candidates'][selected]
    np.testing.assert_array_equal(data['selected_starts']['candidates'], starts)
    for name, values in joined.items():
        np.testing.assert_array_equal(data['handoff_pool'][name], values)
    audit = row['portfolio_audit']
    np.testing.assert_array_equal(audit['population'], population)
    if audit['corrected_slots'] != list(range(0, 16, 2)):
        raise ValueError('correction portfolio differs')
    ancestry = dict(enumerate(population.tolist()))
    replacements = {}
    for event in audit['events']:
        slot, lineage = event['slot'], event['lineage']
        if not 0 <= slot < 16 or event['population'] != population[slot] or lineage != len(ancestry):
            raise ValueError('restart population or lineage sequence differs')
        if 'parent_slot' in event and (population[event['parent_slot']] != population[slot] or
                ancestry[event['parent_lineage']] != population[slot]):
            raise ValueError('restart crossed protected population')
        if event['kind'] == 'donor-restart' and not {'topology', 'entry_index', 'distance', 'loss'} <= event['donor'].keys():
            raise ValueError('donor identity missing')
        if event['kind'] == 'selection':
            replacements.setdefault(event['step'], []).append(slot)
        ancestry[lineage] = int(population[slot])
    selection_steps, first, before = [], False, None
    for record in audit['states']:
        state = read(directory, record)
        kind, step = record['kind'], int(state['step'])
        np.testing.assert_array_equal(state['population'], population)
        if state['x'].shape != state['m'].shape or state['x'].shape != state['v'].shape or len(state['x']) != 16:
            raise ValueError('optimizer state shape differs')
        if state['age'].shape != (16,) or np.any(state['age'] < 0):
            raise ValueError('optimizer age differs')
        for label in ('lineage', 'best_lineage'):
            if any(ancestry[int(identity)] != population[slot] for slot, identity in enumerate(state[label])):
                raise ValueError('retained state crossed population')
        if kind == 'selection-before':
            if before is not None:
                raise ValueError('selection state pair incomplete')
            before = state
        if kind == 'selection-after':
            if before is None or int(before['step']) != step:
                raise ValueError('selection state pair differs')
            selection_state(before, state, replacements.get(step, []), memory)
            before = None
            selection_steps.append(step)
        if kind == 'kick-after':
            for name in ('m', 'v', 'age'):
                if np.any(state[name][state['kick_idx']] != 0):
                    raise ValueError('kick failed to clear state')
        if kind == 'evaluated-before-update':
            start, end = int(state['eval_count_before']), int(state['eval_count_after'])
            if end-start != 16 or state['grad'].shape != state['x'].shape:
                raise ValueError('gradient wave incomplete')
            np.testing.assert_allclose(state['loss'], logged[start:end], rtol=0, atol=0, equal_nan=True)
            np.testing.assert_array_equal(state['feasible'], feasible[start:end])
            if step == 1:
                np.testing.assert_array_equal(state['x'], starts)
                if start != 1024+proposals:
                    raise ValueError('extra acquisition evaluations before first gradient')
                first = True
    if not first or before is not None or not set(replacements) <= set(selection_steps):
        raise ValueError('optimizer evidence incomplete')
    if len(selection_steps) != len(set(selection_steps)) or (not pilot and len(selection_steps) != 2):
        raise ValueError('complete selection schedule missing')
    return dict(valid=True, scope='mechanics2400' if pilot else 'full14400',
        source_protected=True, admission_counts=[8, 8], lineage_events=len(audit['events']),
        select_keep_moments=memory, selections_checked=len(selection_steps))


def verify(row, directory, pilot=False):
    return verify_policy(row, directory, pilot, 'MEMORY', portfolio.select)
