"""Identical observational hooks bind full screens and selected starts to raw bytes."""
import hashlib
import os
import time
import numpy as np


def array_identity(array):
    value = np.ascontiguousarray(array)
    return {'sha256': hashlib.sha256(value.tobytes()).hexdigest(),
            'dtype': value.dtype.str, 'shape': list(value.shape)}


def retain(path, arrays):
    temporary = path.with_suffix('.npz.tmp')
    if path.exists():
        raise ValueError('screen evidence already exists')
    with temporary.open('xb') as stream:
        np.savez(stream, **arrays)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    return {'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'arrays': {name: array_identity(value) for name, value in arrays.items()}}


def install(algo, output, row):
    audit = row['screen_audit'] = {'screens': [], 'observation_seconds': 0.0}
    screen = algo._screen_once
    gradient = algo._chunked_vg_aux

    def observed_screen(obj, *args, **kwargs):
        before = len(obj.loss_history)
        result = screen(obj, *args, **kwargs)
        started = time.monotonic()
        candidates, merits = result[:2]
        losses = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        feasible = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if len(candidates) != len(losses) or len(merits) != len(losses):
            raise ValueError('full screen and logged evaluations differ in count')
        arrays = {'candidates': candidates, 'merits': merits,
                  'losses': losses, 'feasible': feasible}
        if len(result) == 3 and result[2] is not None:
            arrays['fingerprints'] = result[2]
        path = output.with_name(output.stem + f'.screen-{len(audit["screens"]) + 1}.npz')
        audit['screens'].append(retain(path, arrays))
        audit['observation_seconds'] += time.monotonic() - started
        return result

    def observed_gradient(obj, candidates, *args, **kwargs):
        if 'selected_starts' not in audit:
            started = time.monotonic()
            path = output.with_name(output.stem + '.selected-starts.npz')
            audit['selected_starts'] = retain(path, {'candidates': np.asarray(candidates)})
            audit['observation_seconds'] += time.monotonic() - started
        return gradient(obj, candidates, *args, **kwargs)

    algo._screen_once = observed_screen
    algo._chunked_vg_aux = observed_gradient


def verify(row, output, original_sha256):
    audit = row['screen_audit']
    fork = row['algorithm_source']
    variant = row['method'] == 'rank4_logit_diversity'
    if (fork['original_sha256'] != original_sha256 or
            fork['changed_expressions'] != int(variant) or
            (fork['fork_sha256'] == original_sha256) == variant):
        raise ValueError('algorithm source-fork mismatch')
    if variant:
        from .identity import ASSETS
        from .logit_diversity import variant_source
        expected = hashlib.sha256(variant_source((ASSETS/'rank4_compatible.py').read_text()).encode()).hexdigest()
        if fork['fork_sha256'] != expected:
            raise ValueError('variant fork differs from frozen expression change')
    return verify_arrays(row, output, original_sha256)


def verify_arrays(row, output, original_sha256):
    """Verify retained bytes after the caller has bound its exact algorithm fork."""
    audit, fork = row['screen_audit'], row['algorithm_source']
    if len(audit['screens']) != 1 or 'selected_starts' not in audit:
        raise ValueError('initial screen or selected starts missing')
    records = [*audit['screens'], audit['selected_starts']]
    for record in records:
        path = output.parent / record['file']
        if path.parent != output.parent or path.name != record['file']:
            raise ValueError('invalid screen artifact path')
        if hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
            raise ValueError('screen artifact hash mismatch')
        with np.load(path, allow_pickle=False) as data:
            if set(data.files) != set(record['arrays']):
                raise ValueError('screen array inventory mismatch')
            for name in data.files:
                if array_identity(data[name]) != record['arrays'][name]:
                    raise ValueError('screen array bytes mismatch')
    arrays = audit['screens'][0]['arrays']
    if not {'candidates', 'merits', 'losses', 'feasible'}.issubset(arrays):
        raise ValueError('screen observations incomplete')
    n, dimensions = arrays['candidates']['shape']
    if any(arrays[k]['shape'] != [n] for k in ('merits','losses','feasible')):
        raise ValueError('screen observations differ in count')
    if audit['selected_starts']['arrays']['candidates']['shape'][1] != dimensions:
        raise ValueError('selected-start dimensions differ')
    return {'passed': True, 'files_verified': len(records),
            'original_sha256': original_sha256, 'fork_sha256': fork['fork_sha256']}


def compare_pair(rows):
    native, variant = rows['rank4'], rows['rank4_logit_diversity']
    a = native['screen_audit']['screens'][0]['arrays']
    b = variant['screen_audit']['screens'][0]['arrays']
    if a['candidates'] != b['candidates']:
        raise ValueError('complete initial candidate pools differ')
    return {'complete_candidate_pool_equal': True,
            'losses_equal': a['losses'] == b['losses'],
            'merits_equal': a['merits'] == b['merits'],
            'feasibility_equal': a['feasible'] == b['feasible'],
            'selected_starts_equal': native['screen_audit']['selected_starts']['arrays']
                                    == variant['screen_audit']['selected_starts']['arrays'],
            'full_state_or_trajectory_equivalence_established': False}
