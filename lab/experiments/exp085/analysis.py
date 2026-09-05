"""Reconstruct profile depth and feasible incumbents from complete batch traces."""
import math
from . import protocol


def validate(row, probe, source):
    n, t = row['size'], row['topology']
    if row.get('parent_gate', {}).get('gpu_context_absent') is not True:
        raise ValueError('missing parent GPU isolation gate')
    if (row['task_id'] != protocol.task_id(t, n) or row['source'] != source
            or row['identity'] != probe['identities'][str(t)]):
        raise ValueError('profile identity mismatch')
    if row['status'] != 'success' or row['budget_seconds'] != protocol.SECONDS:
        raise ValueError('unsuccessful or wrong-budget row')
    elapsed = row['scored_seconds']
    if not math.isfinite(elapsed) or elapsed < protocol.SECONDS:
        raise ValueError('incomplete scored clock')
    best, previous = [None] * n, 0.
    for event in row['trace']:
        seconds = event['seconds']
        if not previous <= seconds <= protocol.SECONDS:
            raise ValueError('invalid trace clock')
        losses, feasible = event['losses'], event['feasible']
        if len(losses) != n or len(feasible) != n:
            raise ValueError('wrong batch width')
        for i, (loss, valid) in enumerate(zip(losses, feasible)):
            if type(valid) is not bool or (loss is not None and not math.isfinite(loss)):
                raise ValueError('invalid event')
            if valid:
                if loss is None:
                    raise ValueError('feasible missing loss')
                best[i] = loss if best[i] is None else min(best[i], loss)
        previous = seconds
    if not row['trace'] or len(row['trace']) * n != row['eval_count'] or best != row['chain_best']:
        raise ValueError('count or incumbent mismatch')
    return {'task_id': row['task_id'], 'size': n, 'topology': t,
            'total_evaluations': row['eval_count'], 'evaluations_per_chain': len(row['trace']),
            'evaluations_per_second': row['eval_count'] / elapsed,
            'best_feasible_loss': min((x for x in best if x is not None), default=None),
            'worker_seconds': row['worker_seconds'], 'warmup_seconds': row['warmup_seconds'], 'promotion_authorized': False}
