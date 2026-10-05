"""Offline physical/coordinate diagnostics; never evaluates an Objective."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.special import expit

RAW = Path('run_data/night-refine/retained/raw')
OUT = Path('run_data/review-20260930/physics')
GROUPS = ('hard', 'soft', 'detector')


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def properties(context):
    names = [sorted({p for _, p in pair}) for pair in context['pairs']]
    return ['+'.join(p) for p in names]


def endpoint(directory, result):
    best = np.inf
    count = feasible_count = 0
    curve = []
    for row in read(directory/'curve.json'):
        if not 0 <= row['seconds'] <= 14400:
            continue
        loss, feasible = np.asarray(row['losses']), np.asarray(row['feasible'], bool)
        valid = loss[feasible & np.isfinite(loss)]
        previous = best
        if len(valid):
            best = min(best, float(valid.min()))
        count += len(loss)
        feasible_count += int(feasible.sum())
        if best < previous:
            curve.append([row['seconds'], best])
    assert best == result['loss'], (directory, best, result['loss'])
    return dict(loss=best, counted=count, feasible_fraction=feasible_count/count,
                curve=curve, curve_sha256=digest(directory/'curve.json'))


def captures(directory, result, names):
    observations = []
    for item in result['aux_capture']['records']:
        if not item['periodic']:
            continue
        assert digest(directory/item['file']) == item['sha256']
        with np.load(directory/item['file']) as a:
            seconds = float(a['seconds'].item())
            if seconds > 14400:
                continue
            u = expit(a['x'])
            utility = {g: (a['power_'+g]/result['independent_refinement']['context']
                           ['thresholds'][g]).reshape(len(u), -1) for g in GROUPS}
            row = dict(seconds=seconds, feasible=float(a['feasible'].mean()),
                       max_utility={g: utility[g].max(axis=1).tolist() for g in GROUPS})
            row['properties'] = {}
            for prop in sorted(set(names)):
                subset = u[:, np.array(names) == prop]
                row['properties'][prop] = dict(low=float((subset < .001).mean()),
                    high=float((subset > .999).mean()),
                    median=float(np.median(subset)))
            observations.append(row)
    late = [r for r in observations if r['seconds'] >= 10800]
    return dict(n_periodic=len(observations), n_late=len(late),
        semantics='periodic eight-chain native snapshots; descriptive, not endpoint labels',
        late_properties={p: {key: float(np.mean([r['properties'][p][key] for r in late]))
                            for key in ('low', 'high', 'median')} for p in set(names)},
        late_feasible=float(np.mean([r['feasible'] for r in late])))


def archive(directory, result, names):
    with np.load(directory/'refinement-global-archive.npz') as a:
        loss = float(a['loss'].item())
        seconds = float(a['seconds'].item())
        u = expit(a['x']).reshape(-1)
        bounds = np.asarray(result['independent_refinement']['context']['bounds'])
        physical = bounds[0] + u*(bounds[1]-bounds[0])
        capture = result['aux_capture']['records'][0]
        with np.load(directory/capture['file']) as first:
            lengths = [first['power_'+g][0].size for g in GROUPS]
        cuts = np.r_[0, np.cumsum(lengths)]
        utility = a['utilization'].reshape(-1)
        assert len(utility) == cuts[-1]
        return dict(loss=loss, seconds=seconds,
            equals_scored_endpoint=loss == result['loss'],
            max_utility={g: float(utility[cuts[i]:cuts[i+1]].max())
                         for i, g in enumerate(GROUPS)},
            n_near_constraints=int((utility >= .99).sum()),
            source_powers=physical[np.array(names) == 'power'].tolist(),
            properties={p: dict(n=int((np.array(names)==p).sum()),
                low=float((u[np.array(names)==p] < .001).mean()),
                high=float((u[np.array(names)==p] > .999).mean())) for p in set(names)},
            artifact=str(directory/'refinement-global-archive.npz'),
            sha256=digest(directory/'refinement-global-archive.npz'))


def coupled(directory, result, names):
    rows = []
    bounds = np.asarray(result['independent_refinement']['context']['bounds'])
    for episode, probe in enumerate(result['independent_refinement']['probes']):
        op = probe['operator']
        path = directory/op['artifact']['file']
        assert digest(path) == op['artifact']['sha256']
        with np.load(path) as a:
            for iteration, step in enumerate(op['steps']):
                base, trial, active = step['base'], step['trial'], np.array(step['active'])
                if trial is None:
                    continue
                base_x, trial_x = a[f'call_{base}_x'], a[f'call_{trial}_x']
                utility = a[f'call_{trial}_utilization']
                derivative, delta = a[f'step_{iteration}_derivative'], a[f'step_{iteration}_delta']
                gain = float(a[f'call_{base}_sensitivity']-a[f'call_{trial}_sensitivity'])
                predicted_gain = float(-derivative[0] @ delta)
                assert gain == step['actual_gain']
                assert np.isclose(predicted_gain, step['predicted_gain'], rtol=1e-12, atol=1e-14)
                assert np.isclose(gain/predicted_gain, step['ratio'], rtol=1e-12, atol=1e-14)
                assert np.allclose(trial_x-base_x, delta, rtol=0, atol=1e-14)
                points = a[f'step_{iteration}_difference_points']
                minus, plus = step['differences']
                observed = np.r_[a[f'call_{plus}_sensitivity'],
                    a[f'call_{plus}_utilization'][active]] - np.r_[
                    a[f'call_{minus}_sensitivity'], a[f'call_{minus}_utilization'][active]]
                predicted_difference = derivative @ (points[1]-points[0])
                verified = bool(np.isfinite(observed).all() and
                    np.isfinite(predicted_difference).all() and
                    np.allclose(observed, predicted_difference, rtol=.05, atol=1e-8))
                assert verified == step['derivative_sanity']
                predicted = a[f'call_{base}_utilization'][active] + derivative[1:]@delta
                inactive = np.setdiff1d(np.arange(len(utility)), active)
                physical = (expit(trial_x)-expit(base_x))*(bounds[1]-bounds[0])
                row = dict(case=result['assignment']['case_id'], episode=episode,
                    iteration=iteration, radius=step['radius'], actual_gain=gain,
                    predicted_gain=predicted_gain, ratio=gain/predicted_gain,
                    feasible=step['actual_feasible'], accepted=step['accepted'],
                    derivative_sanity=verified,
                    linf_logit=float(abs(delta).max()), l2_logit=float(np.linalg.norm(delta)),
                    n_at_radius=int((abs(delta) >= .99*step['radius']).sum()),
                    n_parameters=len(delta), predicted_active_max=float(predicted.max()),
                    actual_active_max=float(utility[active].max()),
                    actual_inactive_max=float(utility[inactive].max()),
                    violated_active=int((utility[active] > 1).sum()),
                    violated_inactive=int((utility[inactive] > 1).sum()),
                    max_absolute_physical_delta={p: float(abs(physical[np.array(names)==p]).max())
                                                 for p in set(names)},
                    artifact=str(path), sha256=op['artifact']['sha256'])
                rows.append(row)
    return rows


def summarize(arms, q):
    by_radius = {}
    for radius in sorted({r['radius'] for r in q}, reverse=True):
        rows = [r for r in q if r['radius'] == radius]
        by_radius[str(radius)] = dict(n=len(rows), accepted=sum(r['accepted'] for r in rows),
            feasible=sum(r['feasible'] for r in rows),
            median_ratio=float(np.median([r['ratio'] for r in rows])),
            median_l2_logit=float(np.median([r['l2_logit'] for r in rows])),
            median_coordinates_at_radius=float(np.median([r['n_at_radius'] for r in rows])),
            median_tuning_degrees=float(np.median([r['max_absolute_physical_delta']['tuning'] for r in rows])),
            median_length_metres=float(np.median([r['max_absolute_physical_delta']['length'] for r in rows])))
    invalid = [r for r in q if not r['feasible']]
    return dict(q_by_radius=by_radius, q_invalid_trials=len(invalid),
        q_invalid_active_only=sum(r['violated_active'] > 0 and not r['violated_inactive'] for r in invalid),
        q_invalid_inactive_only=sum(r['violated_inactive'] > 0 and not r['violated_active'] for r in invalid),
        q_invalid_both=sum(r['violated_active'] > 0 and r['violated_inactive'] > 0 for r in invalid),
        archive_endpoint_mismatches=[a['arm'] for a in arms if not a['archive']['equals_scored_endpoint']])


def main():
    arms, q = [], []
    for i in range(12):
        directory = RAW/f'arm-{i}'
        result = read(directory/'result.json')
        names = properties(result['independent_refinement']['context'])
        arms.append(dict(arm=i, case=result['assignment']['case_id'], method=result['method'],
            assignment=result['assignment'], source=result['source'],
            result_sha256=digest(directory/'result.json'),
            endpoint=endpoint(directory, result), archive=archive(directory, result, names),
            captures=captures(directory, result, names)))
        if result['method'] == 'Q':
            q.extend(coupled(directory, result, names))
    report = dict(campaign='NIGHT-REFINE-001', arms=arms, q_steps=q,
        summary=summarize(arms, q), limitations=['no new evaluations',
            'four cases; one optimizer seed each; stress and filtered fresh',
            'periodic samples are not uniform time samples or entire populations',
            'radius rows are conditional sequential decisions, not randomized comparisons'])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'night-physical-profile.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report['summary'], indent=2))


if __name__ == '__main__':
    main()
