"""Independent phase and paired-fork reconstruction."""
import hashlib
import math
import struct
from . import protocol


def matrix_hash(matrix):
    return hashlib.sha256(b''.join(struct.pack('<d', x) for row in matrix for x in row)).hexdigest()


def validate(row, probe, source):
    t = row['topology']
    if (t not in protocol.TOPOLOGIES or row['source'] != source or row['status'] != 'success'
            or row['identity'] != probe['identities'][str(t)] or row['runtime'] != probe['runtime']
            or row['parent_gate']['gpu_context_absent'] is not True):
        raise ValueError('paired identity/runtime/status mismatch')
    prefix_loss = None
    if row['branches'][0] != row['phases']['prefix']['best']['params']:
        raise ValueError('cold branch differs from prefix archive')
    for name in ('prefix', *protocol.arms(t)):
        phase = row['phases'][name]
        n, seconds = (1, protocol.PREFIX_SECONDS) if name == 'prefix' else (4, protocol.TAIL_SECONDS)
        best, previous = [prefix_loss] * n, 0.
        expected_sigmas = list(protocol.NOISE_SIGMAS) if name == 'annealed' else [0.] * n
        if phase['noise_sigmas'] != expected_sigmas:
            raise ValueError('noise policy mismatch')
        if not math.isfinite(phase['scored_seconds']) or phase['scored_seconds'] < seconds:
            raise ValueError('incomplete phase clock')
        for event in phase['trace']:
            clock = event['seconds']
            if not math.isfinite(clock) or not previous <= clock <= seconds:
                raise ValueError('invalid trace clock')
            if len(event['losses']) != n or len(event['feasible']) != n:
                raise ValueError('invalid batch width')
            for i, (loss, feasible) in enumerate(zip(event['losses'], event['feasible'])):
                if type(feasible) is not bool or (loss is not None and not math.isfinite(loss)):
                    raise ValueError('invalid trace value')
                if feasible:
                    if loss is None:
                        raise ValueError('missing feasible loss')
                    best[i] = loss if best[i] is None else min(best[i], loss)
            previous = clock
        if not phase['trace'] or phase['eval_count'] != n * len(phase['trace']) or best != phase['chain_best']:
            raise ValueError('count/incumbent mismatch')
        loss = min(x for x in best if x is not None)
        if phase['best']['loss'] != loss:
            raise ValueError('best mismatch')
        if name == 'prefix':
            prefix_loss = loss
        elif phase['initial_sha256'] != matrix_hash(row['branches']):
            raise ValueError('fork mismatch')
    a, b = row['phases']['plain'], row['phases']['annealed']
    return {'topology': t, 'prefix_loss': prefix_loss,
            'plain_loss': a['best']['loss'], 'annealed_loss': b['best']['loss'],
            'delta': b['best']['loss'] - a['best']['loss'],
            'plain_evaluations_per_chain': a['eval_count'] // 4,
            'annealed_evaluations_per_chain': b['eval_count'] // 4,
            'promotion_authorized': False}
