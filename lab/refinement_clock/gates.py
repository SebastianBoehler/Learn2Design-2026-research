"""Mean-oriented gates using all repeated candidates, never the best repeat."""
import math


def compare_prefix(first,second):
    return {name+'_equal':first['arrays'][field]==second['arrays'][field]
        for name,field in (('input','candidates'),('gradient','gradients'),('loss','losses'))}


def mean(values):
    if not values or any(value is None or not math.isfinite(value) for value in values):
        raise ValueError('incomplete finite sample')
    return sum(values)/len(values)


def mechanism(rows):
    entries = [rows[index][lane] for index in (0,1) for lane in ('a','b')]
    first = entries[0]
    for entry in entries:
        details = entry['refinement']
        if (entry['identity']!=first['identity'] or entry['initial_screen']!=first['initial_screen']
                or details['evaluated_points']!=1536 or details['steps']!=24
                or details['chunk_size']!=8 or len(entry['gradient_prefix'])!=2
                or details['before']!=first['refinement']['before']):
            return dict(passed=False,reason='input identity or fixed-work contract differs')
    overhead = mean([rows[1][lane]['refinement']['seconds'] for lane in ('a','b')]) / mean(
        [rows[0][lane]['refinement']['seconds'] for lane in ('a','b')])
    return dict(passed=overhead<=1.10,overhead_ratio=overhead,
        first_gradient=[compare_prefix(first['gradient_prefix'][0],entry['gradient_prefix'][0]) for entry in entries])


def contrasts(rows,seeds):
    grouped = {seed:{method:[] for method in ('F','R','N','S')} for seed in seeds}
    for index,lanes in rows.items():
        if index<4:
            continue
        for row in lanes.values():
            assignment = row['assignment']
            if assignment['topology_seed'] in grouped:
                grouped[assignment['topology_seed']][assignment['method']].append(row['loss'])
    result = dict(deltas={method:[] for method in ('R','N','S')},candidate_spreads=[],candidate_means=[])
    for methods in grouped.values():
        if len(methods['F'])!=3 or any(len(methods[method])!=1 for method in ('R','N','S')):
            raise ValueError('incomplete matched factorial panel')
        candidate = mean(methods['F'])
        result['candidate_means'].append(candidate)
        result['candidate_spreads'].append(max(methods['F'])-min(methods['F']))
        for method in ('R','N','S'):
            result['deltas'][method].append(candidate-mean(methods[method]))
    return result


def development(rows):
    try:
        result = contrasts(rows,(405,406))
        result['passed'] = all(mean(values)<=(-.01 if method=='R' else 0.) and max(values)<=.15
            for method,values in result['deltas'].items())
        return result
    except ValueError as error:
        return dict(passed=False,reason=str(error))


def final(rows):
    try:
        result = contrasts(rows,(405,406,407))
        repeat = [rows[3][lane]['loss'] for lane in ('a','b')]
        mean(repeat)
        result['diagnostic_candidate_spread'] = max(repeat)-min(repeat)
        result['calibrated'] = max([*result['candidate_spreads'],result['diagnostic_candidate_spread']])<=.05
        result['passed'] = result['calibrated'] and all(
            mean(values)<=-.02 and max(values)<=.15 and all(
                mean(values[:index]+values[index+1:])<=0 for index in range(3))
            for values in result['deltas'].values())
        return result
    except (ValueError,KeyError) as error:
        return dict(passed=False,reason=str(error))
