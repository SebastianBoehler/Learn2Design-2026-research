"""Independent phase and paired-fork reconstruction."""
import hashlib
import math
import struct
import numpy as np
from . import protocol
from .allocation import decision


def matrix_hash(matrix):
    return hashlib.sha256(b''.join(struct.pack('<d', x) for row in matrix for x in row)).hexdigest()


def validate(row, probe, source):
    t = row['topology']
    if (t not in protocol.TOPOLOGIES or row['source'] != source or row['status'] != 'success'
            or row['identity'] != probe['identities'][str(t)] or row['runtime'] != probe['runtime']
            or row['parent_gate']['gpu_context_absent'] is not True):
        raise ValueError('paired identity/runtime/status mismatch')
    opt, proposal, seed = protocol.seeds(t)
    if (row['identity']['optimizer_seed'] != opt or row['identity']['proposal_seed'] != proposal
            or row['identity']['topology_seed'] != t):
        raise ValueError('seed mismatch')
    archive = row['phases']['prefix']['best']['params']
    expected = np.asarray(archive) + np.random.default_rng(seed).normal(size=(4, len(archive))) * np.asarray(protocol.BRANCH_SIGMAS)[:, None]
    if not np.array_equal(expected, row['branches']):
        raise ValueError('branch construction mismatch')
    prefix_loss = None
    if row['branches'][0] != row['phases']['prefix']['best']['params']:
        raise ValueError('cold branch differs from prefix archive')
    for name in ('prefix', *protocol.arms(t)):
        phase = row['phases'][name]
        n, seconds = (1, protocol.PREFIX_SECONDS) if name == 'prefix' else (4, protocol.TAIL_SECONDS)
        if ([r['fraction'] for r in phase['resets']] != [.2, .6]
                or any(not r['fraction'] * seconds <= r['seconds'] <= seconds for r in phase['resets'])):
            raise ValueError('reset schedule mismatch')
        if phase['initial_sha256'] != matrix_hash(phase['initial_params']):
            raise ValueError('initial fingerprint mismatch')
        best, previous = [prefix_loss] * n, 0.
        if not math.isfinite(phase['scored_seconds']) or not seconds <= phase['scored_seconds'] <= seconds + 60:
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
            if phase['initial_sha256'] != row['identity']['fork_fingerprints'][0]:
                raise ValueError('prefix initial mismatch')
            prefix_loss = loss
        elif name == 'local':
            if phase['initial_sha256'] != matrix_hash(row['branches']):
                raise ValueError('fork mismatch')
        else:
            if phase['initial_params'][0] != archive:
                raise ValueError('wide anchor mismatch')
            for i in range(1, 4):
                if matrix_hash([phase['initial_params'][i]]) != row['identity']['fork_fingerprints'][i]:
                    raise ValueError('independent start mismatch')
        if phase['allocation_events']:
            raise ValueError('unexpected adaptive allocation')
    a, b = row['phases']['local'], row['phases']['wide']
    return {'topology': t, 'prefix_loss': prefix_loss,
            'local_loss': a['best']['loss'], 'wide_loss': b['best']['loss'],
            'delta': b['best']['loss'] - a['best']['loss'],
            'local_evaluations_per_chain': a['eval_count'] // 4,
            'wide_evaluations_per_chain': b['eval_count'] // 4,
            'promotion_authorized': False}
