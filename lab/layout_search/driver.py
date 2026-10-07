"""Run an entire frozen lane inside one allocation; validate before successors."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber


def validate_arm(directory, seconds, qualification=False):
    row = json.loads((directory / 'result.json').read_text())
    if row['budget_seconds'] != seconds or row['elapsed_seconds'] < seconds:
        raise ValueError('incomplete horizon')
    with np.load(directory / 'evaluations.npz') as raw:
        losses, feasible, times = raw['losses'], raw['feasible'], raw['times']
        mask = feasible & np.isfinite(losses) & (times[:, None] <= seconds)
        best = float(losses[mask].min()) if mask.any() else None
    if best != row['best_feasible_loss']:
        raise ValueError('logged endpoint and algorithm endpoint differ')
    if best is not None and not (directory / 'best.json').is_file():
        raise ValueError('missing physical best design')
    if not qualification and best is None:
        raise ValueError('full science arm found no feasible design')
    if row['eval_count'] <= 0:
        raise ValueError('no evaluations')
    if qualification and row['invalid_gradients'] > 0.8 * row['eval_count']:
        raise ValueError('qualification has mostly unusable gradients')
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--plan', type=Path, required=True)
    p.add_argument('--method', required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    plan = json.loads(a.plan.read_text())
    repo = a.plan.parent / 'repo'
    for name, sha in plan['files'].items():
        if hashlib.sha256((repo / name).read_bytes()).hexdigest() != sha:
            raise ValueError('frozen source mismatch: ' + name)
    if os.environ['LAYOUT_SOURCE_SHA256'] != plan['source_sha256']:
        raise ValueError('allocation source identity differs')
    results = []
    stages = [('qualification', 0, 150)] + plan['stages']
    for label, case, seconds in stages:
        # Never silently truncate a full arm to fit the absolute lunchtime deadline.
        if time.time() + seconds + 1500 > plan['cutoff_unix']:
            write_json_durable_no_clobber(a.out, dict(status='cutoff', completed=results))
            return
        directory = a.out.parent / 'arms' / label
        directory.mkdir(parents=True, exist_ok=False)
        command = [sys.executable, '-m', 'lab.layout_search.worker', '--method', a.method,
                   '--case', str(case), '--seconds', str(seconds), '--out', str(directory / 'result.json')]
        with (directory / 'stdout.log').open('w') as stdout, (directory / 'stderr.log').open('w') as stderr:
            subprocess.run(command, check=True, stdout=stdout, stderr=stderr, timeout=seconds + 1500)
        row = validate_arm(directory, seconds, qualification=label == 'qualification')
        write_json_durable_no_clobber(directory / 'validated.json', dict(
            status='validated', endpoint=row['best_feasible_loss'], completed_unix=time.time()))
        results.append(dict(stage=label, case=case + 1, endpoint=row['best_feasible_loss']))
    write_json_durable_no_clobber(a.out, dict(status='completed', completed=results))


if __name__ == '__main__':
    main()
