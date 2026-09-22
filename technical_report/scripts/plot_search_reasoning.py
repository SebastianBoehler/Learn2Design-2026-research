"""Analytic search schematic, explicitly distinct from measured trajectories."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab.search_view.publication_style import style

OUT = ROOT / 'technical_report/figures'
BLUE, TEAL, INK = '#0F4D92', '#328079', '#4D4D4D'


def landscape(x, y):
    return (.15*(x*x+y*y)-1.5*np.exp(-((x+1.2)**2+(y-.4)**2)/.65)
            -2.8*np.exp(-((x-1.15)**2+(y+.6)**2)/.7)
            +.65*np.exp(-x*x/.16-y*y/3))


def descent(start):
    points = [np.array(start, dtype=float)]
    for _ in range(75):
        x, y = points[-1]
        eps = 1e-4
        gradient = np.array([(landscape(x+eps,y)-landscape(x-eps,y))/(2*eps),
                             (landscape(x,y+eps)-landscape(x,y-eps))/(2*eps)])
        points.append(points[-1]-.06*gradient)
    return np.array(points)


def arrow(ax, start, end, color=INK, **kwargs):
    ax.annotate('', xy=end, xytext=start,
                arrowprops=dict(arrowstyle='->', color=color, lw=.9,
                                shrinkA=2, shrinkB=2, **kwargs))


def geometry(ax):
    x, y = np.meshgrid(np.linspace(-2.5, 2.5, 180), np.linspace(-1.85, 1.85, 140))
    z = landscape(x, y)
    ax.contourf(x, y, z, levels=[-3, -2, -1, 0, 2],
                colors=['#d7e5f0', '#e6eef4', '#f3f6f8', '#ffffff'])
    ax.contour(x, y, z, levels=np.arange(-2.6, 1.0, .35),
               colors='#adbfc9', linewidths=.55, linestyles='solid')
    starts = [(-2., 1.4), (.25, 1.35), (.5, -1.5)]
    paths = [descent(start) for start in starts]
    for p, color in zip(paths, [INK, BLUE, TEAL]):
        ax.plot(p[:, 0], p[:, 1], color=color, lw=1.8)
        ax.plot(*p[0], 'o', ms=3.5, color=color, mfc='white', mew=1)
        arrow(ax, p[3], p[9], color=color)
    parent = paths[0][-1]
    for start in starts[1:]:
        arrow(ax, parent, start, color=INK, ls=(0, (3, 3)),
              connectionstyle='arc3,rad=.08')
    for p in [paths[0], paths[1]]:
        ax.plot(*p[-1], '*', ms=8, color=BLUE, mec='white', mew=.45, zorder=6)
    ax.text(-2.0, 1.66, 'start', fontsize=7.5, color=INK)
    ax.text(-2.33, -.60, 'local\nrefinement', fontsize=7.5, color=INK)
    ax.text(.95, 1.32, 'new regions', fontsize=7.5, color=INK)
    ax.set(xlim=(-2.5, 2.5), ylim=(-1.85, 1.85), xticks=[], yticks=[],
           xlabel='Design direction 1', ylabel='Design direction 2')
    ax.set_title('(a)  Exploration and refinement', loc='left', pad=12)
    ax.text(0, -.27, 'Solid: refinement   Dashed: proposals   ★: retained',
            transform=ax.transAxes, fontsize=6.8, color=INK)


def state_diagram(ax):
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis('off')
    ax.set_title('(b)  A search policy acts on state', loc='left', pad=12)
    ax.text(.49, .94, r'$s_t = \{\theta_t^{(i)},\ \mathrm{memory}_t^{(i)},\ \mathcal{A}_t,\ t\}$',
            ha='center', va='center', fontsize=10)
    for cx, title, subtitle, color in [(.24, 'Discover', 'starting regions', BLUE),
                                        (.73, 'Refine', 'local dynamics', TEAL)]:
        ax.add_patch(FancyBboxPatch((cx-.205, .55), .41, .23,
                                   boxstyle='round,pad=.008,rounding_size=.015',
                                   ec=color, fc='white', lw=.8))
        ax.text(cx, .695, title, ha='center', va='center', fontsize=9, color=color)
        ax.text(cx, .60, subtitle, ha='center', va='center', fontsize=7.4, color=INK)
        arrow(ax, (.49, .86), (cx, .79))
        arrow(ax, (cx, .535), (.49, .405))
    ax.text(.49, .355, r'Evaluate $\mathcal{L}_\tau(\theta)$ and feasibility',
            ha='center', fontsize=8.3)
    arrow(ax, (.49, .31), (.49, .205))
    ax.text(.49, .14, 'Retain the best feasible design', ha='center', fontsize=8.3)
    ax.text(.49, .015, r'$S_\tau(t)=\min_{u\leq t:\,F_\tau(\theta_u)=1}\mathcal{L}_\tau(\theta_u)$',
            ha='center', fontsize=9)
    # Feedback is about the search state, not a physical trajectory through the landscape.
    ax.plot([.05, .005, .005, .06], [.35, .35, .94, .94], lw=.8, color=INK)
    arrow(ax, (.005, .94), (.08, .94))
    ax.text(.02, -.27, 'Same clock: propose + evaluate + refine',
            transform=ax.transAxes, fontsize=6.8, color=INK)


def render():
    with plt.rc_context(style(height=2.8)):
        fig, (ax, flow) = plt.subplots(1, 2, gridspec_kw={'width_ratios': [1, 1.08]})
        geometry(ax)
        state_diagram(flow)
        fig.subplots_adjust(left=.064, right=.99, bottom=.25, top=.85, wspace=.27)
        fig.text(.064, .025, 'Schematic only: analytic toy landscape and hypothetical paths; no detector geometry is reconstructed.',
                 fontsize=7, color=INK)
        OUT.mkdir(exist_ok=True)
        for ext in ('pdf', 'svg', 'png'):
            fig.savefig(OUT/f'search_reasoning.{ext}', dpi=300, facecolor='white')
        plt.close(fig)


if __name__ == '__main__':
    render()
