"""Offline Sunday/fresh endpoint physical diagnostics with provisional status."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import expit

OUT = Path('run_data/review-20260930/physics')


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def curve(path):
    rows = read(path)
    best, last30, points = np.inf, [], []
    for row in rows:
        if not 0 <= row['seconds'] <= 14400:
            continue
        if row['seconds'] >= 12600:
            last30.extend(row['feasible'])
        previous = best
        for loss, feasible in zip(row['losses'], row['feasible'], strict=True):
            if feasible and loss is not None and np.isfinite(loss):
                best = min(best, float(loss))
        if best < previous:
            points.append([row['seconds'], best])
    return dict(loss=best, last30_feasible_fraction=float(np.mean(last30)),
                curve=points, sha256=digest(path))


def endpoint_physics(folder, result, context, loss):
    names = ['+'.join(sorted({p for _, p in pair})) for pair in context['pairs']]
    bounds = np.array(context['bounds'])
    for item in reversed(result['aux_capture']['records']):
        path = folder/item['file']
        with np.load(path) as a:
            matches = np.flatnonzero(a['feasible'] & (a['loss'] == loss))
            if not len(matches):
                continue
            assert digest(path) == item['sha256']
            k = int(matches[0])
            assert float(a['sensitivity_loss'][k]) == loss
            assert float(a['penalty'][k]) == 0
            physical = bounds[0]+expit(a['x'][k])*(bounds[1]-bounds[0])
            powers = physical[np.array(names) == 'power']
            return dict(artifact=str(path), sha256=item['sha256'],
                capture_seconds=float(a['seconds'].item()),
                matched_to_admitted_scored_endpoint_by_exact_loss=True,
                sensitivity_loss=float(a['sensitivity_loss'][k]),
                penalty=float(a['penalty'][k]),
                max_utilization={g: float((a['power_'+g][k]/context['thresholds'][g]).max())
                                 for g in ('hard', 'soft', 'detector')},
                source_powers=powers.tolist(), total_source_watts=float(powers.sum()))
    return dict(endpoint_physical_capture_missing=True)


def main():
    sunday, fresh = [], []
    contexts = {}
    for i in range(8):
        root = 'run_data/sunday-power/replacement-plan' if i in (2, 6) else 'run_data/sunday-power'
        folder = Path(root)/f'retained/raw/arm-{i}'
        result = read(folder/'result.json')
        data = curve(folder/'curve.json')
        assert data['loss'] == result['loss']
        case = result['assignment']['case_id']
        context = result['bounded_intervention']['context']
        contexts[case] = (context, result['assignment']['base_hash'])
        receipt = Path(root)/f'retention-arm-{i}.json'
        status = read(receipt)['status']
        sunday.append(dict(case=case, repeat=result['assignment']['repeat'], arm=i,
            method='A', directory=str(folder), source=result['source'],
            assignment=result['assignment'], retention_status=status,
            provisional=status == 'local_validation_failed_retained',
            result_sha256=digest(folder/'result.json'), endpoint=data,
            operator_seconds=result['bounded_intervention']['spent_seconds'],
            physics=endpoint_physics(folder, result, context, data['loss'])))
    for case in range(4):
        for method in ('S', 'H', 'U', 'F'):
            if method == 'S':
                folder = Path(f'run_data/fresh-panel/failed-raw-20260926/arms/{2*case}')
            elif method == 'H':
                date = '20260927' if case == 1 else '20260926'
                folder = Path(f'run_data/fresh-panel-h/retained-{date}/arms/{2*case+1}')
            else:
                folder = Path(f'run_data/fresh-panel-fu/retained-20260927/arms/{2*case+(method=="F")}')
            provisional = method == 'H' and case == 1
            record = folder/('pre-evaluation.json' if provisional else 'result.json')
            result = read(record)
            data = curve(folder/'curve.json')
            if not provisional:
                assert data['loss'] == result['loss']
            item = dict(case=case, method=method, provisional=provisional,
                assignment=result['assignment'], source=result['source'],
                directory=str(folder), record_sha256=digest(record), endpoint=data)
            if method in ('S', 'H'):
                context, base_hash = contexts[case]
                assert result['identity']['base_hash'] == base_hash
                assert np.array_equal(result['public_bounds'], context['bounds'])
                item['physics'] = endpoint_physics(folder, result, context, data['loss'])
            fresh.append(item)
    report = dict(sunday=sunday, fresh=fresh,
        scope='24 complete measured curves on four reused cases; 3 endpoints provisional',
        limitation='Exact scalar match identifies a captured endpoint; no frequency/noise spectra or unchosen continuations.')
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'sunday-fresh-physical-profile.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(complete_curves=len(sunday)+len(fresh),
        provisional_curves=sum(r['provisional'] for r in sunday+fresh),
        missing_endpoint_capture=[(r['case'],r['method']) for r in sunday+fresh
                                  if r.get('physics',{}).get('endpoint_physical_capture_missing')]),indent=2))


if __name__ == '__main__':
    main()
