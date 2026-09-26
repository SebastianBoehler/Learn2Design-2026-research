"""Reconstruct each scored endpoint and the registered quota mechanism."""
import hashlib
import json
import math
import numpy as np

from lab.public_panel.evidence import runtime_gate
from lab.proposal_followup.validate import arrays
from lab.cma_population.protocol import GENERATIONS, ISLANDS, POPULATION
from .protocol import assignment, pilot_assignment, PILOT_SECONDS, SECONDS
from .selection import select


def validated(directory, source, index=None, pilot=False):
    blob = (directory/'result.json').read_bytes()
    row = json.loads(blob)
    case = pilot_assignment() if pilot else assignment(index)
    stamp = json.loads((directory/'validated.json').read_text())
    if (row['source'] != source or row['assignment'] != case or
            row['method'] != case['method'] or row['status'] != 'success' or
            row['horizon'] != ('mechanics1200' if pilot else 'full14400')):
        raise ValueError('result identity or horizon differs')
    if stamp != dict(source=source, assignment=case,
                     result_sha256=hashlib.sha256(blob).hexdigest()):
        raise ValueError('validated result receipt differs')
    for name, sha in row['files'].items():
        if (directory/name).name != name or hashlib.sha256((directory/name).read_bytes()).hexdigest() != sha:
            raise ValueError('raw artifact hash differs: '+name)
    runtime_gate(row['runtime'])
    origin = json.loads((directory/'scored-start.json').read_text())
    if (origin['source'] != source or origin['assignment'] != case or
            origin['entry_eval_count'] != 0 or row['entry_eval_count'] != 0):
        raise ValueError('invalid scored origin')
    target = PILOT_SECONDS if pilot else SECONDS
    if not target <= row['scored_seconds'] <= target+30:
        raise ValueError('incomplete clock')
    trace = json.loads((directory/'curve.json').read_text())
    losses, flags, best, last = [], [], math.inf, -1
    for event in trace:
        t = event['seconds']
        if not math.isfinite(t) or t < last:
            raise ValueError('invalid curve clock')
        last = t
        for value, flag in zip(event['losses'], event['feasible'], strict=True):
            if type(flag) is not bool or (value is not None and not math.isfinite(value)):
                raise ValueError('invalid Objective result')
            losses.append(np.nan if value is None else value)
            flags.append(flag)
            if flag and value is not None and t <= SECONDS:
                best = min(best, value)
    if last < target-30 or best != row['loss'] or len(losses) != row['eval_count']:
        raise ValueError('logged endpoint/count differs')
    for key in ('initial_screen', 'selected_starts'):
        arrays(directory, row[key])
    with np.load(directory/row['initial_screen']['file'], allow_pickle=False) as data:
        initial = {key: data[key].copy() for key in data.files}
    if (len(initial['candidates']) != 1024 or
            row['selected_starts']['arrays']['candidates']['shape'][0] != 16):
        raise ValueError('incomplete initial or selected population')
    np.testing.assert_allclose(initial['losses'], losses[:1024], rtol=0, atol=0, equal_nan=True)
    np.testing.assert_array_equal(initial['feasible'], flags[:1024])
    from lab.public_reference.phases import mechanism_failures
    if mechanism_failures(row['phase_log']):
        raise ValueError('optimizer phase failure')
    samples = row['trajectory_samples']
    if samples['cadence'] != 50 or samples['waves'] < 1 or samples['recording_seconds'] < 0:
        raise ValueError('sparse trajectory accounting differs')
    expected_waves = [w for w in range(1, samples['waves']+1) if w == 1 or w%50 == 0]
    retained_waves = []
    for record in samples['samples']:
        arrays(directory, record)
        with np.load(directory/record['file'], allow_pickle=False) as snapshot:
            wave = int(snapshot['wave'])
            if (int(snapshot['eval_count_after'])-int(snapshot['eval_count_before']) != 16 or
                    len(snapshot['points']) != 16 or snapshot['grad'].shape != snapshot['points'].shape or
                    not np.isfinite(snapshot['points']).all()):
                raise ValueError('trajectory sample dimensions differ')
            retained_waves.append(wave)
    if sorted(retained_waves+samples['incomplete_sample_waves']) != expected_waves:
        raise ValueError('trajectory sample cadence differs')
    if row['method'] == 'S':
        if row['proposal'] != dict(generations=0, evaluations=0, seconds=0.):
            raise ValueError('unexpected submission proposal work')
        return row
    for key in ('proposal_arrays', 'handoff_pool'):
        arrays(directory, row[key])
    work = row['proposal']
    if work['evaluations'] != GENERATIONS*ISLANDS*POPULATION or work['generations'] != GENERATIONS*ISLANDS:
        raise ValueError('fixed proposal work incomplete')
    with np.load(directory/row['proposal_arrays']['file'], allow_pickle=False) as data:
        proposals = {key: data[key].copy() for key in data.files}
    np.testing.assert_allclose(proposals['losses'].reshape(-1),
                               losses[1024:1024+work['evaluations']], rtol=0, atol=0, equal_nan=True)
    np.testing.assert_array_equal(proposals['feasible'].reshape(-1),
                                  flags[1024:1024+work['evaluations']])
    if row['method'] == 'Q':
        if row['quota_admission_called'] != 1:
            raise ValueError('quota admission missing')
        arrays(directory, row['quota_selection'])
        x = np.concatenate([initial['candidates'], proposals['candidates'].reshape(-1, initial['candidates'].shape[1])])
        merit = np.concatenate([initial['merits'], proposals['merits'].reshape(-1)])
        origins = np.concatenate([np.full(1024, -1, dtype=np.int64),
            np.repeat(proposals['events'][:, 1].astype(np.int64), POPULATION)])
        expected = select(x, merit, origins, row['public_bounds'])
        with np.load(directory/row['quota_selection']['file'], allow_pickle=False) as data:
            for name, values in expected.items():
                np.testing.assert_array_equal(data[name], values)
            selected_pool = data['selected_pool_indices']
        with np.load(directory/row['selected_starts']['file'], allow_pickle=False) as data:
            np.testing.assert_array_equal(data['candidates'], x[expected['selected_indices']])
        with np.load(directory/row['handoff_pool']['file'], allow_pickle=False) as data:
            np.testing.assert_array_equal(data['candidates'], x[expected['pool_indices']])
            np.testing.assert_array_equal(data['merits'], merit[expected['pool_indices']])
            np.testing.assert_array_equal(data['candidates'][selected_pool], x[expected['selected_indices']])
    return row
