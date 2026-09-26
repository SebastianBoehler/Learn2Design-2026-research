"""Actual public evaluations and retained-state validation for short refinement."""
import hashlib
import numpy as np
from lab.public_reference.screen_audit import retain, array_identity


def checked(obj):
    if obj.budget_exceeded or float(obj.time_elapsed) >= 1800:
        raise ValueError('refinement acquisition exceeds 1800-second mechanics limit')


def flatten(value, prefix='aux'):
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            result.update(flatten(item, prefix+'/'+str(key)))
        return result
    return {prefix: np.asarray(value)}


def evaluate(inner, obj, x, m, v, chunk, directory, row, name, gradient):
    """Retain completed chunks even on a later time/count/schema failure."""
    parts, counts, seconds = [], [], []
    record = dict(name=name, gradient=bool(gradient), expected_evaluations=len(x), complete=False)
    row['method_mechanism']['records'].append(record)
    try:
        spans = [(offset, min(offset+chunk, end))
                 for start in range(0, len(x), 16 if gradient else len(x))
                 for end in [min(start+(16 if gradient else len(x)), len(x))]
                 for offset in range(start, end, chunk)]
        for offset, end in spans:
            checked(obj)
            points = x[offset:end]
            before = int(obj.eval_count)
            if gradient:
                loss, grad, aux = obj.vmap_value_and_grad_aux(points)
            else:
                loss, aux = obj.vmap_value_aux(points)
            arrays = dict(candidates=np.asarray(points), loss=np.asarray(loss), **flatten(aux))
            if gradient:
                arrays.update(gradient=np.asarray(grad), m=np.asarray(m[offset:end]),
                              v=np.asarray(v[offset:end]))
            parts.append(arrays)
            counts.append((before, int(obj.eval_count)))
            seconds.append((float(obj.time_elapsed), float(obj.time_steps[-1])))
            if counts[-1][1]-before != len(points):
                raise ValueError('refinement evaluation is not fully logged')
            flags = np.asarray(aux['is_feasible'], dtype=bool)
            values = np.asarray(loss)
            finite = flags & np.isfinite(values)
            if np.any(finite):
                inner.best_feasible_loss_algo = min(inner.best_feasible_loss_algo, float(values[finite].min()))
        record['complete'] = True
    finally:
        if parts:
            whole = {key: np.concatenate([part[key] for part in parts]) for key in parts[0]}
            whole.update(eval_counts=np.asarray(counts), seconds=np.asarray(seconds))
            record['artifact'] = retain(directory/f'refine-{name}.npz', whole)
            record['evaluations'] = len(whole['loss'])
            record['end_seconds'] = float(obj.time_elapsed)
    checked(obj)
    fingerprint = inner._fp_from_aux(aux_from_flat(whole))
    if fingerprint is None or fingerprint.shape[0] != len(x):
        raise ValueError('refinement physical fingerprints missing')
    return dict(loss=whole['loss'], feasible=whole['aux/is_feasible'].astype(bool),
                penalty=whole['aux/penalty'], fingerprints=fingerprint,
                **({'gradient': whole['gradient']} if gradient else {}))


def aux_from_flat(arrays):
    result = {}
    for key, value in arrays.items():
        if not key.startswith('aux/'):
            continue
        target = result
        parts = key.split('/')[1:]
        for part in parts[:-1]:
            target = target.setdefault(part, {})
        target[parts[-1]] = value
    return result


def load_record(directory, record):
    path = directory/record['file']
    if path.name != record['file'] or hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
        raise ValueError('refinement artifact identity differs')
    with np.load(path, allow_pickle=False) as data:
        arrays = {name: data[name].copy() for name in data.files}
    if set(arrays) != set(record['arrays']) or any(array_identity(v) != record['arrays'][k] for k,v in arrays.items()):
        raise ValueError('refinement array identity differs')
    return arrays


def validate(directory, row, trace=None, pilot=False):
    """Validate exact acquisition counts, state continuity and deterministic admission."""
    from .refine import CANDIDATES, UPDATES, admit, initial
    del trace, pilot  # Horizon/raw-curve coverage belongs to the shared campaign gate.
    mechanism = row['method_mechanism']
    if (mechanism.get('status') != 'complete' or mechanism['completed_rounds'] != 33 or
            mechanism['completed_updates'] != UPDATES or mechanism['acquisition_seconds'] >= 1800 or
            mechanism['gradient_evaluations'] != 4224 or mechanism['value_evaluations'] != 1088):
        raise ValueError('refinement acquisition incomplete or over limit')
    screen = load_record(directory, row['initial_screen'])
    candidates = load_record(directory, row['refinement_candidates'])
    handoff = load_record(directory, row['handoff_state'])
    starts = load_record(directory, row['selected_starts'])
    if screen['candidates'].shape[0] != 1024 or len(mechanism['records']) != 34:
        raise ValueError('refinement screen/round inventory differs')
    native, centers, proposals = initial(screen['candidates'], screen['merits'],
                                          screen['fingerprints'], row['proposal']['seed'])
    np.testing.assert_array_equal(candidates['source_ids'], np.r_[native, np.arange(1024,1088)])
    np.testing.assert_array_equal(candidates['centers'], centers)
    # NumPy's CPU and cluster builds can differ by a few ULP in seeded normal draws.
    np.testing.assert_allclose(candidates['candidates'][64:], proposals,
                               rtol=2e-13, atol=2e-13)
    ids = candidates['source_ids']
    np.testing.assert_array_equal(candidates['candidates'][:64], screen['candidates'][ids[:64]])
    np.testing.assert_array_equal(candidates['origins'], np.repeat([0,1],64))
    np.testing.assert_array_equal(candidates['clocks'], np.arange(CANDIDATES)%2)
    best = np.full(CANDIDATES, np.inf)
    feasible_best, penalized_best = best.copy(), best.copy()
    best_x = candidates['candidates'].copy()
    previous_count, rounds = 1024, []
    for index, record in enumerate(mechanism['records']):
        expected = 64 if index == 0 else CANDIDATES
        if not record['complete'] or record['evaluations'] != expected:
            raise ValueError('refinement partial record')
        data = load_record(directory, record['artifact'])
        counts = data['eval_counts']
        if counts[0,0] != previous_count or np.any(counts[1:,0] != counts[:-1,1]):
            raise ValueError('refinement evaluation count gap')
        if (counts[:,1]-counts[:,0]).sum() != expected or data['seconds'][:,0].max() >= 1800:
            raise ValueError('refinement count/time mismatch')
        previous_count = int(counts[-1,1])
        if index == 0:
            np.testing.assert_array_equal(candidates['candidates'][64:], data['candidates'])
            continue
        rounds.append(data)
        merit = np.where(data['aux/is_feasible'], data['loss'], 1e3+data['aux/penalty'])
        merit = np.where(np.isfinite(merit), merit, np.inf)
        better = merit < best
        best_x[better], best[better] = data['candidates'][better], merit[better]
        feasible_best = np.minimum(feasible_best, np.where(data['aux/is_feasible'] & np.isfinite(data['loss']), data['loss'], np.inf))
        penalized_best = np.minimum(penalized_best, merit)
    if previous_count != 5312 or len(rounds) != 33:
        raise ValueError('refinement actual acquisition count differs')
    np.testing.assert_array_equal(rounds[0]['candidates'], candidates['candidates'])
    np.testing.assert_array_equal(rounds[0]['m'], 0.)
    np.testing.assert_array_equal(rounds[0]['v'], 0.)
    # Native ordered float64 operations may differ by a few ULP across CPU/GPU.
    # Tight state replay verifies restoration without claiming byte-identical cross-platform JAX.
    progress = mechanism['update_progress']
    if len(progress) != UPDATES or any(not 0 <= p < .126 for p in progress):
        raise ValueError('refinement nominal update schedule differs')
    for step, (before, after) in enumerate(zip(rounds, rounds[1:]), 1):
        g = np.where(np.isfinite(before['gradient']), before['gradient'], 0.)
        g *= np.minimum(1., 1./(np.linalg.norm(g,axis=1,keepdims=True)+1e-12))
        m = .9*before['m'] + (1-.9)*g
        v = .99*before['v'] + (1-.99)*g*g
        x = before['candidates'] - (.2*(.1+.9*(1-progress[step-1])))*(m/(1-.9**step))/(np.sqrt(v/(1-.99**step))+1e-8)
        for actual, expected in ((after['m'],m),(after['v'],v),(after['candidates'],x)):
            np.testing.assert_allclose(actual, expected, rtol=2e-12, atol=2e-12)
    final = rounds[-1]
    scores = np.where(np.isfinite(feasible_best), feasible_best, penalized_best)
    keep = admit(scores, np.isfinite(feasible_best), fingerprint(aux_from_flat(final)),
                 candidates['origins'], candidates['clocks'])
    np.testing.assert_array_equal(handoff['scores'], scores)
    np.testing.assert_array_equal(handoff['has_feasible'], np.isfinite(feasible_best))
    np.testing.assert_array_equal(handoff['selected_indices'], keep)
    np.testing.assert_array_equal(handoff['origins'], candidates['origins'][keep])
    for key in ('candidates','m','v'):
        np.testing.assert_array_equal(handoff[key], final[key][keep])
    np.testing.assert_array_equal(handoff['best_x'], best_x[keep])
    np.testing.assert_array_equal(handoff['best_merit'], best[keep])
    np.testing.assert_array_equal(handoff['ages'], UPDATES)
    np.testing.assert_array_equal(handoff['clocks'], np.arange(16)%2)
    np.testing.assert_array_equal(starts['candidates'], handoff['candidates'])
    first = load_record(directory, row['first_continuation'])
    np.testing.assert_array_equal(first['candidates'], handoff['candidates'])
    np.testing.assert_array_equal(first['ages'], UPDATES)
    np.testing.assert_array_equal(first['eval_counts'], [5312, 5328])
    if first['global_step'] != UPDATES:
        raise ValueError('first continuation correction clock differs')
    if handoff['global_step'] != UPDATES or row.get('main_started_seconds', 1800) >= 1800:
        raise ValueError('refinement continuation was not entered')
    return dict(passed=True, acquisition_evaluations=5312, updates=UPDATES,
                restored_slots=16, acquisition_seconds=mechanism['acquisition_seconds'])


def fingerprint(aux):
    blocks = [np.arcsinh(np.asarray(aux['power_values'][key], dtype=float).reshape(len(aux['is_feasible']), -1))
              for key in ('hard', 'soft', 'detector')]
    blocks.append(np.arcsinh(np.asarray(aux['violations'], dtype=float).reshape(len(aux['is_feasible']), -1)))
    return np.concatenate(blocks, axis=1)


def verify(row, directory, pilot=False):
    return validate(directory, row, pilot=pilot)
