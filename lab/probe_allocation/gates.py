"""Pure preregistered selection gates; absent feasible scores never become wins."""
import math


def mean(values):
    if not values or any(value is None or not math.isfinite(value) for value in values):
        raise ValueError('mean requires complete feasible outcomes')
    return sum(values)/len(values)


def passed(deltas,threshold):
    return bool(deltas) and all(value is not None and math.isfinite(value) for value in deltas
        ) and mean(deltas)<=threshold and max(deltas)<=.10


def difference(first,second):
    return None if first is None or second is None else first-second


def short(rows):
    selected,uniform = [],[]
    for lane in ('a','b'):
        values = {rows[index][lane]['assignment']['method']:rows[index][lane]['loss']
                  for index in (3,4,5)}
        selected.append(difference(values['C'],values['R']))
        uniform.append(difference(values['C'],values['U']))
    return passed(selected,0) and all(value is not None for value in uniform) and mean(uniform)<=-.01


def development(rows,branch):
    if branch=='reference':
        for indices in ((8,10),(9,11)):
            deltas = []
            for index in indices:
                values = {row['assignment']['method']:row['loss'] for row in rows[index].values()}
                control = 'N' if index in (8,10) else 'S'
                deltas.append(difference(values['R'],values[control]))
            if not passed(deltas,-.02):
                return False
        return True
    contrasts = {method:[] for method in ('R','N','S') if method!=('R' if branch=='reference' else '')}
    for indices in ((8,9),(10,11)):
        values = {row['assignment']['method']:row['loss']
                  for index in indices for row in rows[index].values()}
        candidate = values['C' if branch=='candidate' else 'R']
        for method in contrasts:
            contrasts[method].append(difference(candidate,values[method]))
    return passed(contrasts['R'],-.01) and all(
        passed(contrasts[method],0) and mean(contrasts[method])<0 for method in ('N','S'))


def promotion(rows):
    deltas = []
    for index in (8,10,12,13,14):
        values = {row['assignment']['method']:row['loss'] for row in rows[index].values()}
        deltas.append(difference(values['C'],values['R']))
    primary,repeat = deltas[:4],deltas[4]
    return passed(primary,-.02) and repeat is not None and repeat<0 and all(
        mean(primary[:index]+primary[index+1:])<=0 for index in range(4))
