"""Prospective gates; signed losses averaged within topology first."""
import math
from lab.refinement_clock.gates import mean


def mechanism(rows):
    reference,candidate = rows[0]['a'],rows[0]['b']
    entries = [reference,candidate]
    if reference['identity']!=candidate['identity']:
        return dict(passed=False,reason='diagnostic base mismatch')
    initial = reference['records'][0]['before']
    valid = all(len(row['records'])==3 and 0<row['elapsed']<=3600
        and math.isfinite(row['noise']) and math.isfinite(row['response'])
        and row['records'][2]['applied_perturbation']>0
        and all(record['finite'] and record['calls']==24 and 0<record['seconds']
        and record['points']==1536 and record['before']==initial for record in row['records'])
        for row in entries)
    ratio = mean([record['seconds'] for record in candidate['records']])/mean(
        [record['seconds'] for record in reference['records']])
    amplified = reference['response']>reference['noise'] and reference['response']>0
    reduced = candidate['response']<=.75*reference['response']
    feasible = min(record['feasible'] for record in candidate['records'])>=min(
        record['feasible'] for record in reference['records'])
    return dict(passed=valid and amplified and reduced and feasible and ratio<=1.1,
        valid=valid,amplified=amplified,reduced=reduced,feasible=feasible,overhead_ratio=ratio,
        reference_noise=reference['noise'],reference_response=reference['response'],
        candidate_noise=candidate['noise'],candidate_response=candidate['response'])


def contrasts(rows,seeds):
    grouped = {seed:{method:[] for method in ('D','N','R','S')} for seed in seeds}
    for index,lanes in rows.items():
        if index<2:
            continue
        for row in lanes.values():
            case = row['assignment']
            if case['topology_seed'] in grouped:
                grouped[case['topology_seed']][case['method']].append(row['loss'])
    results = {}
    for seed,methods in grouped.items():
        counts = {'D':2,'N':2,'R':0,'S':0} if seed==410 else {'D':4,'N':2,'R':1,'S':1}
        if any(len(methods[method])!=count for method,count in counts.items()):
            raise ValueError('incomplete panel')
        averages = {method:mean(values) for method,values in methods.items() if values}
        results[seed] = dict(means=averages,values=methods,
            deltas={method:averages['D']-value for method,value in averages.items() if method!='D'})
    return results


def development(rows):
    try:
        panel = contrasts(rows,(408,409))
        passed = all(mean([row['deltas'][method] for row in panel.values()])<=threshold
            for method,threshold in (('N',-.02),('R',0),('S',0)))
        return dict(passed=passed and max(row['deltas']['N'] for row in panel.values())<=.10,panel=panel)
    except ValueError as error:
        return dict(passed=False,reason=str(error))


def final(rows):
    try:
        panel = contrasts(rows,(408,409,410))
        deltas = [row['deltas']['N'] for row in panel.values()]
        average = mean(deltas)
        alternatives = [average+(new-old)/len(row['values']['D'])/3
            for row in panel.values() for old in row['values']['D'] for new in row['values']['D']]
        sensitive = min(alternatives)<0<max(alternatives)
        passed = development(rows)['passed'] and average<=-.02 and max(deltas)<=.10 and all(
            mean(deltas[:index]+deltas[index+1:])<=0 for index in range(3)) and not sensitive
        return dict(passed=passed,panel=panel,mean_native_delta=average,repeat_sensitive=sensitive)
    except ValueError as error:
        return dict(passed=False,reason=str(error))
