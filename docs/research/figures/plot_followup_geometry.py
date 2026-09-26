"""Draw schematic FOLLOWUP-WAVE-001 geometry; no detector data is plotted."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


OUT = Path(__file__).resolve().parent
BLUE, GREEN, ORANGE = '#18559b', '#25836e', '#df6d1a'
INK, MUTED, RED = '#17243a', '#667488', '#b84642'


def style():
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 11,
        'axes.titlesize': 14, 'axes.titleweight': 'bold',
        'axes.labelcolor': INK, 'text.color': INK,
        'axes.edgecolor': '#8b98a8', 'xtick.color': MUTED,
        'ytick.color': MUTED, 'svg.fonttype': 'none',
    })


def save(fig, stem):
    for extension in ('svg', 'pdf', 'png'):
        fig.savefig(OUT / f'{stem}.{extension}', dpi=220,
                    facecolor='white', bbox_inches='tight')
    plt.close(fig)


def surface(x, y):
    left = 0.6 + 0.43*(x+1.65)**2 + 0.9*(y+0.15)**2
    right = 0.28 + 0.53*(x-1.0)**2 + 0.78*(y-0.48)**2
    return np.minimum(left, right) + 0.035*np.sin(3*x+2*y)


def donor_figure():
    x = np.linspace(-3, 2.65, 260)
    y = np.linspace(-1.7, 1.75, 220)
    xx, yy = np.meshgrid(x, y)
    fig, ax = plt.subplots(figsize=(9.0, 5.6), constrained_layout=True)
    levels = [0.3, 0.42, 0.6, 0.85, 1.2, 1.7, 2.35, 3.2]
    ax.contourf(xx, yy, surface(xx, yy), levels=levels,
                cmap=ListedColormap(['#edf3ed', '#dcebe5', '#c9e0d9',
                                    '#b4d1d0', '#a5bdc8', '#a7afc0', '#b3afbf']))
    ax.contour(xx, yy, surface(xx, yy), levels=levels[1:],
               colors='#71869b', linewidths=0.75, alpha=0.65)
    donor = (0.78, 0.64)
    displaced = (1.61, 0.23)
    native = (-2.12, 0.62)
    ax.scatter(*native, s=90, facecolor='white', edgecolor=INK, linewidth=2, zorder=8)
    ax.annotate('native start', native, (-2.78, 1.26), fontsize=10,
                arrowprops=dict(arrowstyle='-', color=MUTED))
    ax.scatter(*donor, s=165, color=GREEN, edgecolor='white', linewidth=1.6, zorder=9)
    ax.annotate('retrieved donor D', donor, (0.06, 1.21), color=GREEN,
                fontweight='bold', fontsize=10,
                arrowprops=dict(arrowstyle='-', color=GREEN))
    ax.annotate('', displaced, donor,
                arrowprops=dict(arrowstyle='->', color=ORANGE, lw=2.4,
                                linestyle='dashed', mutation_scale=16))
    ax.scatter(*displaced, s=145, marker='D', color=ORANGE,
               edgecolor='white', linewidth=1.4, zorder=9)
    ax.annotate('P: D + σξ', displaced, (1.7, 0.75), color=ORANGE,
                fontweight='bold', fontsize=10,
                arrowprops=dict(arrowstyle='-', color=ORANGE))
    ax.annotate('', (1.01, 0.5), donor,
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=2.8))
    ax.annotate('', (1.16, 0.42), displaced,
                arrowprops=dict(arrowstyle='->', color=ORANGE, lw=2.8))
    ax.text(-2.72, -1.35, 'F uses D exactly on even donor births; odd births retain P.\n'
            'Both then spend the same kind of scored refinement budget.', fontsize=9.5,
            bbox=dict(boxstyle='round,pad=.42', fc='white', ec='#d0d9df'))
    ax.set(xlim=(-3, 2.65), ylim=(-1.7, 1.75),
           xlabel='unbounded parameter direction 1 (schematic)',
           ylabel='unbounded parameter direction 2 (schematic)',
           title='A donor restart changes where refinement begins')
    ax.set_xticks([])
    ax.set_yticks([])
    fig.text(.5, -.015, 'Analytic toy contours · not measured UIFO geometry or predicted trajectories',
             ha='center', color=MUTED, fontsize=9)
    save(fig, 'followup-donor-geometry')


def power_figure():
    x = np.linspace(0, 1.15, 280)
    y = np.linspace(0, 1.1, 250)
    xx, yy = np.meshgrid(x, y)
    feasible = (xx + 0.4*yy <= 1) & (0.25*xx + yy <= .9)
    loss = 1.3 - .2*xx - .9*yy
    fig, ax = plt.subplots(figsize=(9.0, 5.6), constrained_layout=True)
    ax.contourf(xx, yy, feasible.astype(float), levels=[-.5, .5, 1.5],
                colors=['#f5e6e2', '#e1f0e8'], alpha=.95)
    contours = ax.contour(xx, yy, loss, levels=np.arange(.35, 1.35, .12),
                          colors='#8796a4', linewidths=.9)
    ax.clabel(contours, inline=True, fontsize=8, fmt='%.2f')
    ax.plot(x, (1-x)/.4, color=RED, lw=1.8)
    ax.plot(x, .9-.25*x, color=RED, lw=1.8, linestyle='--')
    parent = (.73, .62)
    child = (.62, .73)
    bad = (.87, .82)
    ax.scatter(*parent, color=BLUE, s=145, edgecolor='white', lw=1.6, zorder=8)
    ax.annotate('feasible parent\nnot overwritten by H', parent, (.15, .48),
                color=BLUE, fontsize=10, fontweight='bold',
                arrowprops=dict(arrowstyle='-', color=BLUE))
    for dx, dy in ((-.055, 0), (.055, 0), (0, -.055), (0, .055)):
        ax.scatter(parent[0]+dx, parent[1]+dy, marker='+', s=100,
                   color=BLUE, lw=1.7, zorder=7)
    ax.annotate('± probes, 2 of 5\npower directions shown',
                (.73, .67), (.16, .82), color=BLUE, fontsize=9,
                arrowprops=dict(arrowstyle='-', color=BLUE))
    ax.annotate('', bad, parent, arrowprops=dict(arrowstyle='->',
                color=RED, linestyle='dashed', lw=2.1, mutation_scale=16))
    ax.scatter(*bad, color=RED, marker='x', s=130, lw=2.5, zorder=8)
    ax.annotate('tempting downhill\nmove violates power', bad, (.9, 1.02),
                color=RED, fontsize=9, ha='right',
                arrowprops=dict(arrowstyle='-', color=RED))
    ax.annotate('', child, parent,
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=3, mutation_scale=18))
    ax.scatter(*child, color=GREEN, s=150, edgecolor='white', lw=1.6, zorder=9)
    ax.annotate('H: score actual child;\ninsert only if feasible\nand strictly better',
                child, (.21, 1.01), color=GREEN, fontsize=9.5,
                fontweight='bold',
                arrowprops=dict(arrowstyle='-', color=GREEN))
    ax.text(.98, .12, 'infeasible', color=RED, ha='center', fontsize=10)
    ax.text(.15, .12, 'feasible', color=GREEN, fontsize=10)
    ax.set(xlim=(0, 1.15), ylim=(0, 1.1),
           xlabel='source-power combination 1 (schematic)',
           ylabel='source-power combination 2 (schematic)',
           title='A power-aware step tries to move along a tight feasible edge')
    ax.set_xticks([])
    ax.set_yticks([])
    fig.text(.5, -.015, 'Analytic toy loss and limits · actual method probes five source-power roles and checks every physical limit',
             ha='center', color=MUTED, fontsize=9)
    save(fig, 'followup-power-geometry')


def meta_figure():
    fig, ax = plt.subplots(figsize=(9.3, 5.1), constrained_layout=True)
    ax.set(xlim=(0, 10), ylim=(0, 5.1))
    ax.axis('off')

    def box(x, y, w, h, title, detail, color, fill):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=.08',
                    linewidth=1.7, edgecolor=color, facecolor=fill))
        ax.text(x+.16, y+h-.27, title, color=color, fontsize=12,
                fontweight='bold', va='top')
        ax.text(x+.16, y+h-.7, detail, color=INK, fontsize=9.5,
                va='top', linespacing=1.35)

    def arrow(x0, y0, x1, y1, color=MUTED, width=1.8):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1),
                    arrowstyle='-|>', mutation_scale=15, linewidth=width,
                    color=color, connectionstyle='arc3,rad=0'))

    box(.16, 3.26, 2.42, 1.30, 'Public development',
        'Generated topology runs\nand public donor corpus', BLUE, '#edf3f9')
    box(3.17, 3.26, 3.25, 1.30, 'Choose a search policy',
        'Which start, donor, move,\nand time allocation?', GREEN, '#e8f3ef')
    box(7.10, 3.26, 2.68, 1.30, 'Reserved public cases',
        'Generated from public API;\nkept out of our tuning', ORANGE, '#fcf1e8')
    arrow(2.68, 3.91, 3.07, 3.91)
    arrow(6.53, 3.91, 7.00, 3.91)
    ax.text(6.76, 4.22, 'freeze', color=MUTED, fontsize=9, ha='center')

    box(.85, .42, 8.30, 1.72, 'One topology: four-hour inner search',
        'U: choose initial region     P/F: donor restart     H: power-boundary trial\n'
        'N: native reference          score feasible designs → retain best archive',
        BLUE, '#f2f6f9')
    arrow(4.78, 3.13, 4.78, 2.24, GREEN, 2.1)
    ax.text(5.02, 2.62, 'candidate actions', color=GREEN, fontsize=9.5)
    arrow(1.45, 2.30, 1.45, 3.13, MUTED, 1.6)
    ax.text(1.70, 2.58, 'development results', color=MUTED, fontsize=9.5)
    ax.text(5, .08, 'Organizer hidden H100 evaluation is separate. Public-case reservation does not prove donor/graph disjointness.',
            color=MUTED, ha='center', fontsize=9)
    save(fig, 'followup-meta-loop')


if __name__ == '__main__':
    style()
    donor_figure()
    power_figure()
    meta_figure()
