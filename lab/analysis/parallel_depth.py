"""One-, two- and four-hour readouts from complete future parallel traces."""
import math


def readouts(trace, size, eval_count, scored_seconds):
    """Reconstruct observed incumbents without interpolating or evaluating."""
    if type(size) is not int or size < 1:
        raise ValueError('invalid population size')
    if not math.isfinite(scored_seconds) or scored_seconds < 14400:
        raise ValueError('incomplete four-hour worker')
    if not trace or len(trace) * size != eval_count:
        raise ValueError('evaluation count mismatch')
    best, previous, cursor, result = [None] * size, 0., 0, []
    for cutoff in (3600, 7200, 14400):
        while cursor < len(trace):
            event = trace[cursor]
            seconds = event['seconds']
            if not math.isfinite(seconds) or not previous <= seconds <= 14400:
                raise ValueError('invalid trace clock')
            if seconds > cutoff:
                break
            losses, feasible = event['losses'], event['feasible']
            if len(losses) != size or len(feasible) != size:
                raise ValueError('wrong batch width')
            for i, (loss, valid) in enumerate(zip(losses, feasible)):
                if type(valid) is not bool or (loss is not None and not math.isfinite(loss)):
                    raise ValueError('invalid trace value')
                if valid:
                    if loss is None:
                        raise ValueError('feasible missing loss')
                    best[i] = loss if best[i] is None else min(best[i], loss)
            previous, cursor = seconds, cursor + 1
        result.append({'seconds': cutoff, 'evaluations': cursor * size,
                       'evaluations_per_chain': cursor, 'chain_best': best.copy(),
                       'best_feasible_loss': min((x for x in best if x is not None), default=None)})
    return result
