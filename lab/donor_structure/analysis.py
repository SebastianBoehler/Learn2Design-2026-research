"""Own-source short-prefix validity, artifact fidelity and descriptive paired gate."""
import hashlib
import math
from pathlib import Path
import statistics
from lab.public_reference.phases import mechanism_failures
from . import protocol


def validate(row, probe, source):
    topology = row['topology']
    if (topology not in protocol.TOPOLOGIES or row['method'] not in protocol.METHODS
            or row['status'] != 'success' or row['source'] != source or probe['source'] != source
            or row['identity'] != probe['identity'] or row['runtime'] != probe['runtime']
            or not row['parent_gate']['gpu_context_absent'] or row['entry_eval_count'] != 0
            or probe['objective_evaluations'] != 0 or probe['corpus_overlap']
            or not probe['canonical_coverage']):
        raise ValueError('identity, source or runtime mismatch')
    if (row['schedule_seconds'] != protocol.SCHEDULE_SECONDS or row['scored_cap'] != protocol.SECONDS
            or probe['schedule_seconds'] != protocol.SCHEDULE_SECONDS or probe['scored_cap'] != protocol.SECONDS
            or row['permutation_seed'] != protocol.seeds(topology)[2]):
        raise ValueError('schedule or permutation identity mismatch')
    optimizer, proposal, _ = protocol.seeds(topology)
    if (row['identity']['topology_seed'], row['identity']['optimizer_seed'],
            row['identity']['proposal_seed']) != (topology, optimizer, proposal):
        raise ValueError('registered seeds mismatch')
    if (not math.isfinite(row['scored_seconds'])
            or not protocol.SECONDS - 5 <= row['scored_seconds'] <= protocol.SECONDS + 120
            or not math.isfinite(row['wall_seconds']) or not 0 < row['wall_seconds'] <= protocol.ARM_WALL_SECONDS):
        raise ValueError('incomplete prefix clock')
    if mechanism_failures(row['phase_log']) or not any(x.startswith('donor dist=') for x in row['phase_log']):
        raise ValueError('native mechanism failed')
    if any(x.startswith('select@') for x in row['phase_log']):
        raise ValueError('full-horizon selection occurred in early prefix')
    diagnostic = row['diagnostic']
    if not diagnostic['initial_bank_only'] or not diagnostic['bank']['marginals_exact']:
        raise ValueError('bank intervention mismatch')
    screen = diagnostic['screen']
    if screen['entry_eval_count'] != 0 or screen['exit_eval_count'] != 1024:
        raise ValueError('incomplete native screen')
    count, previous, best = 0, 0.0, math.inf
    first_feasible = None
    screen_feasible, screen_count = 0, 0
    attainment = {str(target): None for target in protocol.THRESHOLDS}
    for event in row['trace']:
        seconds = event['seconds']
        if not math.isfinite(seconds) or not previous <= seconds <= row['scored_seconds'] + 1:
            raise ValueError('nonmonotonic trace clock')
        previous = seconds
        losses, feasible = event['losses'], event['feasible']
        if not losses or len(losses) != len(feasible) or any(type(flag) is not bool for flag in feasible):
            raise ValueError('invalid trace shape or feasibility type')
        for loss, flag in zip(losses, feasible):
            finite_feasible = flag and loss is not None and math.isfinite(loss)
            if count < screen['exit_eval_count']:
                screen_count += 1
                screen_feasible += int(finite_feasible)
            count += 1
            if finite_feasible and seconds <= protocol.SECONDS:
                best = min(best, loss)
                if first_feasible is None:
                    first_feasible = seconds
                for target in attainment:
                    if attainment[target] is None and loss <= float(target):
                        attainment[target] = seconds
    if count != row['eval_count'] or count <= 1024:
        raise ValueError('evaluation count mismatch or no refinement')
    return dict(topology=topology, method=row['method'], loss=best if math.isfinite(best) else None,
                evaluations=count, first_feasible_seconds=first_feasible,
                attainment_seconds=attainment, censor_seconds=protocol.SECONDS,
                screen_finite_feasible_fraction=screen_feasible/screen_count,
                scored_seconds=row['scored_seconds'], schedule_seconds=protocol.SCHEDULE_SECONDS,
                mechanism_exercised=diagnostic['bank']['changed_entries'] > 0,
                promotion_authorized=False)


def validate_artifacts(row, directory):
    import numpy as np
    from .transform import array_hash, marginal_bits, permute_bank
    directory = Path(directory)
    expected = row['diagnostic']['artifact_hashes']
    if set(expected) != {'bank.npz', 'screen.npz', 'selected.npz', 'first-batch.npz'}:
        raise ValueError('missing diagnostic artifacts')
    for name, digest in expected.items():
        if hashlib.sha256((directory/name).read_bytes()).hexdigest() != digest:
            raise ValueError('artifact hash mismatch: ' + name)
    with np.load(directory/'bank.npz', allow_pickle=False) as data:
        before, after, used, indices = (data[k] for k in ('before', 'scrambled', 'used', 'indices'))
        reconstructed, expected_indices = permute_bank(before, row['permutation_seed'])
        if not np.array_equal(indices, expected_indices) or array_hash(reconstructed) != array_hash(after):
            raise ValueError('permutation reconstruction mismatch')
        if not np.array_equal(marginal_bits(before), marginal_bits(used)):
            raise ValueError('initial marginal mismatch')
        expected_used = before if row['method'] == 'intact' else after
        if array_hash(used) != array_hash(expected_used):
            raise ValueError('wrong arm bank')
        metadata = row['diagnostic']['bank']
        for name, value in [('before', before), ('scrambled', after), ('used', used)]:
            if metadata[name+'_sha256'] != array_hash(value):
                raise ValueError('bank metadata hash mismatch')
        if metadata['changed_entries'] != int(np.count_nonzero(before != after)):
            raise ValueError('bank change count mismatch')
    with np.load(directory/'screen.npz', allow_pickle=False) as data:
        candidates, merits = data['candidates'], data['merits']
        if candidates.shape != (1024, before.shape[1]) or merits.shape != (1024,):
            raise ValueError('screen shape mismatch')
        if not np.isfinite(candidates).all() or array_hash(candidates) != row['diagnostic']['screen']['candidates_sha256']:
            raise ValueError('screen identity mismatch')
    with np.load(directory/'selected.npz', allow_pickle=False) as data:
        selected = data['parameters']
        screen_rows = {array_hash(value) for value in candidates}
        if selected.shape != before.shape or any(array_hash(value) not in screen_rows for value in selected):
            raise ValueError('selected population not from screen')
        if array_hash(selected) != row['diagnostic']['selected']['sha256']:
            raise ValueError('selected population hash mismatch')
    with np.load(directory/'first-batch.npz', allow_pickle=False) as data:
        first = data['parameters']
        if array_hash(first) != row['first_evaluation_sha256'] or array_hash(first) != array_hash(candidates[:len(first)]):
            raise ValueError('first evaluated batch not initial screen prefix')
    return {'valid': True, 'artifact_hashes': expected}


def paired_gate(rows, raw_rows):
    if len(rows) != 4 or {(r['topology'], r['method']) for r in rows} != {
            (t, m) for t in protocol.TOPOLOGIES for m in protocol.METHODS}:
        raise ValueError('incomplete diagnostic matrix')
    pairs = []
    for topology in protocol.TOPOLOGIES:
        arms = {row['method']: row for row in rows if row['topology'] == topology}
        originals = {row['method']: row for row in raw_rows if row['topology'] == topology}
        intact, scrambled = originals['intact'], originals['scrambled']
        if (intact['identity'] != scrambled['identity'] or intact['runtime'] != scrambled['runtime']
                or intact['diagnostic']['bank']['before_sha256'] != scrambled['diagnostic']['bank']['before_sha256']
                or intact['diagnostic']['bank']['scrambled_sha256'] != scrambled['diagnostic']['bank']['scrambled_sha256']):
            raise ValueError('paired identity or starting bank drift')
        finite = all(arms[m]['loss'] is not None for m in protocol.METHODS)
        delta = arms['scrambled']['loss'] - arms['intact']['loss'] if finite else None
        pairs.append({'topology': topology, 'intact': arms['intact']['loss'],
                      'scrambled': arms['scrambled']['loss'], 'delta': delta,
                      'mechanism_exercised': all(arms[m]['mechanism_exercised'] for m in protocol.METHODS)})
    complete = all(p['delta'] is not None and p['mechanism_exercised'] for p in pairs)
    mean = statistics.mean(p['delta'] for p in pairs) if complete else None
    positive = complete and all(p['delta'] > 0 for p in pairs) and mean >= 0.02
    return {'pairs': pairs, 'mean_scrambled_minus_intact': mean,
            'joint_structure_gate_pass': positive, 'promotion_authorized': False,
            'interpretation': 'short-prefix diagnostic only; no four-hour or learned-policy conclusion'}
