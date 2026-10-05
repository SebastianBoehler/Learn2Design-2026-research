"""Reconstruct NIGHT-REFINE curves and descriptive mechanism diagnostics offline."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import expit

RAW = Path('run_data/night-refine/retained/raw')
OUT = Path('docs/research/figures/night-profile')
CUTOFFS = (600, 1800, 3599, 3600, 7200, 10800, 12960, 13968, 14400)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def curve_points(rows):
    """Objective-admitted timely rows only; preserve each member's feasibility."""
    times, bests, counts = [], [], []
    best, count = np.inf, 0
    for row in rows:
        if not 0 <= row['seconds'] <= 14400:
            continue
        losses = np.asarray(row['losses'], float)
        feasible = np.asarray(row['feasible'], bool)
        assert losses.shape == feasible.shape
        valid = losses[feasible & np.isfinite(losses)]
        if len(valid):
            best = min(best, float(valid.min()))
        count += len(losses)
        times.append(row['seconds']); bests.append(best); counts.append(count)
    return np.array(times), np.array(bests), np.array(counts)


def value_at(times, values, cutoff):
    idx = np.searchsorted(times, cutoff, side='right') - 1
    return float(values[idx]) if idx >= 0 and np.isfinite(values[idx]) else None


def probe_profile(directory, probe, method):
    op = probe['operator']
    with np.load(directory / op['artifact']['file']) as arrays:
        if method == 'P':
            candidates = [(kind, float(value)) for kind in ('model', 'trial')
                          for value, feasible in zip(arrays[kind+'_loss'], arrays[kind+'_feasible'])
                          if feasible and np.isfinite(value)]
            parent_utility = float(np.max(arrays['parent_utilization']))
        else:
            candidates = [(call['kind'], float(arrays[f'call_{i}_loss']))
                          for i, call in enumerate(op['calls']) if call['admitted']
                          and call['seconds'] <= 14400 and call['feasible'] and call['finite']]
            parent_utility = float(np.max(arrays['call_0_utilization']))
        origin, minimum = min(candidates, key=lambda item: item[1])
        assert np.isclose(min(probe['parent_loss'], minimum), probe['global_best_after'],
                          rtol=1e-10, atol=1e-12)
    steps = op.get('steps', [])
    return dict(scheduled=probe['scheduled'], start=probe['outer_started'],
                finish=probe['outer_finished'], parent=probe['parent_loss'],
                minimum=probe['global_best_after'],
                gain=probe['parent_loss']-probe['global_best_after'],
                best_sample_kind=origin, parent_max_utilization=parent_utility,
                returned=probe['branch_accepted'], reason=op['reason'],
                spent=probe['outer_finished']-probe['outer_started'],
                derivative_compile_seconds=op.get('compile_seconds', 0),
                steps=steps, calls=op.get('calls', []))


def periodic_profile(directory, result):
    """Periodic samples only: improvement-triggered captures are outcome-selected."""
    rows = []
    thresholds = result['independent_refinement']['context']['thresholds']
    powers = result['independent_refinement']['context']['power']
    for record in result['aux_capture']['records']:
        if not record['periodic']:
            continue
        with np.load(directory / record['file']) as arrays:
            seconds = float(arrays['seconds'].item())
            if seconds > 14400:
                continue
            unit = expit(arrays['x'])
            saturated = unit * (1-unit) < .001
            utility = np.concatenate([arrays['power_'+group].reshape(len(unit), -1)
                                      / thresholds[group] for group in ('hard', 'soft', 'detector')], 1)
            rows.append(dict(seconds=seconds, feasible=float(np.mean(arrays['feasible'])),
                             saturation=float(saturated.mean()),
                             power_saturation=float(saturated[:, powers].mean()),
                             near_limit=float(np.mean(np.max(utility, axis=1) >= .9))))
    return dict(samples=len(rows), semantics='periodic eight-row native gradient snapshots',
                saturation_definition='sigmoid derivative u*(1-u) < 0.001',
                early={k: float(np.mean([r[k] for r in rows if r['seconds'] <= 3600]))
                       for k in ('feasible', 'saturation', 'power_saturation', 'near_limit')},
                late={k: float(np.mean([r[k] for r in rows if r['seconds'] >= 10800]))
                      for k in ('feasible', 'saturation', 'power_saturation', 'near_limit')})


def profile_arm(index):
    directory = RAW / f'arm-{index}'
    result = read(directory / 'result.json')
    rows = read(directory / 'curve.json')
    times, bests, counts = curve_points(rows)
    assert bests[-1] == result['loss'], (index, bests[-1], result['loss'])
    assert np.all(np.diff(times) >= 0)
    refinement = result['independent_refinement']
    events = result['correction_age']['events']
    probes = [probe_profile(directory, p, result['method']) for p in refinement['probes']]
    improvements = np.flatnonzero(np.r_[True, np.diff(bests) < 0])
    compressed = np.unique(np.r_[improvements, len(times)-1])
    cutoffs = {str(t): value_at(times, bests, t) for t in CUTOFFS}
    return dict(arm=index, case=result['assignment']['case_id'], method=result['method'],
                source=result['source'], raw_path=str(directory),
                result_sha256=digest(directory/'result.json'), curve_sha256=digest(directory/'curve.json'),
                endpoint=float(bests[-1]), cutoffs=cutoffs,
                improvement_after_2h=cutoffs['7200']-float(bests[-1]),
                improvement_last_hour=cutoffs['10800']-float(bests[-1]),
                time_within_001=float(times[np.flatnonzero(bests <= bests[-1]+.01)[0]]),
                last_improvement=float(times[improvements[-1]]),
                total_evaluations=result['eval_count'], timely_evaluations=int(counts[-1]),
                main_started=result['main_started_seconds'], native_steps=result['correction_age']['global_step'],
                events=events, event_counts=dict(Counter(e['kind'] for e in events)),
                opportunities=refinement['opportunities'], probes=probes,
                spent=refinement['spent_seconds'], cap=refinement['cap_seconds'],
                live_insertions=refinement['live_insertions'],
                host_capture_seconds=result['aux_capture']['host_capture_ns']/1e9,
                gradient_wrapper_seconds=result['aux_capture']['gradient_wrapper_ns']/1e9,
                phase_warm_errors=[line for line in result['phase_log'] if 'warm failed' in line],
                periodic=periodic_profile(directory, result),
                curve=[[float(times[i]), float(bests[i])] for i in compressed])


def paired_diagnostics(arms):
    out = []
    for case in ('C2', 'C3', 'N1', 'N2'):
        matched = {a['method']: a for a in arms if a['case'] == case}
        for method in ('P', 'Q'):
            control, test = matched['S'], matched[method]
            a, b = (read(Path(x['raw_path'])/'curve.json') for x in (control, test))
            first = next(i for i, (x, y) in enumerate(zip(a, b))
                         if x['losses'] != y['losses'] or x['feasible'] != y['feasible'])
            with np.load(Path(control['raw_path'])/'selected-starts.npz') as initial_a, np.load(
                    Path(test['raw_path'])/'selected-starts.npz') as initial_b:
                starts_equal = np.array_equal(initial_a['candidates'], initial_b['candidates'])
            out.append(dict(case=case, method=method,
                            endpoint_delta=test['endpoint']-control['endpoint'],
                            pre_probe_delta=test['cutoffs']['3599']-control['cutoffs']['3599'],
                            first_different_row=first,
                            selected_starts_equal=starts_equal,
                            first_different_seconds=[a[first]['seconds'], b[first]['seconds']],
                            native_step_delta=test['native_steps']-control['native_steps'],
                            total_evaluation_delta=test['total_evaluations']-control['total_evaluations']))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plots', action='store_true')
    args = parser.parse_args()
    arms = [profile_arm(i) for i in range(12)]
    report = dict(campaign='NIGHT-REFINE-001', horizon_seconds=14400,
                  limitations=['one optimizer seed per case', 'C2/C3 outcome-selected stress cases',
                               'N1/N2 fresh but source-power filtered', 'A100 research runtime',
                               'no matched counterfactual continuation or repeat variance'],
                  arms=arms, paired=paired_diagnostics(arms))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'profile.json').write_text(json.dumps(report, indent=2)+'\n')
    dashboard = dict(campaign=report['campaign'], measured_cutoff_hours=[.5, 1, 2, 3, 4],
        lower_is_better=True, interpolation='none; held feasible minima at explicit cutoffs',
        cases=[dict(case=case, cohort='selected stress' if case.startswith('C') else 'filtered fresh',
            methods={a['method']: dict(arm=a['arm'], endpoint=a['endpoint'],
                values=[a['cutoffs'][str(t)] for t in (1800, 3600, 7200, 10800, 14400)],
                probe_seconds=a['spent'], probe_cap_seconds=a['cap'],
                direct_probe_gains=[p['gain'] for p in a['probes']])
                     for a in arms if a['case'] == case}) for case in ('C2', 'C3', 'N1', 'N2')],
        paired=report['paired'], limitations=report['limitations'])
    (OUT/'dashboard-data.json').write_text(json.dumps(dashboard, indent=2)+'\n')
    if args.plots:
        from .night_profile_plots import render
        render(report, OUT)
    print(json.dumps(dict(arms=len(arms), endpoints_recomputed=True, output=str(OUT))))


if __name__ == '__main__':
    main()
