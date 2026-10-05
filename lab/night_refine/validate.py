"""Validate actual persisted policy results before any allocation success."""
import hashlib
import json
import math

from lab.campaigns.aux_capture import verify as verify_aux
from lab.public_panel.evidence import runtime_gate
from lab.public_reference.phases import mechanism_failures
from .protocol import SECONDS, require_base


def validated(directory, source, case, receipt=True):
    blob = (directory / 'result.json').read_bytes()
    row = json.loads(blob)
    horizon = 'mechanics600' if case['pilot'] else 'full14400'
    if (row['source'] != source or row['assignment'] != case or
            row['method'] != case['method'] or row['status'] != 'success' or
            row['horizon'] != horizon or row['nominal_seconds'] != SECONDS or
            row['reused_development_case'] != case['case_id'].startswith('C')):
        raise ValueError('Overnight result identity differs')
    require_base(case, row['identity'])
    if row['corpus'] != dict(corpus_overlap=False, canonical_coverage=True,
                              objective_evaluations=0):
        raise ValueError('Overnight corpus exclusion differs')
    if receipt and json.loads((directory / 'validated.json').read_text()) != dict(
            source=source, assignment=case, result_sha256=hashlib.sha256(blob).hexdigest()):
        raise ValueError('validation receipt differs')
    actual = {p.name for p in directory.iterdir() if p.is_file()} - {'result.json', 'validated.json'}
    if set(row['files']) != actual or not {
            'curve.json', 'scored-start.json', 'pre-evaluation.json'} <= actual:
        raise ValueError('raw artifact inventory differs')
    for name, sha in row['files'].items():
        path = directory / name
        if path.name != name or hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError('raw artifact hash differs: ' + name)
    runtime_gate(row['runtime'])
    origin = json.loads((directory / 'scored-start.json').read_text())
    before = json.loads((directory / 'pre-evaluation.json').read_text())
    if (origin != dict(source=source, assignment=case, entry_eval_count=0, at=origin['at'])
            or before['source'] != source or before['assignment'] != case
            or before['identity'] != row['identity'] or before['entry_eval_count'] != 0
            or row['entry_eval_count'] != 0):
        raise ValueError('invalid scored origin')
    stop = case['stop_seconds']
    if not stop <= row['scored_seconds'] <= stop + 30:
        raise ValueError('incomplete scored clock')
    trace = json.loads((directory / 'curve.json').read_text())
    last, count, best = -1., 0, math.inf
    for event in trace:
        t = event['seconds']
        if not math.isfinite(t) or t < last:
            raise ValueError('invalid Objective curve clock')
        for value, feasible in zip(event['losses'], event['feasible'], strict=True):
            if type(feasible) is not bool or (value is not None and not math.isfinite(value)):
                raise ValueError('invalid Objective sample')
            if feasible and value is not None and t <= stop:
                best = min(best, value)
            count += 1
        last = t
    if (last < stop - 30 or count != row['eval_count'] or best != row['loss']):
        raise ValueError('logged feasible endpoint/count differs')
    if mechanism_failures(row['phase_log']):
        raise ValueError('optimizer phase failure')
    from .algorithm import verify
    verify(row, directory, pilot=case['pilot'])
    verify_aux(row, directory)
    return row
