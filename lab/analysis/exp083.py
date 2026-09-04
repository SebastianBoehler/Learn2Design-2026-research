"""Offline comparisons for EXP-083; raw rows remain authoritative."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from .exp083_validation import validate_row


def first_difference(left, right, key):
    for a, b in zip(left, right):
        if a['eval_count'] != b['eval_count']:
            raise ValueError('unaligned evaluation counts')
        if a[key] != b[key]:
            return a['eval_count']
    return None


def summarize(root: Path):
    rows, manifest = [], []
    for path in sorted(root.glob('*.json')):
        if path.name.endswith('.probe.json'):
            continue
        row = json.loads(path.read_text())
        if row.get('experiment') != 'EXP-083' or row.get('status') != 'success':
            continue
        validate_row(row)
        trace = row['trace']
        if not trace or [r['eval_count'] for r in trace] != list(range(1, len(trace) + 1)):
            raise ValueError(f'invalid trace: {path}')
        if row['scored_seconds'] < 300:
            raise ValueError(f'incomplete scored budget: {path}')
        if row['instrumented'] and len(row['observations']) != 32:
            raise ValueError(f'incomplete instrumentation: {path}')
        rows.append(row)
        manifest.append({'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    groups = {}
    for mode in (False, True):
        group = sorted((r for r in rows if r['instrumented'] == mode), key=lambda r: r['repeat'])
        if len({r['repeat'] for r in group}) != len(group):
            raise ValueError('duplicate repeat')
        if not group:
            continue
        identities = {(r['base_hash'], r['fork_state_fingerprint'], r['control_sha256'],
                       r['source_manifest_sha256']) for r in group}
        if len(identities) != 1:
            raise ValueError('scientific identity mismatch')
        count = min(len(r['trace']) for r in group)
        best = []
        for r in group:
            feasible = [x['loss'] for x in r['trace'][:count] if x['feasible'] and math.isfinite(x['loss'])]
            best.append(min(feasible) if feasible else None)
        differences = []
        for r in group[1:]:
            d = {'reference_repeat': group[0]['repeat'], 'repeat': r['repeat'],
                 'loss_eval': first_difference(group[0]['trace'], r['trace'], 'loss')}
            if mode:
                for key in ('params_hash', 'grads_hash'):
                    d[key] = first_difference(group[0]['observations'], r['observations'], key)
            differences.append(d)
        groups['traced' if mode else 'plain'] = {'completed': len(group),
            'common_eval_count': count, 'repeat_ids': [r['repeat'] for r in group],
            'common_count_best_feasible': best, 'first_differences': differences}
    return {'experiment': 'EXP-083', 'complete': len(rows) == 24, 'rows': manifest,
            'groups': groups, 'promotion_authorized': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    print(json.dumps(summarize(parser.parse_args().root), indent=2, allow_nan=False))
