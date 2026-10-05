"""Source-bound full-horizon validation for the new public-topology panel."""
import hashlib
import json
import math

from lab.public_panel.evidence import runtime_gate
from lab.followup_wave.protocol import feasible_best
from lab.followup_wave.aux_capture import verify as verify_aux
from .protocol import HERE, assignment, require_base, SECONDS


def validate_case(index, row):
    require_base(index, row['identity'])
    expected = json.loads((HERE / 'bases.json').read_text())['cases'][str(index // 2)]
    # The base hash binds problem_spec, bounds and optimization pairs; the
    # identity intentionally stores that digest rather than problem_spec.
    if (row['identity']['base_hash'] != expected['base_hash'] or
            row['corpus'] != dict(corpus_overlap=False, canonical_coverage=True,
                                  objective_evaluations=0)):
        raise ValueError('fresh-panel topology or donor exclusion differs')


def validated(directory, source, index, receipt=True):
    blob = (directory / 'result.json').read_bytes()
    row = json.loads(blob)
    case = assignment(index)
    if (row['source'] != source or row['assignment'] != case or
            row['method'] != case['method'] or row['status'] != 'success' or
            row['horizon'] != 'full14400' or row['reused_development_case'] is not False):
        raise ValueError('fresh-panel result identity differs')
    validate_case(index, row)
    if receipt and json.loads((directory / 'validated.json').read_text()) != dict(
            source=source, assignment=case, result_sha256=hashlib.sha256(blob).hexdigest()):
        raise ValueError('validation receipt differs')
    actual = {p.name for p in directory.iterdir() if p.is_file()} - {'result.json', 'validated.json'}
    if set(row['files']) != actual or not {
            'curve.json', 'scored-start.json', 'pre-evaluation.json'} <= actual:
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
    if not SECONDS <= row['scored_seconds'] <= SECONDS + 30:
        raise ValueError('incomplete clock')
    trace = json.loads((directory / 'curve.json').read_text())
    last, count = -1, 0
    for event in trace:
        t = event['seconds']
        if not math.isfinite(t) or t < last:
            raise ValueError('invalid curve clock')
        for value, feasible in zip(event['losses'], event['feasible'], strict=True):
            if type(feasible) is not bool or (value is not None and not math.isfinite(value)):
                raise ValueError('invalid Objective result')
            count += 1
        last = t
    if last < SECONDS - 30 or count != row['eval_count'] or feasible_best(trace, SECONDS) != row['loss']:
        raise ValueError('logged endpoint/count differs')
    from lab.public_reference.phases import mechanism_failures
    if mechanism_failures(row['phase_log']):
        raise ValueError('optimizer phase failure')
    if case['method'] == 'S':
        from lab.reset_age.mixed import fork_identity
        from lab.public_reference.identity import ASSETS
        if (row['algorithm_source'] != fork_identity(ASSETS / 'rank4_compatible.py') or
                row['initial_screen']['arrays']['candidates']['shape'][0] != 1024 or
                row['selected_starts']['arrays']['candidates']['shape'][0] != 16 or
                row['proposal'] != dict(generations=0, evaluations=0, seconds=0.)):
            raise ValueError('submitted control identity differs')
    else:
        from lab.followup_wave.power_redistribution import verify
        verify(row, directory)
    verify_aux(row, directory)
    return row
