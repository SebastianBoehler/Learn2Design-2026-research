"""Summarize retrieved Round 3 replay results against published competitor values."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from .seeds import R3_CHECKPOINTS, R3_FINALS

BANDS = ((20, 60), (60, 200), (200, 1000), (1000, 5000))
FREQS = np.logspace(np.log10(20), np.log10(5000), 50)


def diag_row(r):
    d = r.get('diagnostics') or {}
    bp = d.get('by_property', {})
    frozen = [v['frozen_z'] for v in bp.values() if v.get('frozen_z') is not None]
    n = [v['n'] for v in bp.values() if v.get('frozen_z') is not None]
    bound = sum((v['at_lower'] + v['at_upper']) * v['n'] for v in bp.values()) / max(1, sum(v['n'] for v in bp.values()))
    sq = d.get('squeeze', {})
    ps = [x for x in d.get('power_scale', []) if x['feasible']]
    best_ps = min(ps, key=lambda x: x['loss']) if ps else None
    ratio = d.get('log10_ratio_by_frequency')
    bands = None
    if ratio and len(ratio) == 50:
        ratio = np.asarray(ratio)
        bands = [round(float(ratio[(FREQS >= lo) & (FREQS <= hi)].mean()), 3) for lo, hi in BANDS]
    return dict(
        loss=d.get('loss'),
        frozen=None if not n else round(float(np.dot(frozen, n) / sum(n)), 3),
        at_bounds=round(float(bound), 3),
        squeeze_gain=None if d.get('loss') is None or sq.get('greedy') is None else round(sq['greedy'] - d['loss'], 4),
        power_best=None if best_ps is None else (best_ps['scale'], round(best_ps['loss'] - d['loss'], 4)),
        db=[round(x['db0'], 2) for x in sq.get('rows', [])],
        bands=bands)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('results', type=Path)
    args = parser.parse_args()
    rows = []
    for f in sorted(args.results.glob('w[0-9]-*/result.json')):
        r = json.loads(f.read_text())
        c = r['case'] - 1
        rows.append((c, r['variant'], r, diag_row(r)))
    print('case variant    evals  A100@15 A100@30 | H100 N@30 win@30 win@240 | frozen bounds sqz_gain power bands db')
    for c, v, r, d in sorted(rows, key=lambda x: (x[0], x[1])):
        at = r.get('at', {})
        a15 = at.get('15') if at.get('15') is not None else np.nan
        print(f"{c + 1:4d} {v:9s} {r['eval_count']:6d}  {a15:+.3f}  {r['best_feasible_loss']:+.3f} | "
              f"{R3_CHECKPOINTS['s_boehler'][30][c]:+.3f}  {R3_CHECKPOINTS['judewallis'][30][c]:+.3f}  "
              f"{R3_FINALS['judewallis'][c]:+.3f} | {d['frozen']} {d['at_bounds']} {d['squeeze_gain']} "
              f"{d['power_best']} {d['bands']} {d['db']}")
    full = [(c, v, r) for c, v, r, _ in rows if r.get('budget_seconds', 0) >= 14400]
    if full:
        print('\n4-hour runs   @60    @120   @240(final) | official N final  winner final | N(A100) same case')
        a100_n = {c: r['best_feasible_loss'] for c, v, r in full if v == 'N'}
        for c, v, r in sorted(full, key=lambda x: (x[0], x[1])):
            at = r.get('at', {})
            f = lambda k: at.get(k) if at.get(k) is not None else np.nan
            print(f"{c + 1:4d} {v:9s} {f('60'):+.3f} {f('120'):+.3f} {r['best_feasible_loss']:+.3f} | "
                  f"{R3_FINALS['s_boehler'][c]:+.3f}  {R3_FINALS['judewallis'][c]:+.3f} | "
                  f"{a100_n.get(c, np.nan):+.3f}")
    for f in sorted(args.results.glob('p1-*/result.json')):
        for r in json.loads(f.read_text()):
            print(f"polish case {r['case']} from {r['start_variant']:8s} {r['method']:6s} start {r['start_loss']:+.3f} "
                  f"best {r['best']:+.3f} delta {r['delta']:+.3f} calls {r['calls']}")


if __name__ == '__main__':
    main()
