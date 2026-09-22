"""Readable static preview of inferred terrain and measured leading trajectories."""
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
from .data import ROOT


def render():
    out = ROOT / 'run_data/architecture-search/search-view-20260922'
    data = json.loads((out/'data.json').read_text())
    fig = plt.figure(figsize=(14, 7.5), facecolor='#f5f7f8')
    fig.suptitle('Estimated terrain. Recorded optimizer trails.', fontsize=23,
                 x=.035, y=.975, ha='left', color='#182a37', weight='bold')
    fig.text(.035, .91, 'Full four-hour view · local terrain from feasible evaluations · lower height means lower loss',
             fontsize=12, color='#536776')
    colors = {'QN': '#8b4fc4', 'BASIN': '#007e83'}
    for index, (key, panel) in enumerate(data.items()):
        ax = fig.add_subplot(1, 2, index+1, projection='3d')
        vertices = np.asarray(panel['terrain']['vertices'])
        triangles = np.asarray(panel['terrain']['triangles'])
        triangles = triangles[(vertices[triangles, 2].max(axis=1) <= 1.2) &
                              (vertices[triangles, 2].min(axis=1) >= -.3)]
        center = next(m['path'][-1] for m in panel['methods'] if m['method']=='BASIN')
        radius = np.maximum(.15, np.ptp(vertices[:, :2], axis=0)*.09)
        inside = np.all(np.abs(vertices[:, :2]-center[:2]) <= radius, axis=1)
        triangles = triangles[np.all(inside[triangles], axis=1)]
        polygons = vertices[triangles]
        tones = plt.get_cmap('cividis')((polygons[:, :, 2].mean(axis=1)+.3)/1.5)
        mesh = Poly3DCollection(polygons, facecolors=tones, edgecolors='#a4b3bd',
                               linewidths=.2, alpha=.55)
        ax.add_collection3d(mesh)
        for method in panel['methods']:
            if method['method'] != 'BASIN':
                continue
            candidates = []
            for segment in method['trajectories']:
                p = np.asarray(segment['points'])
                feasible = p[p[:, 4].astype(bool)]
                if len(feasible):
                    candidates.append((feasible[:, 3].min(), p))
            _, path = min(candidates, key=lambda item: item[0])
            shown = path.copy()
            shown[(shown[:, 3] > 1.2) | (shown[:, 3] < -.3) | np.any(np.abs(shown[:, :2]-center[:2]) > radius, axis=1), :2] = np.nan
            name = method['method']
            ax.plot(shown[:, 0], shown[:, 1], shown[:, 3], color=colors[name], lw=2,
                    label=name+' best chain segment')
            best = method['path'][-1]
            ax.scatter(best[0], best[1], best[3], color=colors[name], s=75,
                       marker='D', edgecolor='white', linewidth=.7, depthshade=False)
        xy = vertices[triangles].reshape(-1, 3)
        center = next(m['path'][-1] for m in panel['methods'] if m['method']=='BASIN')
        radius = np.maximum(.15, np.ptp(vertices[:, :2], axis=0)*.09)
        ax.set(xlim=(center[0]-radius[0], center[0]+radius[0]),
               ylim=(center[1]-radius[1], center[1]+radius[1]), zlim=(-.3, 1.2),
               xlabel='Projected design axis 1', ylabel='Projected design axis 2', zlabel='Measured / estimated loss')
        ax.set_title(f'Topology {key} · BASIN region close-up', fontsize=15, pad=10, loc='left')
        ax.set_box_aspect((1.3, 1, .65))
        ax.view_init(elev=27, azim=-62)
        ax.set_facecolor('#f5f7f8')
        ax.tick_params(labelsize=8)
        ax.legend(loc='upper left', fontsize=9, framealpha=.9)
    fig.subplots_adjust(left=.01, right=.98, bottom=.18, top=.83, wspace=.03)
    fig.text(.035, .08,
             'Surface = interpolated medians in a 2D projection, not the true high-dimensional landscape.\n'
             'Blank regions have insufficient support. Diamonds = best discoveries. Trails keep their measured loss;\n'
             'they need not lie on the estimated surface. Height focuses on −0.3 to 1.2; higher losses are omitted here.',
             fontsize=10, color='#536776', linespacing=1.6)
    fig.savefig(out/'terrain-preview.png', dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    manifest = json.loads((out/'manifest.json').read_text())
    manifest.setdefault('previews', {})['terrain-preview.png'] = hashlib.sha256((out/'terrain-preview.png').read_bytes()).hexdigest()
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(out/'terrain-preview.png')


if __name__ == '__main__':
    render()
