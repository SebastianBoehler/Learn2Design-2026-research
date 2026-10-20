"""Compact export of every post-competition run result on a cluster (Oct 19), for durable storage in git.

Run in the cluster root; writes one JSONL row per result.json under fused/runs, fused2/runs and bench/fastsim3/runs with
the identity, outcome and provenance fields plus best_bounded and the improvement curve (phase logs and histories are
dropped; the full files stay on the cluster).

    python pull_results.py OUT.jsonl
"""
import glob, json, sys

KEEP = ('schema', 'task', 'topology_seed', 'optimizer_seed', 'budget', 'max_evals', 'host', 'job_id', 'cluster', 'optimizer',
        'k_steps', 'commit_rows', 'commit_start', 'chart', 'chart_index', 'lr_final', 'tail_lr_end', 'package_sha256',
        'library', 'band', 'power_margin', 'commit_checks', 'devices', 'core', 'status', 'error', 'best', 'start_best', 'eval_count',
        'evaluations_total', 'evals_per_second', 'wall_seconds', 'best_bounded', 'curve', 'self_check', 'polish',
        'worker_start_utc', 'finished_utc')


def main(out):
    n = 0
    with open(out, 'w') as fh:
        for f in sorted(glob.glob('fused/runs/*/result.json') + glob.glob('fused2/runs/*/result.json')
                        + glob.glob('bench/fastsim3/runs/*/result.json')):
            try:
                r = json.load(open(f))
            except (OSError, ValueError):
                continue
            row = {k: r[k] for k in KEEP if k in r}
            row['path'] = f
            if isinstance(row.get('core'), dict):
                row['core'] = {k: v for k, v in row['core'].items() if k != 'fast_info'}
            fh.write(json.dumps(row) + '\n'); n += 1
    print(out, n)


if __name__ == '__main__':
    main(sys.argv[1])
