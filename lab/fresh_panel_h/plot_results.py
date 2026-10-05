"""Plot retained public S/H best-feasible curves at their scored horizons."""
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .protocol import ROOT


def best_curve(path):
    events = json.loads(path.read_text())
    times, bests, best = [], [], float('inf')
    for event in events:
        for loss, feasible in zip(event['losses'], event['feasible'], strict=True):
            if event['seconds'] <= 14400 and feasible and loss is not None:
                best = min(best, loss)
        if best < float('inf'):
            times.append(event['seconds'] / 3600)
            bests.append(best)
    if not times or times[-1] < 14370 / 3600:
        raise ValueError(f'incomplete retained curve: {path}')
    return times, bests


def plot():
    source = ROOT / 'run_data'
    output = ROOT / 'docs/research/figures/2026-09-27-fresh-panel-h-curves'
    controls = json.loads((ROOT / 'lab/fresh_panel_h/controls.json').read_text())['controls']
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True, sharey=True)
    fig.suptitle('Fresh public topologies · submitted S versus power policy H',
                 fontsize=16, fontweight='bold', y=.98)
    for lane, ax in enumerate(axes.flat):
        s_index, h_index = 2 * lane, 2 * lane + 1
        s_path = source / f'fresh-panel/failed-raw-20260926/arms/{s_index}/curve.json'
        h_date = '20260927' if h_index == 3 else '20260926'
        h_path = source / f'fresh-panel-h/retained-{h_date}/arms/{h_index}/curve.json'
        s_time, s_best = best_curve(s_path)
        h_time, h_best = best_curve(h_path)
        s_loss = controls[str(s_index)]['loss']
        if abs(s_best[-1] - s_loss) > 1e-9:
            raise ValueError(f'control {s_index} curve differs from frozen endpoint')
        if h_index != 3:
            result = json.loads((h_path.parent / 'result.json').read_text())
            if abs(h_best[-1] - result['loss']) > 1e-9:
                raise ValueError(f'H{h_index} curve differs from validated endpoint')
        ax.step(s_time, s_best, where='post', color='#205b91', linewidth=2.2,
                label='S · submission 213')
        ax.step(h_time, h_best, where='post', color='#d8782a', linewidth=2.2,
                linestyle='--' if h_index == 3 else '-',
                label='H · provisional curve' if h_index == 3 else 'H · validated')
        ax.scatter([s_time[-1], h_time[-1]], [s_best[-1], h_best[-1]],
                   color=['#205b91', '#d8782a'], s=27, zorder=4)
        delta = h_best[-1] - s_loss
        ax.set_title(f'Lane {lane}     H − S = {delta:+.3f}' +
                     ('  (provisional)' if h_index == 3 else ''), fontsize=11)
        ax.set_xlim(.25, 4.03)
        ax.set_ylim(-.22, .55)
        ax.set_xticks([.5, 1, 2, 3, 4])
        ax.grid(alpha=.22)
        ax.spines[['top', 'right']].set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel('Best feasible loss so far ↓')
    for ax in axes[-1, :]:
        ax.set_xlabel('Scored Objective time (hours)')
    handles = [Line2D([], [], color='#205b91', linewidth=2.2),
               Line2D([], [], color='#d8782a', linewidth=2.2),
               Line2D([], [], color='#d8782a', linewidth=2.2, linestyle='--')]
    labels = ['S · submission 213', 'H · validated', 'H3 · provisional curve']
    fig.legend(handles, labels, loc='lower center', ncol=3,
               bbox_to_anchor=(.5, .015), frameon=False)
    fig.text(.5, .055, 'Same y-scale across lanes · shown from minute 15 · H3 lacks a final result receipt',
             ha='center', fontsize=9, color='#5a626c')
    fig.tight_layout(rect=(0, .09, 1, .94))
    for extension in ('png', 'pdf'):
        fig.savefig(output.with_suffix('.' + extension), dpi=220, facecolor='white')
    plt.close(fig)
    return output


if __name__ == '__main__':
    print(plot())
