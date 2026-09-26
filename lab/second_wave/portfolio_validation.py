"""Reconstruct portfolio admission and audit protected populations without scoring."""
import json
import numpy as np
from lab.proposal_followup.validate import arrays
from .portfolio import select


def verify(row, directory, pilot=False):
    if row['method_mechanism'] != dict(method='PORTFOLIO', expected_native=1024,
            expected_proposals=8192, admission_complete=True,
            protected_population_sizes=[8, 8], corrected_per_population=[4, 4]):
        raise ValueError('portfolio mechanism incomplete')
    if row['portfolio_admission_called'] != 1 or row['proposal']['evaluations'] != 8192 or row['proposal']['generations'] != 256:
        raise ValueError('portfolio acquisition incomplete')
    data = {}
    for key in ('initial_screen', 'proposal_arrays', 'portfolio_selection', 'selected_starts', 'handoff_pool'):
        arrays(directory, row[key])
        with np.load(directory/row[key]['file'], allow_pickle=False) as archive:
            data[key] = {name: archive[name].copy() for name in archive.files}
    initial, proposal = data['initial_screen'], data['proposal_arrays']
    curve = json.loads((directory/'curve.json').read_text())
    logged_losses = [np.nan if value is None else value for event in curve for value in event['losses']]
    logged_flags = [value for event in curve for value in event['feasible']]
    for name, actual, logged in (
            ('loss', np.concatenate([initial['losses'], proposal['losses'].reshape(-1)]), logged_losses),
            ('feasible', np.concatenate([initial['feasible'], proposal['feasible'].reshape(-1)]), logged_flags)):
        np.testing.assert_allclose(actual, logged[:9216], rtol=0, atol=0, equal_nan=True,
                                   err_msg='acquisition '+name+' differs from Objective log')
    if len(initial['candidates']) != 1024 or proposal['candidates'].shape[:2] != (256, 32):
        raise ValueError('portfolio candidate counts differ')
    expected_events = np.array([(generation, island) for generation in range(64) for island in range(4)])
    np.testing.assert_array_equal(proposal['events'][:, :2], expected_events)
    joined = {name: np.concatenate([initial[name], proposal[name].reshape((-1, *initial[name].shape[1:]))])
              for name in ('candidates', 'merits', 'fingerprints')}
    selected = select(joined['candidates'], joined['merits'], joined['fingerprints'])
    selection = data['portfolio_selection']
    np.testing.assert_array_equal(selection['selected_indices'], selected)
    np.testing.assert_array_equal(selection['selected_merits'], joined['merits'][selected])
    np.testing.assert_array_equal(selection['population'], np.repeat(np.arange(2), 8))
    origins = np.concatenate([np.full(1024, -1), np.repeat(proposal['events'][:, 1].astype(int), 32)])
    np.testing.assert_array_equal(selection['selected_origins'], origins[selected])
    np.testing.assert_array_equal(data['selected_starts']['candidates'], joined['candidates'][selected])
    for name, values in joined.items():
        np.testing.assert_array_equal(data['handoff_pool'][name], values)
    audit = row['portfolio_audit']
    population = np.repeat(np.arange(2), 8)
    np.testing.assert_array_equal(audit['population'], population)
    if audit['corrected_slots'] != list(range(0, 16, 2)):
        raise ValueError('correction portfolio differs')
    ancestry = dict(enumerate(population.tolist()))
    for event in audit['events']:
        slot, lineage = event['slot'], event['lineage']
        if not 0 <= slot < 16 or event['population'] != population[slot] or lineage != len(ancestry):
            raise ValueError('restart population or lineage sequence differs')
        if 'parent_slot' in event and (population[event['parent_slot']] != population[slot] or
                ancestry[event['parent_lineage']] != population[slot]):
            raise ValueError('restart crossed protected population')
        if event['kind'] == 'donor-restart' and not {'topology', 'entry_index', 'distance', 'loss'} <= event['donor'].keys():
            raise ValueError('donor identity missing')
        ancestry[lineage] = int(population[slot])
    if not audit['states']:
        raise ValueError('evaluated optimizer state missing')
    kinds = []
    for record in audit['states']:
        arrays(directory, record)
        with np.load(directory/record['file'], allow_pickle=False) as state:
            kinds.append(record['kind'])
            np.testing.assert_array_equal(state['population'], population)
            if state['x'].shape != state['m'].shape or state['x'].shape != state['v'].shape or len(state['x']) != 16:
                raise ValueError('optimizer state shape differs')
            if state['age'].shape != (16,) or (state['age'] < 0).any():
                raise ValueError('optimizer age differs')
            for label in ('lineage', 'best_lineage'):
                if any(ancestry[int(identity)] != population[slot] for slot, identity in enumerate(state[label])):
                    raise ValueError('retained state crossed source population')
            if record['kind'] == 'selection-after':
                for label in ('m', 'v', 'age'):
                    if not np.all(state[label] == 0):
                        raise ValueError('selection failed to clear submitted state')
            if record['kind'] == 'kick-after':
                for label in ('m', 'v', 'age'):
                    if not np.all(state[label][state['kick_idx']] == 0):
                        raise ValueError('kick failed to clear submitted state')
            if record['kind'] == 'evaluated-before-update':
                if int(state['eval_count_after'])-int(state['eval_count_before']) != 16:
                    raise ValueError('incomplete gradient wave mislabeled as evaluated')
                before, after = int(state['eval_count_before']), int(state['eval_count_after'])
                np.testing.assert_allclose(state['loss'], logged_losses[before:after], rtol=0, atol=0, equal_nan=True)
                np.testing.assert_array_equal(state['feasible'], logged_flags[before:after])
                if state['grad'].shape != state['x'].shape:
                    raise ValueError('gradient shape differs')
                if int(state['step']) == 1:
                    np.testing.assert_array_equal(state['x'], joined['candidates'][selected])
    if 'evaluated-before-update' not in kinds:
        raise ValueError('first admitted population was not evaluated')
    if not pilot and kinds.count('selection-after') != 2:
        raise ValueError('complete native selection schedule missing')
    return dict(valid=True, scope='mechanics2400' if pilot else 'full14400',
                source_protected=True, admission_counts=[8, 8], lineage_events=len(audit['events']))
