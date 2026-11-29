"""Shared look for all outward figures (poster, talk, technical report, preprints, blog).

    import sys; sys.path.insert(0, "<repo>/docs/publications"); import pubstyle; pubstyle.use()

White background, ink text, one accent for "ours", one blue for named comparisons, greys for context.
Source Sans 3 when installed (falls back to Helvetica/Arial). Mirrors docs/talk-20261211/poster/A1/common.py.
"""
ACC, ACC_LIGHT, ACC_PALE = "#A51E37", "#f3c9cf", "#e9a6a1"   # ours / kept
BLUE, BLUE2 = "#0F4D92", "#3775BA"                           # named comparison, secondary comparison
INK, TEXT, G1, G2, G3, G4 = "#222222", "#444444", "#555555", "#8a8a8a", "#c4c4c4", "#e3e3e3"
CYCLE = [ACC, BLUE, G2, BLUE2, G1]


def use(base_pt=9):
    """matplotlib rc for paper-size figures; base_pt matches the body text of the target document."""
    import matplotlib as mpl
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Source Sans 3", "Source Sans Pro", "Helvetica", "Arial", "DejaVu Sans"],
        "font.size": base_pt, "axes.titlesize": base_pt, "axes.labelsize": base_pt,
        "xtick.labelsize": base_pt - 1, "ytick.labelsize": base_pt - 1, "legend.fontsize": base_pt - 1,
        "axes.edgecolor": G1, "axes.labelcolor": TEXT, "xtick.color": G1, "ytick.color": G1, "text.color": INK,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
        "axes.prop_cycle": mpl.cycler(color=CYCLE), "lines.linewidth": 1.4,
        "legend.frameon": False, "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight",
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })
