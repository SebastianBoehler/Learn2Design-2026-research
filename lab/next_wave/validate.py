"""Check frozen identity, complete Objective log and policy-specific raw evidence."""
import hashlib
import json
import math

from lab.public_panel.evidence import runtime_gate
from .protocol import assignment, require_base, PILOT_SECONDS, SECONDS


def validated(directory, source, index, pilot=False, receipt=True):
    blob = (directory / 'result.json').read_bytes()
    row = json.loads(blob)
    case = assignment(index, pilot=pilot)
    if (row['source'] != source or row['assignment'] != case or
            row['method'] != case['method'] or row['status'] != 'success' or
            row['horizon'] != ('mechanics2400' if pilot else 'full14400') or
            row['reused_development_case'] is not True):
        raise ValueError('result identity or horizon differs')
    require_base(index, row['identity'])
    if receipt:
        stamp = json.loads((directory / 'validated.json').read_text())
        if stamp != dict(source=source, assignment=case,
                         result_sha256=hashlib.sha256(blob).hexdigest()):
            raise ValueError('result validation receipt differs')
    actual_files = {path.name for path in directory.iterdir() if path.is_file()} - {
        'result.json', 'validated.json'}
    if set(row['files']) != actual_files or not {
            'curve.json', 'scored-start.json', 'pre-evaluation.json'} <= actual_files:
        raise ValueError('raw artifact inventory differs')
    for name, sha in row['files'].items():
        if ((directory / name).name != name or
                hashlib.sha256((directory / name).read_bytes()).hexdigest() != sha):
            raise ValueError('raw artifact hash differs: ' + name)
    runtime_gate(row['runtime'])
    origin = json.loads((directory / 'scored-start.json').read_text())
    if (origin['source'] != source or origin['assignment'] != case or
            origin['entry_eval_count'] != 0 or row['entry_eval_count'] != 0):
        raise ValueError('invalid scored origin')
    target = PILOT_SECONDS if pilot else SECONDS
    if not target <= row['scored_seconds'] <= target + 30:
        raise ValueError('incomplete clock')
    trace = json.loads((directory / 'curve.json').read_text())
    best, last, count = math.inf, -1, 0
    for event in trace:
        t = event['seconds']
        if not math.isfinite(t) or t < last:
            raise ValueError('invalid curve clock')
        for value, feasible in zip(event['losses'], event['feasible'], strict=True):
            if (type(feasible) is not bool or
                    (value is not None and not math.isfinite(value))):
                raise ValueError('invalid Objective result')
            count += 1
            if feasible and value is not None and t <= SECONDS:
                best = min(best, value)
        last = t
    if last < target - 30 or count != row['eval_count'] or best != row['loss']:
        raise ValueError('logged endpoint/count differs')
    from lab.public_reference.phases import mechanism_failures
    if mechanism_failures(row['phase_log']):
        raise ValueError('optimizer phase failure')
    from .worker import policy
    policy(case['method']).verify(row, directory, pilot)
    if case['method'] in ('UPDATE_COOLING', 'PORTFOLIO'):
        from .telemetry import verify as verify_telemetry
        verify_telemetry(row, directory)
    from .aux_capture import verify as verify_aux
    verify_aux(row, directory)
    return row
