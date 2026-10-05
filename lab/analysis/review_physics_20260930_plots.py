"""Figures from frozen receipts only; no simulator or Objective calls."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path('run_data/review-20260930/physics')
COLORS = {'S': '#4c566a', 'P': '#d08770', 'Q': '#5e81ac',
          'H': '#b48ead', 'A': '#a3be8c', 'U': '#ebcb8b', 'F': '#88c0d0'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
    'axes.spines.top': False, 'axes.spines.right': False,
    'savefig.dpi': 180, 'figure.facecolor': 'white'})


def read(name):
    return json.loads((ROOT/name).read_text())


def save(fig, name):
    fig.savefig(ROOT/(name+'.png'), bbox_inches='tight')
    fig.savefig(ROOT/(name+'.svg'), bbox_inches='tight')
    plt.close(fig)


def q_diagnostics(night):
    q = night['q_steps']
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5),
                             gridspec_kw={'width_ratios': [1.4, 1.2, 1]})
    for accepted, marker, color in [(False, 'x', '#bf616a'), (True, 'o', '#4c956c')]:
        rows = [r for r in q if r['accepted'] == accepted]
        axes[0].scatter([r['radius'] for r in rows], [r['ratio'] for r in rows],
                        s=32, marker=marker, color=color,
                        label='Accepted' if accepted else 'Rejected', alpha=.7)
    axes[0].set(xscale='log', xlabel='Per-coordinate logit radius',
                ylabel='Actual gain / predicted gain', ylim=(-33, 2),
                title='A correct derivative did not validate the trial')
    axes[0].axhline(0, color='#888888', linewidth=.7)
    axes[0].axhline(1, color='#888888', linestyle=':', linewidth=.7)
    axes[0].legend(frameon=False, loc='lower left')
    radii = sorted({r['radius'] for r in q})
    for radius in radii:
        rows = [r for r in q if r['radius'] == radius]
        axes[1].scatter([radius]*len(rows), [r['l2_logit'] for r in rows],
                        color=COLORS['Q'], alpha=.35, s=18)
    axes[1].plot(radii, np.sqrt(188)*np.array(radii), '--', color='#bf616a',
                 label=r'$r\sqrt{188}$ illustration')
    axes[1].set(xscale='log', yscale='log', xlabel='Per-coordinate logit radius',
                ylabel='Measured total logit step (L2)', title='The move was dense')
    axes[1].legend(frameon=False, fontsize=9)
    summary = night['summary']
    counts = [summary['q_invalid_inactive_only'], summary['q_invalid_both'],
              summary['q_invalid_active_only']]
    axes[2].bar(range(3), counts, color=['#d08770', '#bf616a', '#5e81ac'])
    axes[2].set(xticks=range(3), xticklabels=['Omitted\nonly', 'Omitted +\nmodeled', 'Modeled\nonly'],
                ylabel='Infeasible trial count', title='Four modeled power constraints')
    for i, count in enumerate(counts):
        axes[2].text(i, count+.1, str(count), ha='center')
    axes[2].set_ylim(0, 8.5)
    fig.suptitle('Night Q: 80 recorded trials on four cases', fontsize=14)
    fig.text(.02, -.04, 'All 80 derivative checks passed. Radii follow conditional sequential shrinkage; this is not a randomized radius comparison.', fontsize=9)
    fig.tight_layout()
    save(fig, 'q-geometry')


def night_endpoints(night):
    rows = sorted(night['arms'], key=lambda r: (r['case'], ['S','P','Q'].index(r['method'])))
    labels = [r['case']+' / '+r['method'] for r in rows]
    groups = ['hard', 'soft', 'detector']
    utility = np.array([[r['archive']['max_utility'][g] for g in groups] for r in rows])
    fig, axes = plt.subplots(1, 2, figsize=(12, 6),
                             gridspec_kw={'width_ratios': [1, 1.5]})
    im = axes[0].imshow(utility, vmin=0, vmax=1, cmap='YlGnBu', aspect='auto')
    axes[0].set(yticks=range(len(rows)), yticklabels=labels, xticks=range(3),
                xticklabels=['Hard', 'Soft', 'Detector'], title='Endpoint maximum power / threshold')
    for i in range(len(rows)):
        for j in range(3):
            axes[0].text(j, i, f'{utility[i,j]:.4f}', ha='center', va='center',
                         color='white' if utility[i,j] > .7 else '#222222', fontsize=9)
    fig.colorbar(im, ax=axes[0], fraction=.035, pad=.03)
    case_colors = dict(zip(sorted({r['case'] for r in rows}), ['#b48ead', '#d08770', '#5e81ac', '#a3be8c']))
    for case, color in case_colors.items():
        subset = [r for r in rows if r['case'] == case]
        for r in subset:
            watts = sum(r['archive']['source_powers'])
            loss = r['endpoint']['loss']
            axes[1].scatter(watts, loss, color=color, s=60,
                             marker={'S':'o','P':'s','Q':'^'}[r['method']])
            offsets = {('N1','S'):(8,18), ('N1','Q'):(8,-14),
                       ('C2','S'):(-42,12), ('C2','Q'):(5,-12)}
            axes[1].annotate(r['case']+'/'+r['method'], (watts, loss),
                             xytext=offsets.get((case,r['method']),(5,4)),
                             textcoords='offset points', fontsize=8)
    axes[1].set(xlabel='Sum of input laser powers (W)', ylabel='Feasible endpoint loss (lower is better)',
                title='More input power was not uniformly better')
    axes[1].axhline(0, color='#aaaaaa', linewidth=.6)
    axes[1].grid(alpha=.15)
    fig.suptitle('Night endpoints: different designs and different limiting constraints', fontsize=14)
    fig.text(.02, -.025, 'All 12 archive losses equal the timely scored curve endpoint. Points are observational comparisons, not same-design power interventions.', fontsize=9)
    fig.tight_layout()
    save(fig, 'night-endpoints')


def property_boundaries(night):
    rows = sorted(night['arms'], key=lambda r: (r['case'], ['S','P','Q'].index(r['method'])))
    properties = ['tuning','length','reflectivity','power','mass','db','angle']
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.5), sharey=True)
    for ax, side in zip(axes, ['low', 'high'], strict=True):
        values = np.array([[r['captures']['late_properties'][p][side] for p in properties] for r in rows])
        im = ax.imshow(values, vmin=0, vmax=1, cmap='YlGnBu', aspect='auto')
        ax.set(xticks=range(len(properties)), xticklabels=properties,
               yticks=range(len(rows)), yticklabels=[r['case']+'/'+r['method'] for r in rows],
               title='Fraction below 0.001' if side == 'low' else 'Fraction above 0.999')
        ax.tick_params(axis='x', labelrotation=35)
        for i in range(len(rows)):
            for j in range(len(properties)):
                ax.text(j, i, f'{values[i,j]:.2f}', ha='center', va='center', fontsize=8,
                        color='white' if values[i,j] > .7 else '#222222')
    fig.colorbar(im, ax=axes, fraction=.025, pad=.02, label='Mean fraction per snapshot')
    fig.suptitle('Boundary occupancy differs by physical property', fontsize=14)
    fig.text(.03, .005, 'Normalized coordinate u = sigmoid(x). Last-hour periodic native eight-chain snapshots; these are not endpoint or uniform time samples.', fontsize=9)
    fig.subplots_adjust(left=.09, right=.87, bottom=.13, top=.88, wspace=.12)
    save(fig, 'property-boundaries')


def sunday_case2(sunday):
    rows = [r for r in sunday['fresh'] if r['case']==2 and r['method'] in ('S','H')]
    rows += [r for r in sunday['sunday'] if r['case']==2]
    labels = [r['method']+(str(r['repeat']) if 'repeat' in r else '') for r in rows]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].bar(labels, [r['endpoint']['loss'] for r in rows],
                color=[COLORS[r['method']] for r in rows])
    axes[0].axhline(0, color='#888888', linewidth=.6)
    axes[0].set(ylabel='Feasible endpoint loss', title='Strong points were attained; repeats varied')
    for i,g in enumerate(['hard','soft','detector']):
        axes[1].bar(np.arange(4)+(i-1)*.23,
                    [r['physics']['max_utilization'][g] for r in rows],
                    width=.23, label=g, color=['#5e81ac','#a3be8c','#d08770'][i])
    axes[1].set(xticks=range(4), xticklabels=labels, ylabel='Maximum power / threshold',
                ylim=(0, 1.08), title='The endpoint power regime also changed')
    axes[1].axhline(1, color='#888888', linestyle=':', linewidth=.7)
    axes[1].legend(frameon=False, ncols=3, fontsize=9)
    fig.suptitle('Sunday / fresh reused case 2: all four shown points validated', fontsize=13)
    fig.text(.02, -.05, 'H is an endpoint attainable in a complete run, not a matched continuation control for A. A0/A1 use distinct optimizer seeds.', fontsize=9)
    fig.tight_layout()
    save(fig, 'sunday-case2')


def main():
    night = read('night-physical-profile.json')
    q_diagnostics(night)
    night_endpoints(night)
    property_boundaries(night)
    sunday_case2(read('sunday-fresh-physical-profile.json'))
    print('Wrote four measured figures as PNG and SVG to', ROOT)


if __name__ == '__main__':
    main()
