"""Measured Round 2/3 figures, with exact versus sampled uncertainty explicit."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from review_20260930_common import OUT, ROOT, at, read

FIGURES = ROOT / 'docs/research/review-20260930/figures'
COLORS = {'N': '#2471a3', 'R': '#c44e52', 'S': '#6b6b6b'}


def export(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    for extension in ('png', 'pdf', 'svg'):
        fig.savefig(FIGURES / f'{name}.{extension}', dpi=180, bbox_inches='tight')
    plt.close(fig)


def round2():
    data = read(OUT / 'round2.json')
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.5), layout='constrained')
    gaps = data['paired_gaps']
    y = np.arange(1, 11)
    for row, case in zip(gaps, y, strict=True):
        values = [row[field] for field in ('winner', 'fifth', 'ours')]
        axes[0].plot([min(values), max(values)], [case, case], color='#b5b5b5', linewidth=1)
    for field, label, color in (('winner', 'Winner', '#c44e52'),
                                ('fifth', 'Fifth place', '#6b6b6b'),
                                ('ours', 's_boehler', '#2471a3')):
        axes[0].plot([row[field] for row in gaps], y, 'o', color=color,
                     label=label, markersize=4)
    axes[0].set(yticks=y, ylabel='Official shared topology / run',
                xlabel='Exact best feasible endpoint loss', title='Same ten cases, three complete policies')
    axes[0].invert_yaxis()
    axes[0].legend(frameon=False)
    selected = data['selected_checkpoint_means']
    for participant, label, color in (('actuwien', 'Winner', '#c44e52'),
            ('ibarapascal', 'Fifth place', '#6b6b6b'), ('s_boehler', 's_boehler', '#2471a3')):
        curve = [r for r in selected if r['participant'] == participant]
        x, yv = [r['minutes'] for r in curve], [r['published_mean'] for r in curve]
        axes[1].plot(x, yv, '--', color=color, alpha=.65, linewidth=1)
        for r in curve:
            axes[1].plot(r['minutes'], r['published_mean'], 'o', color=color,
                         markerfacecolor=color if r['status'] == 'exact' else 'none')
        axes[1].text(244, yv[-1], label, color=color, va='center', fontsize=9)
    axes[1].set(xlim=(0, 310), xticks=(15, 60, 120, 180, 240),
                xlabel='Scored time (minutes)', ylabel='Published mean feasible loss',
                title='Hollow points: sampled upper bounds')
    axes[1].text(.02, .03, 'Dashed joins connect published summaries;\nnot exact optimizer trajectories.',
                 transform=axes[1].transAxes, fontsize=9)
    for ax in axes:
        ax.axvline(0, color='black', linewidth=.6, alpha=.4) if ax is axes[0] else None
        ax.grid(alpha=.15)
    fig.suptitle('Round 2 public release: 600 exact endpoints; intermediate uncertainty retained')
    export(fig, 'round2-gap-and-checkpoints')


def round3_curves():
    data = read(OUT / 'round3.json')
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.2), layout='constrained')
    groups = [('F1', 'initial'), ('F2', 'initial'), ('F3', 'supplement'),
              ('F1', 'repeat'), ('F3', 'repeat')]
    for ax, (case, cohort) in zip(axes.flat, groups, strict=False):
        arms = [a for a in data['arms'] if a['case'] == case and a['cohort'] == cohort]
        for arm in sorted(arms, key=lambda a: a['method']):
            curve = [(900, at(arm['curve'], 900))]
            curve += [(t, value) for t, value in arm['curve'] if t > 900]
            curve.append((14400, arm['endpoint']))
            x, y = np.asarray(curve).T
            ax.step(x/60, y, where='post', color=COLORS[arm['method']],
                    label=f"{arm['method']} {arm['endpoint']:.4f}", linewidth=1.4)
        ax.set(title=f"{case} / {cohort} / seed {arms[0]['optimizer_seed']}",
               xlabel='Scored time (minutes)', ylabel='Best feasible logged loss',
               xlim=(15, 240), xticks=(15, 60, 120, 180, 240))
        ax.legend(frameon=False, fontsize=9)
        ax.grid(alpha=.17)
    ax = axes.flat[-1]
    ax.axis('off')
    ax.text(0, .95, '12 complete science arms\n5 N/R pairs across 3 unique topologies\n',
            va='top', fontsize=12)
    ax.text(0, .67, 'Curves begin at 15 minutes.\nAll timely batch members checked for feasibility.\nDiscovery values are held to the next discovery.\n\nNo S repeat or F3-S measurement.\nAll runs on A100; H100 transfer unverified.\n',
            va='top', fontsize=10, linespacing=1.6)
    fig.suptitle('Independent Round 3 raw reconstruction: early ranking, late progress and seed sensitivity')
    export(fig, 'round3-complete-curves')


def round3_deltas():
    data = read(OUT / 'round3.json')
    times = ('900', '1800', '3600', '7200', '10800', '13800', '14400')
    pairs = data['paired']
    matrix = np.array([[p['prefix_deltas'][t] for t in times] for p in pairs])
    lim = float(np.abs(matrix).max())
    fig, ax = plt.subplots(figsize=(10.2, 4.3), layout='constrained')
    chart = ax.imshow(matrix, vmin=-lim, vmax=lim, cmap='RdBu_r', aspect='auto')
    ax.set(xticks=range(len(times)), xticklabels=[int(t)//60 for t in times],
           yticks=range(len(pairs)), yticklabels=[f"{p['case']} / seed{p['optimizer_seed']}" for p in pairs],
           xlabel='Scored cutoff (minutes)', ylabel='Topology / optimizer seed',
           title='N minus R: negative favors N; each cell is an exact retained prefix')
    for y in range(len(pairs)):
        for x in range(len(times)):
            ax.text(x, y, f'{matrix[y,x]:+.3f}', ha='center', va='center',
                    color='white' if abs(matrix[y,x]) > .55*lim else 'black', fontsize=10)
    fig.colorbar(chart, ax=ax, label='Signed feasible loss difference', shrink=.8)
    export(fig, 'round3-prefix-reversals')


if __name__ == '__main__':
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False})
    round2()
    round3_curves()
    round3_deltas()
    print('Exported3 measured figures in PNG/PDF/SVG:', FIGURES)
