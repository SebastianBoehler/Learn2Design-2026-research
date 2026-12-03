"""Read only HX6 block 1, pair matched recorded feasible curves, and show clock sensitivity."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from statistics import median, mean

from lab.agentkit.basins import null_reference
from lab.agentkit.curves import at
from lab.agentkit.paths import RAW

ARCHIVE = Path('.journal/day-review-20261011/fused2/data/hx6-20261130')


@lru_cache(maxsize=None)
def load_curve(path):
    row = json.loads(path.read_bytes())
    assert row['status'] == 'success'
    return row['topology_seed'], row['optimizer_seed'], row['curve']


def main():
    outcomes = {h: Counter() for h in ('300', '1200')}
    controls = tuple(next(RAW.glob(f'b{i:03d}-*')) for i in (12, 14))
    checks = {}
    for arm in ('A1', 'B1', 'C1'):
        data = json.loads((ARCHIVE / arm / 'scores.json').read_bytes())
        for batch, score in data.items():
            assert score['complete']
            for h in outcomes:
                outcomes[h][score[h]['verdict']] += 1
            first_times, base_times, wall_delta, elapsed_delta = [], [], [], []
            for path in sorted((ARCHIVE / arm / 'lab/raw' / batch).glob('*/result.json')):
                seed, opt, curve = load_curve(path)
                base_curves = []
                for control in controls:
                    bi, bo, bc = load_curve(control / path.parent.name / 'result.json')
                    assert (seed, opt) == (bi, bo)
                    base_curves.append(bc)
                first_times.append(curve[0][0])
                base_times.extend(bc[0][0] for bc in base_curves)
                v = at(curve, 300)
                b = [at(bc, 300) for bc in base_curves]
                if v is not None and all(x is not None for x in b):
                    wall_delta.append(v - mean(b))
                elapsed_delta.append(at(curve, curve[0][0] + 20) - mean(
                    at(bc, bc[0][0] + 20) for bc in base_curves))
            checks[batch] = {'shape': len(first_times), 'first_median': median(first_times),
                             'base_first_median': median(base_times), 'n_300': len(wall_delta),
                             'wall_300': mean(wall_delta) if wall_delta else None,
                             'since_first_20': mean(elapsed_delta), 'verdict_300': score['300']['verdict']}
    null = null_reference('share', compute=False)['split']
    print(json.dumps({'verdicts': outcomes, 'batches': checks, 'hx5_route_null': null}, indent=2))


if __name__ == '__main__':
    main()
