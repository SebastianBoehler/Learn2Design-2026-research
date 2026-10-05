"""Recompute and plot the September 27 public panel from immutable local raw.

Run from the checkout with: .venv/bin/python -m lab.analysis.fresh_panel_review
No evaluator calls, network access, or writes to raw campaign directories.
"""
import hashlib
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STEM = '2026-09-27-fresh-panel-review'
BUDGET = 14_400
METHODS = ('S', 'H', 'U', 'F')
COLORS = dict(S='#252525', H='#009E73', U='#0072B2', F='#D55E00')
CONTROLS = ROOT / 'lab/fresh_panel_fu/controls.json'


def read(path):
    return json.loads(path.read_text())


def provenance(path):
    return dict(path=str(path.relative_to(ROOT)),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def directory(method, lane):
    if method == 'S':
        return ROOT / 'run_data/fresh-panel/failed-raw-20260926/arms' / str(2*lane)
    if method == 'H':
        date = '20260927' if lane == 1 else '20260926'
        return ROOT / f'run_data/fresh-panel-h/retained-{date}/arms' / str(2*lane+1)
    return ROOT / 'run_data/fresh-panel-fu/retained-20260927/arms' / str(2*lane+(method == 'F'))


def feasible_curve(path):
    rows = read(path)
    times, values, best, previous = [], [], math.inf, -math.inf
    for row in rows:
        seconds = float(row['seconds'])
        if not math.isfinite(seconds) or seconds < 0 or seconds < previous:
            raise ValueError(f'invalid curve clock: {path}')
        previous = seconds
        if len(row['losses']) != len(row['feasible']):
            raise ValueError(f'mismatched loss/feasibility: {path}')
        if seconds > BUDGET:
            continue
        losses = [float(v) for v, flag in zip(row['losses'], row['feasible'])
                  if flag and v is not None and math.isfinite(float(v))]
        current = min(losses, default=math.inf)
        if current < best:
            best = current
            times.append(seconds)
            values.append(best)
    if not values:
        raise ValueError(f'no admissible feasible sample: {path}')
    last = max(row['seconds'] for row in rows if row['seconds'] <= BUDGET)
    best_time = times[-1]
    if last > times[-1]:
        times.append(last)
        values.append(best)
    return np.array(times), np.array(values), rows[-1]['seconds'], best_time


def load_panel():
    curves, cases = {}, []
    controls = read(CONTROLS)['controls']
    for lane in range(4):
        for method in METHODS:
            folder = directory(method, lane)
            provisional = method == 'H' and lane == 1
            result = folder / ('pre-evaluation.json' if provisional else 'result.json')
            record = read(result)
            t, y, last, best_time = feasible_curve(folder / 'curve.json')
            if not provisional and not math.isclose(y[-1], record['loss'], abs_tol=1e-12):
                raise ValueError(f'endpoint differs: {result}')
            sources = [provenance(result), provenance(folder / 'curve.json')]
            if method in ('U', 'F'):
                index = 2*lane+(method == 'F')
                receipt = ROOT / f'run_data/fresh-panel-fu/retention-arm-{index}.json'
                hashes = read(receipt)['files']
                for source in sources:
                    if hashes[Path(source['path']).name] != source['sha256']:
                        raise ValueError(f'retention hash differs: {source["path"]}')
                sources.append(provenance(receipt))
            if method == 'S' and sources[0]['sha256'] != controls[str(2*lane)]['result_sha256']:
                raise ValueError(f'S control hash differs: lane {lane}')
            curves[lane, method] = (t, y)
            cutoffs = {str(hour): float(y[np.searchsorted(t, hour*3600, side='right')-1])
                       for hour in (1, 2, 3, 4)}
            cases.append(dict(lane=lane, method=method, provisional=provisional,
                evidence=('provisional curve; finalization failed' if provisional else
                          'complete independently audited control' if method == 'S' else
                          'validated complete arm'), loss=float(y[-1]),
                delta_vs_s=float(y[-1]-controls[str(2*lane)]['loss']),
                topology_seed=record['assignment']['topology_seed'],
                optimizer_seed=record['assignment']['optimizer_seed'],
                proposal_seed=record['assignment']['proposal_seed'],
                base_hash=record['identity']['base_hash'], source_sha256=record['source'],
                allocation_job_id=record['allocation']['job_id'],
                last_curve_seconds=last, last_admissible_seconds=float(t[-1]),
                time_to_best_seconds=best_time, scored_seconds=record.get('scored_seconds'),
                hourly_best_feasible_loss=cutoffs, sources=sources))
    return curves, cases


def summarize(cases):
    stats = {}
    for method in METHODS:
        rows = [row for row in cases if row['method'] == method]
        delta = np.array([row['delta_vs_s'] for row in rows])
        stats[method] = dict(provisional=method == 'H', case_count=4,
            mean_loss=float(np.mean([row['loss'] for row in rows])),
            mean_delta_vs_s=float(delta.mean()), worst_harm=float(delta.max()),
            wins=int((delta < 0).sum()), paired_delta_sample_sd=float(delta.std(ddof=1)),
            leave_one_lane_out_mean_delta=((delta.sum()-delta)/3).tolist())
    valid_h = [row for row in cases if row['method'] == 'H' and not row['provisional']]
    return dict(methods=stats, validated_h_subset=dict(case_count=3,
        lanes=[row['lane'] for row in valid_h],
        mean_delta_vs_s=float(np.mean([row['delta_vs_s'] for row in valid_h])),
        scope='Descriptive complete-case subset; not the four-case estimand.'))


def plot(curves, cases, aggregate):
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
        'axes.spines.top': False, 'axes.spines.right': False,
        'pdf.fonttype': 42, 'ps.fonttype': 42})
    fig, axes = plt.subplots(3, 2, figsize=(12, 10.5),
                            gridspec_kw={'height_ratios': [1, 1, .95]})
    fig.subplots_adjust(top=.845, bottom=.16, left=.075, right=.97,
                        hspace=.49, wspace=.24)
    fig.suptitle('Four-hour public panel: S, H, U and F', x=.075, ha='left',
                 y=.975, fontsize=19, weight='bold')
    fig.text(.075, .942, 'Four inspected 3×3 cases · A100 · lower feasible loss is better', color='#555555')
    legend = [Line2D([], [], color=COLORS[m], lw=2, label=f'{m}: '+dict(
        S='submitted policy', H='power redistribution', U='fixed proposals', F='faithful donor')[m])
              for m in METHODS]
    legend.append(Line2D([], [], color='#555555', ls='--', label='Provisional H, lane 1'))
    fig.legend(handles=legend, loc='upper left', bbox_to_anchor=(.067, .93),
               ncol=3, frameon=False, fontsize=9)
    for lane, ax in enumerate(axes[:2].flat):
        for method in METHODS:
            t, y = curves[lane, method]
            ax.step(t/3600, y, where='post', color=COLORS[method], lw=1.65,
                    ls='--' if method == 'H' and lane == 1 else '-')
        ax.set(xlim=(.25, 4.025), ylim=(-.20, .58), xticks=[.25, 1, 2, 3, 4],
               xticklabels=['15m', '1h', '2h', '3h', '4h'], ylabel='Best feasible loss',
               title=f'Lane {lane}' + ('  ·  H provisional' if lane == 1 else ''))
        ax.grid(axis='y', color='#E5E5E5', lw=.6)
        ax.axhline(0, color='#BBBBBB', lw=.65)
    ax = axes[2, 0]
    for offset, method in zip((-.17, 0, .17), ('H', 'U', 'F')):
        for row in (row for row in cases if row['method'] == method):
            ax.scatter(row['lane']+offset, row['delta_vs_s'], s=52,
                       edgecolor=COLORS[method], linewidth=1.7,
                       facecolor='white' if row['provisional'] else COLORS[method], zorder=3)
    ax.axhline(0, color='#333333', lw=1)
    ax.set(title='Endpoint difference from matched S', xticks=range(4),
           xticklabels=[f'Lane {i}' for i in range(4)], ylabel='Challenger − S',
           ylim=(-.39, .30), xlim=(-.45, 3.45))
    ax.grid(axis='y', color='#E5E5E5', lw=.6)
    ax = axes[2, 1]
    stats = aggregate['methods']
    for index, method in enumerate(METHODS):
        value = stats[method]['mean_loss']
        ax.scatter(value, index, s=65, edgecolor=COLORS[method], linewidth=1.8,
                   facecolor='white' if method == 'H' else COLORS[method], zorder=3)
        delta = stats[method]['mean_delta_vs_s']
        label = f'{value:.6f}' + (f'  ({delta:+.6f} vs S)' if method != 'S' else '')
        ax.text(value+.007, index, label, va='center', fontsize=9)
    ax.axvline(stats['S']['mean_loss'], color=COLORS['S'], lw=.8, ls=':')
    ax.set(title='Equal-case means at the four-hour cutoff', xlabel='Mean best feasible loss',
           xlim=(.12, .41), ylim=(3.55, -.55), yticks=range(4),
           yticklabels=['S', 'H provisional', 'U', 'F'])
    ax.grid(axis='x', color='#E5E5E5', lw=.6)
    fig.text(.075, .037,
        'Curve view: minute 15 onward, loss −.20 to .58; every admissible logged sample is used in the scores.\n'
        'H lane 1 reached 14,399.901 s but failed finalization: its curve and four-case aggregate are provisional.\n'
        'Retained S controls passed an independent raw audit after their historical post-run validator failed.',
        fontsize=9, color='#555555', linespacing=1.5)
    target = ROOT / 'docs/research/figures'
    target.mkdir(parents=True, exist_ok=True)
    for suffix in ('png', 'pdf'):
        fig.savefig(target / f'{STEM}.{suffix}', dpi=220, facecolor='white')
    plt.close(fig)


def main():
    curves, cases = load_panel()
    aggregate = summarize(cases)
    output = dict(schema='learn2design.fresh-panel-review.v1', date='2026-09-27',
        command='.venv/bin/python -m lab.analysis.fresh_panel_review',
        script=provenance(Path(__file__).resolve()), controls=provenance(CONTROLS),
        score_definition='Minimum finite physically feasible logged loss with 0 <= seconds <= 14400.',
        budget_seconds=BUDGET, scope='Adaptive public A100 panel; not an official hidden score.',
        h_warning='Lane 1 and every four-case H aggregate are provisional; final result was not written.',
        s_warning='Complete S curves independently audited after post-run validator failure.',
        cases=cases, aggregate=aggregate)
    target = ROOT / f'docs/research/evidence/{STEM}.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(output, indent=2, allow_nan=False)+'\n')
    plot(curves, cases, aggregate)
    print(json.dumps(aggregate, indent=2))


if __name__ == '__main__':
    main()
