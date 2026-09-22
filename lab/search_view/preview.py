"""Static and animated previews of the measured export, without browser access."""
from io import BytesIO
import hashlib
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

COLORS = {'QN': '#8b4fc4', 'BASIN': '#007e83', 'Native': '#526679', 'Fixed + Adam': '#d17418'}


def figure(data, minute):
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5))
    fig.patch.set_facecolor('#f6f8fa')
    fig.suptitle(f'Four hours of measured search  |  {minute:03d} / 240 min',
                 x=.065, ha='left', fontsize=20, weight='bold', color='#182a37')
    fig.text(.065, .925, 'All four raw datasets verified · dots = sampled designs · large dots = feasible records',
             fontsize=11, color='#536776')
    for row, (key, panel) in enumerate(data.items()):
        ax, curve_ax = axes[row]
        all_xy = []
        for method in panel['methods']:
            name = method['method']
            cloud, records = np.array(method['cloud']), np.array(method['path'])
            all_xy.extend([cloud[:, :2], records[:, :2]])
            shown = cloud[cloud[:, 2] <= minute]
            for feasible, marker in [(True, '.'), (False, 'x')]:
                points = shown[shown[:, 4].astype(bool) == feasible]
                ax.scatter(points[:, 0], points[:, 1], s=7, c=COLORS[name],
                           alpha=.22, marker=marker, linewidths=.4)
            path = records[records[:, 2] <= minute]
            ax.scatter(path[:, 0], path[:, 1], s=13, color=COLORS[name], label=name)
        xy = np.concatenate(all_xy)
        for dim, setter in [(0, ax.set_xlim), (1, ax.set_ylim)]:
            low, high = xy[:, dim].min(), xy[:, dim].max()
            pad = (high-low)*.06 or .1
            setter(low-pad, high+pad)
        ax.set_title(f'Topology {key} · projected design locations', loc='left', fontsize=12)
        variance = panel['variance']
        ax.set_xlabel(f'PC1 ({variance[0]*100:.1f}% of sampled variance)')
        ax.set_ylabel(f'PC2 ({variance[1]*100:.1f}%)')
        ax.legend(loc='upper right', framealpha=.85, fontsize=9)
        histories = [(m['method'], m['curve']) for m in panel['methods']]
        histories += [(name, v['curve']) for name, v in panel['controls'].items()]
        for name, history in histories:
            points = np.asarray(history)
            shown = points[points[:, 0] <= minute]
            if len(shown):
                shown = np.vstack([shown, [minute, shown[-1, 1]]])
                curve_ax.step(shown[:, 0], shown[:, 1], where='post', color=COLORS[name],
                              linewidth=1.8, linestyle='-' if name in ('QN', 'BASIN') else '--', label=name)
        curve_ax.axvline(minute, color='#9eafbc', lw=1, linestyle=':')
        curve_ax.set(xlim=(0, 240), ylim=(-.3, 1.2), xlabel='Scored minutes', ylabel='Best feasible loss ↓')
        curve_ax.set_xticks([0, 60, 120, 180, 240])
        curve_ax.set_title(f'Topology {key} · complete loss histories', loc='left', fontsize=12)
        if minute:
            curve_ax.legend(loc='upper right', fontsize=8, ncol=2)
        for item in (ax, curve_ax):
            item.set_facecolor('white')
            item.grid(alpha=.13)
            item.spines[['top', 'right']].set_visible(False)
            item.tick_params(labelsize=9)
    fig.subplots_adjust(left=.065, right=.98, top=.865, bottom=.16, wspace=.24, hspace=.48)
    fig.text(.065, .04,
             'Projection is not physical geometry or a reconstructed surface. Records can come from different chains.\n'
             'Cloud excludes initial screening and padding; curves include screening. Loss view clips values above 1.2.',
             fontsize=9, color='#536776', linespacing=1.6)
    return fig


def render(out):
    data = json.loads((out / 'data.json').read_text())
    fig = figure(data, 240)
    fig.savefig(out / 'preview.png', dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    frames = []
    times = sorted(set(range(0, 241, 10)) | {20, 30, 50, 60, 120, 180, 240})
    for minute in times:
        fig = figure(data, minute)
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=80, facecolor=fig.get_facecolor())
        plt.close(fig)
        buffer.seek(0)
        frames.append(Image.open(buffer).convert('RGB').quantize(colors=128))
    frames[0].save(out / 'replay.gif', save_all=True, append_images=frames[1:],
                   duration=[550]*(len(frames)-1)+[2500], loop=0, optimize=False)
    manifest = json.loads((out / 'manifest.json').read_text())
    manifest['previews'] = {name: hashlib.sha256((out / name).read_bytes()).hexdigest()
                            for name in ('preview.png', 'replay.gif')}
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(out / 'preview.png')
    print(out / 'replay.gif')


if __name__ == '__main__':
    from .data import ROOT
    render(ROOT / 'run_data/architecture-search/search-view-20260922')
