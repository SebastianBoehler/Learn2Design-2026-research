"""Recompute source-specific timing brackets without importing the evaluator."""
import hashlib
import json
from pathlib import Path
import statistics


HERE = Path(__file__).resolve().parent
CANONICAL = Path('/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')


def main():
    output = {
        'scope': 'read-only extraction; no JAX imports, Objective evaluations or remote checks',
        'window_seconds': [6300, 7200],
        'interpretation': 'alternating chunk intervals are descriptive timing brackets, '
                          'not an identified CPU-overhead estimate',
        'rows': [],
    }
    for line in (HERE / 'evidence-rows.jsonl').read_text().splitlines():
        row = json.loads(line)
        if row['method'] != 'rank4':
            continue
        blob = (CANONICAL / row['raw']).read_bytes()
        assert hashlib.sha256(blob).hexdigest() == row['raw_sha256']
        raw = json.loads(blob)
        trace = raw['trace']
        assert 'chunk_size=8' in raw['phase_log']
        assert any(x.startswith('screen: pool=1024 cascade=0 ') for x in raw['phase_log'])
        assert all(len(x['losses']) == len(x['feasible']) == 8 for x in trace)
        assert len(trace) * 8 == row['eval_count']
        live = trace[128:]
        within, between, steps = [], [], []
        for i in range(0, len(live) - 2, 2):
            if 6300 <= live[i]['seconds'] and live[i + 2]['seconds'] <= 7200:
                within.append(live[i + 1]['seconds'] - live[i]['seconds'])
                between.append(live[i + 2]['seconds'] - live[i + 1]['seconds'])
                steps.append(live[i + 2]['seconds'] - live[i]['seconds'])
        w, b, s = map(statistics.median, (within, between, steps))
        output['rows'].append({
            'topology': row['topology'], 'raw': row['raw'],
            'raw_sha256': row['raw_sha256'], 'source': row['source'],
            'screen_entries': 128, 'screen_last_seconds': trace[127]['seconds'],
            'screen_clock_fraction': trace[127]['seconds'] / 14400,
            'complete_accepted_population_steps': len(live) // 2,
            'terminal_accepted_single_chunk': len(live) % 2,
            'window_pairs': len(within),
            'within_step_chunk_gap_median_s': w,
            'between_step_chunk_gap_median_s': b,
            'difference_of_medians_s': b - w,
            'population_step_median_s': s,
            'difference_over_step_fraction': (b - w) / s,
            'window_evals_per_second_approx': 16 / s,
        })
    (HERE / 'systems-metrics.json').write_text(json.dumps(output, indent=2) + '\n')


if __name__ == '__main__':
    main()
