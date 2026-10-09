"""Reconstruct observed moment ages and full-horizon advancement from raw rows."""
import math


def validate_observations(row, rules):
    import numpy as np
    if (row.get('age_stage') != rules.stage or row.get('nominal_seconds') != 14400
            or row.get('stop_seconds') != rules.SECONDS):
        raise ValueError('prefix/full campaign clock identity mismatch')
    if not row.get('numerical_probe', {}).get('passed'):
        raise ValueError('numerical/overhead probe failed')
    if row.get('wall_seconds', 0) > (7200 if rules.SECONDS==5400 else 16200):
        raise ValueError('stage wall cap exceeded')
    report = row['correction_age']
    from .protocol import correction_policy
    if report['corrected'] != correction_policy(row['method']):
        raise ValueError('correction-age intervention identity mismatch')
    if row['method'] == 'rank4_mixed_age' and report.get('corrected_slots') != list(range(0,16,2)):
        raise ValueError('mixed correction slot mask differs')
    events, samples = report['events'], report['samples']
    resets = np.zeros(16, dtype=int)
    previous = 0
    for event in events:
        step, slots = event['step'], event['slots']
        if step < previous or not slots or len(set(slots)) != len(slots):
            raise ValueError('invalid clear event ordering or mask')
        if any(i < 0 or i >= 16 for i in slots):
            raise ValueError('invalid clear event slot')
        if event['ages_before'] != (step-resets[slots]).tolist():
            raise ValueError('moment-clear correction age mismatch')
        if event['kind'] == 'selection' and slots != list(range(16)):
            raise ValueError('native selection must clear every slot')
        if event['kind'] not in ('selection', 'kick'):
            raise ValueError('unregistered moment clear')
        resets[slots] = step
        previous = step
    if report['ages'] != (report['global_step']-resets).tolist():
        raise ValueError('terminal correction ages differ')
    for sample in samples:
        reset = np.zeros(16, dtype=int)
        for event in events:
            if event['step'] < sample['step']:
                reset[event['slots']] = event['step']
        if sample['ages'] != (sample['step']-reset).tolist():
            raise ValueError('post-clear sample age mismatch')
        if any(len(sample[k]) != 16 for k in
               ('update_norm', 'gradient_norm', 'finite_update', 'losses', 'feasible')):
            raise ValueError('post-clear sample shape mismatch')
        if (not all(sample['finite_update']) or
                not all(math.isfinite(x) for k in ('update_norm','gradient_norm') for x in sample[k])):
            raise ValueError('nonfinite post-clear update or gradient')
    fixed = [e for e in events if e['kind']=='kick' and .32 <= e['progress'] <= .33]
    sampled = {s['step'] for s in samples}
    if not any(set(range(e['step']+1, e['step']+101)) <= sampled for e in fixed):
        raise ValueError('scheduled-kick recovery coverage incomplete')
    if rules.SECONDS == 14400:
        for cutoff in (.5, .8):
            if not any(e['kind']=='selection' and cutoff <= e['progress'] <= cutoff+.01 for e in events):
                raise ValueError('full-horizon selection coverage incomplete')
    return dict(passed=True, clear_events=len(events), observed_updates=len(samples),
                scheduled_kick_recovery_observed=True)


def advancement(deltas, stage):
    values = list(deltas)
    if not all(math.isfinite(x) for x in values):
        return False
    if stage in ('development', 'mixed-development'):
        return len(values)==2 and max(values)<0 and sum(values)/2 <= -.02
    if stage == 'confirmation':
        return (len(values)==5 and sum(values)/5 <= -.02
                and sum(x<0 for x in values)>=4 and max(values)<=.02
                and all((sum(values)-x)/4<0 for x in values)
                and sum(values[::2])/3<0 and sum(values[1::2])/2<0)
    raise ValueError('prefixes do not decide efficacy')
