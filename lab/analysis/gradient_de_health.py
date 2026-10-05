"""Read-only health and runtime summaries from hash-bound GADE transitions."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from lab.telemetry.optimizer_health import summarize


def profile(directory):
    directory = Path(directory)
    report = json.loads((directory/'summary.json').read_text())
    if report['method'] != 'GADE':
        raise ValueError('GADE evidence required')
    rows = []
    for record in report['transitions']:
        if Path(record['file']).name != record['file']:
            raise ValueError('unsafe transition path')
        path = directory/record['file']
        if hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
            raise ValueError('transition hash differs')
        with np.load(path, allow_pickle=False) as a:
            if 'before_x' not in a:
                continue
            row = summarize(before=a['before_x'], after=a['after_x'], gradient=a['gradient'],
                coordinates='GADE unit physical/log coordinates',
                moments=dict(m=a['before_m'], v=a['before_v']), ages=a['before_age'],
                bounds=np.stack((np.zeros(a['before_x'].shape[1]),np.ones(a['before_x'].shape[1]))),
                clip_norm=1.)
            row.update(file=record['file'], sha256=record['sha256'],
                scored_seconds=record['scored_seconds'], kind=str(a['kind']),
                index=int(a['index']), feasible_fraction=float(np.mean(a['flags'])))
            rows.append(row)
    return dict(method='GADE', source=report['source'], samples=rows,
        runtime={key:report[key] for key in ('gradient_calls','value_batches','gradient_seconds','value_seconds')},
        objective_calls_added=0,
        coverage='retained transitions only; dense early parents, selected later parents, all retained child updates',
        limits='descriptive sample summaries; no kernel timing, causal attribution or validated resume checkpoint')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    print(json.dumps(profile(args.directory), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
