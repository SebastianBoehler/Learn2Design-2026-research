"""Reconstruct scores from complete batched Objective histories."""
import math
from . import protocol
from .phases import mechanism_failures


def validate(row, probe, source, age_stage=None):
    from lab.reset_age.protocol import contract
    rules = contract(age_stage)
    t = row['topology']
    if (row['status'] != 'success' or row['source'] != source
            or row['identity'] != probe['identity'] or row['runtime'] != probe['runtime']
            or row['method'] not in rules.allowed_methods(t)
            or not row['parent_gate']['gpu_context_absent']):
        raise ValueError('identity or runtime mismatch')
    best, count, previous = math.inf, 0, 0.
    checkpoints = {str(s): None for s in (3600, 7200, 14400)}
    for event in row['trace']:
        seconds = event['seconds']
        if seconds < previous or seconds < 0 or seconds > row['scored_seconds'] + 1:
            raise ValueError('nonmonotonic clock')
        previous = seconds
        if len(event['losses']) != len(event['feasible']) or not event['losses']:
            raise ValueError('batch shape mismatch')
        count += len(event['losses'])
        for loss, feasible in zip(event['losses'], event['feasible']):
            if feasible and loss is not None and math.isfinite(loss) and seconds <= rules.SECONDS:
                best = min(best, loss)
        for cutoff in checkpoints:
            if seconds <= int(cutoff) and math.isfinite(best):
                checkpoints[cutoff] = best
    if count != row['eval_count'] or not math.isfinite(best) or row['entry_eval_count'] != 0:
        raise ValueError('invalid count or feasible archive')
    # Preserve native early-stop safety, but reject materially shortened runs.
    if not rules.SECONDS - 120 <= row['scored_seconds'] <= rules.SECONDS + 120:
        raise ValueError('incomplete scored budget')
    if row['wall_seconds'] > 16200:
        raise ValueError('per-method runtime cap exceeded')
    if row['method'] in rules.RANK4_METHODS:
        phases = row['phase_log']
        if not any(s.startswith('donor dist=') for s in phases):
            raise ValueError('native corpus starts were not exercised')
        if mechanism_failures(phases):
            raise ValueError('public recipe logged a mechanism failure')
    result = dict(topology=t, method=row['method'], loss=best, checkpoints=checkpoints,
                evaluations=count, scored_seconds=row['scored_seconds'],
                last_evaluation_seconds=previous, promotion_authorized=False)
    if 'screen_audit' in row or row['method'] == 'rank4_logit_diversity':
        audit = row['screen_audit']['validation']
        if audit.get('passed') is not True:
            raise ValueError('screen audit failed')
        result['screen_audit'] = audit
    if age_stage == 'submission-comparison':
        from lab.reset_age.submission_validation import validate_method
        result['method_validation'] = validate_method(row, rules)
        result['age_stage'] = age_stage
    elif age_stage is not None:
        from lab.reset_age.analysis import validate_observations
        result['correction_age'] = validate_observations(row, rules)
        result['age_stage'] = age_stage
    return result
