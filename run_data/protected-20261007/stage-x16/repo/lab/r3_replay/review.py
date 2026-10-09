"""Collect every 4-hour Round 3 replay into one table and compute paired statistics."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from .seeds import R3_FINALS
from .summarize import diag_row


def records(raw: Path):
    rows = []
    for f in sorted(raw.glob('r3diag-*/tasks/w*/result.json')):
        r = json.loads(f.read_text())
        if not isinstance(r, dict) or r.get('budget_seconds', 0) < 14400:
            continue
        variant = r['variant']
        seed = r.get('seed_offset', 0)
        d = diag_row(r) if 'diagnostics' in r else {}
        at = r.get('at', {})
        rows.append(dict(case=r['case'], method=variant, seed=seed, final=r['best_feasible_loss'],
                         at60=at.get('60'), at120=at.get('120'), at180=at.get('180'),
                         evals=r.get('eval_count'), best_min=(r.get('best_seconds') or 0) / 60,
                         frozen=d.get('frozen'), bands=d.get('bands'), task=f.parent.name))
    return rows


def paired(rows, a, b, seed_avg=True):
    """Per-case a-minus-b on cases where both exist; seeds averaged within case."""
    by = {}
    for r in rows:
        by.setdefault((r['method'], r['case']), []).append(r['final'])
    out = []
    for (m, c), v in by.items():
        if m == a and (b, c) in by:
            out.append((c, float(np.mean(v)) - float(np.mean(by[(b, c)]))))
    return sorted(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('raw', type=Path)
    args = parser.parse_args()
    rows = records(args.raw)
    print(f'{len(rows)} four-hour runs')
    print('case method       seed   @60    @120   @180   final  best@min  frozen | official N  winner')
    for r in sorted(rows, key=lambda r: (r['case'], r['method'], r['seed'])):
        f = lambda v: f'{v:+.3f}' if v is not None else '   -  '
        print(f"{r['case']:4d} {r['method']:12s} {r['seed']:3d} {f(r['at60'])} {f(r['at120'])} {f(r['at180'])} "
              f"{f(r['final'])} {r['best_min']:7.1f}  {r['frozen']} | {R3_FINALS['s_boehler'][r['case'] - 1]:+.3f}"
              f"  {R3_FINALS['judewallis'][r['case'] - 1]:+.3f}")
    print('\nseed repeats (same method, same case, same A100 class):')
    by = {}
    for r in rows:
        by.setdefault((r['method'], r['case']), []).append((r['seed'], r['final']))
    diffs = []
    for (m, c), v in sorted(by.items()):
        if len(v) > 1:
            v = sorted(v)
            diffs.append(v[1][1] - v[0][1])
            print(f'  {m:10s} case {c}: seeds {[round(x[1], 3) for x in v]}  diff {v[1][1] - v[0][1]:+.3f}')
    if diffs:
        print(f'  repeat |diff| mean {np.mean(np.abs(diffs)):.3f}, implied single-run SD ~{np.std(diffs, ddof=1) / np.sqrt(2):.3f}')
    for a, b in (('sqzloose', 'N'), ('loose', 'N'), ('sqzloose', 'loose')):
        p = paired(rows, a, b)
        if p:
            d = np.array([x[1] for x in p])
            print(f'\n{a} - {b} (seeds averaged within case): n={len(d)} mean {d.mean():+.3f} '
                  f'sd {d.std(ddof=1) if len(d) > 1 else 0:.3f} wins {int((d < 0).sum())}/{len(d)}')
            print('   ' + '  '.join(f'c{c}:{v:+.3f}' for c, v in p))
    late = {}
    for r in rows:
        if r['at120'] is not None:
            late.setdefault(r['method'], []).append(r['at120'] - r['final'])
    print('\nmean gain from 120 to 240 min:', {m: round(float(np.mean(v)), 3) for m, v in late.items()})


if __name__ == '__main__':
    main()
