"""Different algorithms share evaluation contracts, not donor or moment internals."""
from datetime import datetime
import hashlib
import json
import math
from .protocol import Contract
from .deadline import require_score_admission
from .submission_admission import ORIGIN


def validate_method(row, rules):
    if (rules.stage != 'submission-comparison' or row.get('age_stage') != rules.stage
            or row.get('nominal_seconds') != 14400 or row.get('stop_seconds') != 14400):
        raise ValueError('submission comparison clock identity mismatch')
    methods = rules.run_methods(row['topology'])
    index = row.get('age_arm_index')
    if type(index) is not int or index not in (0, 1) or methods[index] != row['method']:
        raise ValueError('submission comparison arm order mismatch')
    require_score_admission(rules.stage, index, datetime.fromisoformat(row['scoring_started_at']))
    if row['method'] == 'control':
        expected = json.loads(ORIGIN.read_text())['comparator_source_sha256']
        if row.get('control_source_sha256') != expected:
            raise ValueError('old comparator source differs from submission48')
        return dict(passed=True, exact_submission48=True, source_sha256=expected)
    package = row.get('submission_package', {}).get('validation', {})
    if package.get('passed') is not True:
        raise ValueError('candidate did not execute a validated portable package')
    from .analysis import validate_observations
    return dict(passed=True, correction_age=validate_observations(row, rules), package=package)


def compare_pair(rows):
    if set(rows) != {'control', 'rank4_mixed_age'}:
        raise ValueError('submission comparison requires both exact methods')
    old, candidate = rows['control'], rows['rank4_mixed_age']
    for key in ('source', 'identity', 'runtime', 'topology', 'nominal_seconds', 'stop_seconds'):
        if old[key] != candidate[key]:
            raise ValueError('submission comparison shared identity differs: ' + key)
    for row in rows.values():
        validate_method(row, Contract('submission-comparison'))
    return dict(shared_evaluator_base_seeds_runtime=True,
                method_internal_initial_states_equal=False,
                input_identity_sha256=hashlib.sha256(json.dumps(old['identity'],sort_keys=True).encode()).hexdigest())


def qualification(results):
    if len(results) != 2 or {r['topology'] for r in results} != {393, 394}:
        raise ValueError('submission qualification requires both fresh groups')
    old=[]; candidate=[]
    for result in sorted(results,key=lambda r:r['topology']):
        rows=result['rows']; losses={r['method']:r['loss'] for r in rows}
        if len(rows)!=2 or set(losses)!={'control','rank4_mixed_age'}:
            raise ValueError('submission qualification requires both full methods')
        a,b=losses['control'],losses['rank4_mixed_age']
        if not all(math.isfinite(x) for x in (a,b)):
            raise ValueError('submission qualification requires finite scores')
        old.append(a);candidate.append(b)
    if sum(old)<=0:
        raise ValueError('relative qualification requires positive old mean')
    deltas=[b-a for a,b in zip(old,candidate)]
    ratio=sum(candidate)/sum(old)
    return dict(passed=max(deltas)<0 and ratio<=.80,deltas=deltas,mean_ratio=ratio,
                scope='two fresh development pairs; no leaderboard or native-superiority claim')
