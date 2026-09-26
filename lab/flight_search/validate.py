"""Verify source, clock, true logged outcomes, and complete recorded search coverage."""
import hashlib
import json
import math
import numpy as np
from lab.public_panel.evidence import runtime_gate
from lab.proposal_followup.validate import arrays
from lab.architecture_search.validate import canonical_losses, logged_calls
from .protocol import assignment, PILOT_SECONDS


def validated(directory, source, index, pilot=False):
    blob = (directory/'result.json').read_bytes()
    row = json.loads(blob)
    stamp = json.loads((directory/'validated.json').read_text())
    case = assignment(index)
    if row['source'] != source or row['assignment'] != case or row['status'] != 'success' or row['method'] != case['method']:
        raise ValueError('flight result identity differs')
    if row['horizon'] != ('mechanics600' if pilot else 'full14400'):
        raise ValueError('flight horizon differs')
    if stamp != dict(source=source, assignment=case, result_sha256=hashlib.sha256(blob).hexdigest()):
        raise ValueError('flight result stamp differs')
    for name, sha in row['files'].items():
        if (directory/name).name != name or hashlib.sha256((directory/name).read_bytes()).hexdigest() != sha:
            raise ValueError('raw file hash differs: '+name)
    runtime_gate(row['runtime'])
    origin = json.loads((directory/'scored-start.json').read_text())
    if origin['source'] != source or origin['assignment'] != case or origin['entry_eval_count'] != 0 or row['entry_eval_count'] != 0:
        raise ValueError('invalid scored origin')
    target = PILOT_SECONDS if pilot else 14400
    if not target <= row['scored_seconds'] <= target+30:
        raise ValueError('incomplete horizon')
    trace = json.loads((directory/'curve.json').read_text())
    losses, flags, times = [], [], []
    best, last = math.inf, -1
    for event in trace:
        now = event['seconds']
        if not math.isfinite(now) or now < last:
            raise ValueError('invalid curve clock')
        last = now
        for value, flag in zip(event['losses'], event['feasible'], strict=True):
            if type(flag) is not bool or (value is not None and not math.isfinite(value)):
                raise ValueError('invalid logged value')
            losses.append(np.nan if value is None else value)
            flags.append(flag); times.append(now)
            if flag and value is not None and now <= 14400:
                best = min(best, value)
    if last < target-30 or best != row['loss'] or len(losses) != row['eval_count']:
        raise ValueError('endpoint/count reconstruction differs')
    for key in ('initial_screen', 'selected_starts'):
        arrays(directory, row[key])
    from .control_validation import controls, development
    development(directory,row)
    if row['selected_starts']['arrays']['candidates']['shape'][0] != 16:
        raise ValueError('selected population incomplete')
    if row['method'] in ('N', 'U', 'S'):
        controls(directory,row)
        from lab.public_reference.phases import mechanism_failures
        if mechanism_failures(row['phase_log']):
            raise ValueError('control mechanism failure')
        return row
    with np.load(directory/row['initial_screen']['file'], allow_pickle=False) as screen:
        if len(screen['candidates']) != 1024:
            raise ValueError('initial screen count differs')
        np.testing.assert_array_equal(canonical_losses(screen['losses']), losses[:1024])
        np.testing.assert_array_equal(screen['feasible'], flags[:1024])
    evidence = row['search_evidence']
    offset = 1024
    calls = requested = 0
    call_state = {}
    for record in evidence['evaluation_shards']:
        arrays(directory, record)
        with np.load(directory/record['file'], allow_pickle=False) as data:
            size = len(data['loss'])
            np.testing.assert_array_equal(canonical_losses(data['loss']), losses[offset:offset+size])
            np.testing.assert_array_equal(data['feasible'], flags[offset:offset+size])
            np.testing.assert_array_equal(data['seconds'], times[offset:offset+size])
            if not np.isfinite(data['points']).all():
                raise ValueError('nonfinite evaluated point')
            c, n = logged_calls(data, call_state)
            calls += c; requested += n; offset += size
    if (offset != len(losses) or offset-1024 != evidence['actual_evaluations']
            or requested != evidence['requested_evaluations'] or calls != evidence['calls']
            or evidence['padding_evaluations'] != evidence['actual_evaluations']-requested):
        raise ValueError('search evaluation coverage differs')
    for record in evidence['retained'].values():
        arrays(directory, record)
    from . import recombination, coupling, joint
    dict(DE=recombination, COUPLING=coupling, JOINT=joint)[row['method']].validate(directory,row)
    return row
