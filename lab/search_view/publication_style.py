"""Print-sized tueplots typography with a restrained figures4papers-inspired palette."""
from tueplots import figsizes, fontsizes

COLORS = {'Native': '#4D4D4D', 'Fixed + Adam': '#0F4D92',
          'BASIN': '#328079', 'QN': '#B64342'}
STYLES = {'Native': '--', 'Fixed + Adam': '-', 'BASIN': '-.', 'QN': ':'}
WIDTH = 6.55  # 0.96 of the current A4 report's text width, in inches.


def style(height=2.8):
    """Size at final print scale; preserve editable SVG and embedded PDF fonts."""
    return {
        **figsizes.neurips2024(rel_width=WIDTH/5.5, nrows=1, ncols=1,
                              height_to_width_ratio=height/WIDTH,
                              constrained_layout=False),
        **fontsizes.neurips2024(default_smaller=1),
        'font.family': 'DejaVu Sans', 'mathtext.fontset': 'dejavusans',
        'axes.titlesize': 9, 'axes.labelsize': 8.5, 'legend.fontsize': 8,
        'xtick.labelsize': 8, 'ytick.labelsize': 8,
        'axes.spines.top': False, 'axes.spines.right': False,
        'axes.linewidth': .7, 'axes.edgecolor': '#333333',
        'text.color': '#222222', 'axes.labelcolor': '#222222',
        'xtick.major.size': 3, 'ytick.major.size': 3,
        'xtick.major.width': .7, 'ytick.major.width': .7,
        'lines.linewidth': 1.6, 'legend.frameon': False,
        'pdf.fonttype': 42, 'svg.fonttype': 'none',
        'savefig.bbox': None, 'savefig.dpi': 300,
    }
