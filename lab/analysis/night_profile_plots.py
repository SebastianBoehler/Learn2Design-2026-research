"""Measured NIGHT-REFINE graphics; no interpolated or simulated trajectories."""
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

COLORS = {'S': '#243746', 'P': '#007D91', 'Q': '#BD5F17'}
STYLES = {'S': '-', 'P': '--', 'Q': ':'}
CASES = ('C2', 'C3', 'N1', 'N2')


def save(fig, output, name):
    for suffix in ('png', 'pdf', 'svg'):
        fig.savefig(output / f'{name}.{suffix}', dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def curves(report, output):
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8), sharex=True, sharey=True)
    for case, ax in zip(CASES, axes.flat):
        inset = ax.inset_axes([.65, .79, .32, .17])
        for arm in (a for a in report['arms'] if a['case'] == case):
            method = arm['method']
            xy = np.array(arm['curve'])
            ax.step(xy[:, 0]/3600, xy[:, 1], where='post', color=COLORS[method],
                    linestyle=STYLES[method], lw=2, label=method)
            initial = xy[:, 0] <= 600
            initial_xy = np.vstack([xy[initial], [600, xy[initial, 1][-1]]])
            inset.step(initial_xy[:, 0]/60, initial_xy[:, 1], where='post',
                       color=COLORS[method], linestyle=STYLES[method], lw=1)
            for probe in arm['probes']:
                ax.plot(probe['finish']/3600, probe['minimum'], 'v', ms=4, color=COLORS[method])
        inset.set(xlim=(0, 10), title='First 10 min')
        inset.set_ylim(bottom=0)
        inset.tick_params(labelsize=7)
        inset.title.set_size(8)
        ax.axhline(0, color='#ADB5BD', lw=.7)
        for t in (2, 3.2):
            ax.axvline(t, color='#D0D5DA', lw=.7, zorder=0)
        ax.set(title=f'{case} · {"selected stress" if case.startswith("C") else "filtered fresh"}',
               xlim=(0, 4), ylim=(-.085, .65), xticks=[0, 1, 2, 3, 4])
        ax.grid(axis='y', color='#E5E9EC', lw=.6)
    axes[0, 0].legend(loc='lower left', ncol=3, frameon=False)
    for ax in axes[:, 0]:
        ax.set_ylabel('Best feasible loss ↓')
    for ax in axes[-1]:
        ax.set_xlabel('Scored time (hours)')
    fig.suptitle('Four hours change the answer', fontsize=19, x=.07, ha='left', weight='bold')
    fig.text(.07, .025, 'Measured Objective minima; main panels zoom to loss ≤ 0.65. Insets retain the complete initial 10 minutes.\n'
             'Triangles: independent probe finishes. Gray lines: native selections at 2 h and 3.2 h. One optimizer seed per case.',
             fontsize=9, color='#48535D')
    fig.subplots_adjust(left=.08, right=.98, top=.91, bottom=.14, hspace=.23, wspace=.13)
    save(fig, output, 'curves')


def endpoints(report, output):
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.3), gridspec_kw={'width_ratios': [1, 1.2]})
    for i, case in enumerate(CASES):
        arms = [a for a in report['arms'] if a['case'] == case]
        values = [a['endpoint'] for a in arms]
        axes[0].plot([min(values), max(values)], [i, i], color='#C1C9CF', lw=2)
        for a in arms:
            axes[0].scatter(a['endpoint'], i, color=COLORS[a['method']], s=55,
                            marker={'S': 'o', 'P': 's', 'Q': '^'}[a['method']],
                            label=a['method'] if case == 'C2' else None)
    axes[0].set(yticks=range(4), yticklabels=CASES, xlabel='Four-hour feasible endpoint ↓', title='Actual endpoints')
    axes[0].invert_yaxis()
    axes[0].legend(frameon=False, ncol=3)
    labels = [*CASES, 'Equal-case mean']
    for method, offset, marker in (('P', -.1, 's'), ('Q', .1, '^')):
        pairs = [next(p for p in report['paired'] if p['case'] == case and p['method'] == method)
                 for case in CASES]
        values = [p['endpoint_delta'] for p in pairs]
        values += [np.mean(values)]
        yy = np.arange(5)+offset
        axes[1].scatter(values, yy, color=COLORS[method], marker=marker, s=55, label=method)
        for value, y in zip(values, yy):
            axes[1].annotate(f'{value:+.4f}', (value, y), (7, 0), textcoords='offset points',
                             fontsize=8, va='center', color=COLORS[method])
    axes[1].axvline(0, color='#6C7883', lw=1)
    axes[1].axhline(3.5, color='#D8DDE1', lw=1)
    axes[1].set(yticks=range(5), yticklabels=labels, xlim=(-.04, .355),
                xlabel='Challenger minus matched S (negative is better)', title='Paired differences')
    axes[1].invert_yaxis()
    for ax in axes:
        ax.grid(axis='x', color='#E5E9EC', lw=.6)
        ax.set_axisbelow(True)
    fig.suptitle('Neither independent-refinement policy wins the panel', fontsize=18, x=.07, ha='left', weight='bold')
    fig.text(.07, .025, 'C2/C3 were outcome-selected stress cases; N1/N2 were fresh with a source-power filter.\n'
             'Four equally weighted cases, one optimizer seed each. These are descriptive deltas, without sampling confidence intervals.',
             fontsize=9, color='#48535D')
    fig.subplots_adjust(left=.08, right=.98, top=.85, bottom=.2, wspace=.5)
    save(fig, output, 'paired-endpoints')


def resources(report, output):
    fig, axes = plt.subplots(1, 3, figsize=(14, 5))
    arms = sorted((a for a in report['arms'] if a['method'] != 'S'),
                  key=lambda a: (a['method'], CASES.index(a['case'])))
    y = np.arange(len(arms))
    compile_time = np.array([sum(p['derivative_compile_seconds'] for p in a['probes']) for a in arms])
    base_time = np.array([a['probes'][0]['calls'][0]['finished']-a['probes'][0]['calls'][0]['started']
                          if a['method'] == 'Q' else 0 for a in arms])
    remaining = np.array([a['spent'] for a in arms])-compile_time-base_time
    for values, left, color, label in ((compile_time, 0, '#BD5F17', 'Derivative compile'),
                                       (base_time, compile_time, '#DBA56E', 'First base call'),
                                       (remaining, compile_time+base_time, '#596D7D', 'Other charged work')):
        axes[0].barh(y, values, left=left, color=color, label=label, height=.65)
    axes[0].set(yticks=y, yticklabels=[a['case']+' '+a['method'] for a in arms],
                xlabel='Charged probe time (seconds)', title='Q mostly pays startup cost')
    axes[0].invert_yaxis(); axes[0].legend(fontsize=8, frameon=False, loc='upper right')
    grouped = defaultdict(list)
    for a in arms:
        for p in a['probes']:
            for step in p['steps']:
                grouped[step['radius']].append(step)
    radii = sorted(grouped, reverse=True)
    accepted = [sum(s['accepted'] for s in grouped[r]) for r in radii]
    total = np.array([len(grouped[r]) for r in radii])
    axes[1].barh(range(len(radii)), total, color='#E5E9EC', label='Rejected')
    axes[1].barh(range(len(radii)), accepted, color=COLORS['Q'], label='Accepted')
    for i, (n, d) in enumerate(zip(accepted, total)):
        axes[1].text(d+.5, i, f'{n}/{d}', va='center', fontsize=9)
    axes[1].set(yticks=range(len(radii)), yticklabels=[f'{r:g}' for r in radii], xlim=(0, 31),
                xlabel='Q trial count; label = accepted / total', ylabel='Logit trust radius',
                title='First two radii: 0 / 40 accepted')
    axes[1].invert_yaxis(); axes[1].legend(fontsize=8, frameon=False, loc='lower right')
    for a in arms:
        for p in a['probes']:
            axes[2].scatter(p['scheduled']/3600, p['gain'], color=COLORS[a['method']],
                            marker='o' if p['returned'] else 'x', s=36, alpha=.75)
    for method in ('P', 'Q'):
        axes[2].plot([], [], 'o', color=COLORS[method], label=method)
    axes[2].set(xlabel='Scheduled probe time (hours)', ylabel='Direct feasible archive improvement',
                title='Useful local gains are real', xlim=(.8, 4.1))
    axes[2].legend(frameon=False)
    fig.suptitle('Activation is present; scale and continuation remain open', fontsize=18, x=.05, ha='left', weight='bold')
    fig.text(.05, .025, 'P used 11–19 of 100 allowed seconds; Q used 114–122 of 240. All 80 Q derivative checks passed.\n'
             'Circle: operator returned a child; ×: logged samples still count. Local gains are not causal four-hour benefits.',
             fontsize=9, color='#48535D')
    fig.subplots_adjust(left=.06, right=.98, top=.82, bottom=.22, wspace=.55)
    save(fig, output, 'mechanism-resources')


def render(report, output):
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.titleweight': 'bold', 'svg.fonttype': 'none'})
    curves(report, output)
    endpoints(report, output)
    resources(report, output)
