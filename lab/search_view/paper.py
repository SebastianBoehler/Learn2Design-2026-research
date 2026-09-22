"""Export a lightweight offline comparison and vector figures from verified curves."""
from datetime import datetime, timezone
import csv
import hashlib
from io import StringIO
import json
from pathlib import Path
import shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from .curves import ROOT, METHODS, load

from .publication_style import COLORS, STYLES, style
CAPTION = ('Best feasible loss on development topologies 423 and 424; lower is better. '
           'One four-hour run per method and case; Native and Fixed + Adam are reused verified controls. '
           'Curves are exact best-so-far steps, with no smoothing or uncertainty bands. '
           'Both panels use the same linear loss range (−0.30 to 1.10); higher early losses are clipped. '
           'First-hour and full-range companion figures preserve the additional detail. '
           'These two development cases do not establish hidden-topology generalization.')


def archive_previous(out):
    archive = out / 'archived-3d'
    if archive.exists():
        return
    archive.mkdir()
    for name in ('index.html', 'data.json', 'manifest.json', 'terrain-preview.png', 'preview.png', 'replay.gif'):
        path = out / name
        if path.exists():
            shutil.copy2(path, archive / name)


def figure(data, full_range=False, budget=240):
    with plt.rc_context(style()):
        fig, axes = plt.subplots(1, 2, sharey=True)
        for column, topology in enumerate(('423', '424')):
            ax = axes[column]
            panel = data['panels'][topology]
            for method in METHODS:
                shown = [p for p in panel[method]['curve'] if p[0] <= budget]
                if shown and shown[-1][0] < budget:
                    shown.append([budget, shown[-1][1]])
                ax.step([p[0] for p in shown], [p[1] for p in shown], where='post',
                        color=COLORS[method], ls=STYLES[method],
                        lw=1.8 if method == 'Fixed + Adam' else 1.5, label=method)
            ax.set_title(f'({"ab"[column]})  Topology {topology}', loc='left', pad=9)
            ax.set_xlim(0, budget)
            ax.set_xticks([0, 60, 120, 180, 240] if budget == 240 else [0, 15, 30, 45, 60])
            ax.set_xlabel('Scored time (min)', labelpad=5)
            if full_range:
                ax.set_yscale('symlog', linthresh=1)
            else:
                ax.set_ylim(-.30, 1.10)
                ax.set_yticks([-.25, 0, .25, .5, .75, 1])
            ax.axhline(0, color='#CCCCCC', lw=.6, zorder=0)
            if not full_range and budget == 240:
                # Directly label the winning endpoint; all other values stay in the table.
                winner = min(METHODS, key=lambda m: panel[m]['endpoint'])
                value = panel[winner]['endpoint']
                ax.plot(240, value, 'o', ms=3.5, color=COLORS[winner], clip_on=False)
                ax.annotate(f'{value:.3f}', (240, value), xytext=(-5, 8 if topology == '423' else -13),
                            textcoords='offset points', ha='right', fontsize=8,
                            color=COLORS[winner])
        axes[0].set_ylabel('Best feasible loss ↓', labelpad=5)
        handles = [Line2D([0], [0], color=COLORS[m], ls=STYLES[m], lw=1.7, label=m)
                   for m in METHODS]
        fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(.53, 1.0),
                   ncol=4, columnspacing=1.7, handlelength=2.8)
        fig.subplots_adjust(left=.12, right=.972, bottom=.18, top=.76, wspace=.18)
        return fig


def render():
    out = ROOT / 'run_data/architecture-search/search-view-20260922'
    out.mkdir(exist_ok=True)
    archive_previous(out)
    data = load()
    (out/'curves.json').write_text(json.dumps(data, separators=(',', ':'), allow_nan=False))
    fig = figure(data)
    for extension in ('png', 'svg', 'pdf'):
        fig.savefig(out/f'loss-curves.{extension}', dpi=300, facecolor='white')
    plt.close(fig)
    fig = figure(data, budget=60)
    for extension in ('pdf', 'svg'):
        fig.savefig(out/f'loss-curves-first-hour.{extension}', facecolor='white')
    plt.close(fig)
    fig = figure(data, full_range=True)
    fig.savefig(out/'loss-curves-full-range.svg', facecolor='white')
    plt.close(fig)
    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['topology', 'method', 'scored_minutes', 'best_feasible_loss'])
    for topology, panel in data['panels'].items():
        for method in METHODS:
            writer.writerows([topology, method, *point] for point in panel[method]['curve'])
    (out/'loss-curves.csv').write_text(buffer.getvalue())
    (out/'caption.txt').write_text(CAPTION+'\n')
    rows = []
    for topology, panel in data['panels'].items():
        native = panel['Native']['endpoint']
        best = min(v['endpoint'] for v in panel.values())
        for method in METHODS:
            value = panel[method]['endpoint']
            css = ' class="best"' if value==best else ''
            rows.append(f'<tr{css}><td>{topology}</td><td style="color:{COLORS[method]}">{method}</td>'
                        f'<td>{value:.6f}</td><td>{value-native:+.6f}</td></tr>')
    template = Path(__file__).with_name('paper.html').read_text()
    svg = (out/'loss-curves.svg').read_text()
    svg = svg[svg.index('<svg'):]
    early = (out/'loss-curves-first-hour.svg').read_text()
    early = early[early.index('<svg'):]
    full = (out/'loss-curves-full-range.svg').read_text()
    full = full[full.index('<svg'):]
    html = template.replace('__FIGURE__', svg).replace('__FULL_RANGE__', full).replace('__FIRST_HOUR__', early).replace('__ROWS__', ''.join(rows)).replace('__CAPTION__', CAPTION)
    (out/'index.html').write_text(html)
    files = ('index.html', 'curves.json', 'loss-curves.png', 'loss-curves.svg', 'loss-curves.pdf',
             'loss-curves-full-range.svg', 'loss-curves-first-hour.pdf',
             'loss-curves-first-hour.svg', 'loss-curves.csv', 'caption.txt')
    manifest = dict(created_at=datetime.now(timezone.utc).isoformat(), kind='verified-loss-curves',
                    verification_sha256=data['verification_sha256'],
                    files={name: hashlib.sha256((out/name).read_bytes()).hexdigest() for name in files},
                    note='Static SVG page; no JavaScript, WebGL, animation or inferred terrain. Previous 3D artifact archived.')
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps(dict(html_bytes=(out/'index.html').stat().st_size, output=str(out/'index.html'))))


if __name__=='__main__':
    render()
