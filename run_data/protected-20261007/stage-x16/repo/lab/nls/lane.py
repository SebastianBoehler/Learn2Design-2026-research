"""Autonomous overnight NLS lane inside one GPU allocation.

Screens two phase splits on Round 3 cases, then promotes the split with the lower
mean screen loss to the longest full arm that still finishes before the cutoff.
Each arm runs in its own subprocess; a failed arm is recorded and the lane goes on.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

OVERHEAD = 20 * 60  # startup, compile, serialization and margin per arm


def run_arm(root, assets, case, split, seconds, timeout_extra=1800):
    out = root / 'arms' / f'c{case}-s{split:g}-{int(seconds)}.json'
    if out.exists():
        return json.loads(out.read_text())
    command = [sys.executable, '-m', 'lab.nls.arm', '--case', str(case), '--split', str(split),
               '--seconds', str(seconds), '--assets', str(assets), '--out', str(out)]
    log = root / 'arms' / f'c{case}-s{split:g}-{int(seconds)}.log'
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with log.open('w') as handle:
            subprocess.run(command, stdout=handle, stderr=subprocess.STDOUT, timeout=seconds + timeout_extra,
                           check=True)
        return json.loads(out.read_text())
    except Exception as error:  # record and continue with the next arm
        return dict(case=case + 1, split=split, error=repr(error))


def fits(cutoff, seconds):
    return time.time() + seconds + OVERHEAD <= cutoff


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--cutoff', type=float, required=True, help='unix seconds')
    parser.add_argument('--cases', default='0,2,4,8')
    parser.add_argument('--splits', default='0.4,0.15')
    parser.add_argument('--screen-seconds', type=float, default=3600)
    parser.add_argument('--promote-case', type=int, default=8)
    parser.add_argument('--promote-seconds', default='14400,10800,7200')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    cases = [int(c) for c in args.cases.split(',')]
    splits = [float(s) for s in args.splits.split(',')]
    summary = dict(started=time.time(), cutoff=args.cutoff, screens=[], promoted=None)
    try:
        for split in splits:
            for case in cases:
                if not fits(args.cutoff, args.screen_seconds):
                    summary['screens'].append(dict(case=case + 1, split=split, skipped='cutoff'))
                    continue
                summary['screens'].append(run_arm(args.root, args.assets, case, split, args.screen_seconds))
                args.out.write_text(json.dumps(summary, indent=1))
        means = {}
        for split in splits:
            vals = [r['best_feasible_loss'] for r in summary['screens']
                    if r.get('split') == split and r.get('best_feasible_loss') is not None]
            if len(vals) == len(cases):
                means[split] = sum(vals) / len(vals)
        summary['screen_means'] = means
        if means:
            best = min(means, key=means.get)
            for seconds in (float(s) for s in args.promote_seconds.split(',')):
                if fits(args.cutoff, seconds):
                    summary['promoted'] = run_arm(args.root, args.assets, args.promote_case, best, seconds)
                    break
            else:
                summary['promoted'] = dict(skipped='cutoff', split=best)
    finally:
        summary['finished'] = time.time()
        args.out.write_text(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
