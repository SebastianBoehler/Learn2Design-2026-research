"""Draw the selected detector and the power at its component ports."""
import matplotlib.pyplot as plt
import numpy as np

from figures import ACC, GREY, INK


def layout(ax, D, P=1.0):
    """The design on its 3x3 grid. Each free-space path is drawn with the carrier power measured at the port
    facing it (line width grows with log10 power; red above 1 MW). Mirrors lighter than 1 kg are open boxes."""
    par, side = D["params"], D["side_w"]
    X, Y = (lambda c: c * P), (lambda r: -r * P)
    place = {}
    for r in (1, 2, 3):
        for c in (1, 2, 3):
            kind, orient = D["centers"][f"{r}{c}"]
            d = 0.31 * P
            place[f"center{r}{c}"] = (X(c), Y(r), "dbs" if kind.startswith("directional") else "bs",
                                      orient in ("left", "right"))
            for n, dx, dy, v in (("ml", -d, 0, True), ("mr", d, 0, True), ("mt", 0, d, False), ("mb", 0, -d, False)):
                place[f"{n}{r}{c}"] = (X(c) + dx, Y(r) + dy, "mirror", v)
    for k, kind in D["boundaries"].items():
        r, c = int(k[0]), int(k[1])
        ix, iy = (1, 0) if c == 0 else (-1, 0) if c == 4 else (0, -1) if r == 0 else (0, 1)
        place[f"m{k}"] = (X(c) + 0.22 * P * ix, Y(r) + 0.22 * P * iy, "mirror", ix != 0)
        place[f"boundary{k}"] = (X(c) - 0.1 * P * ix, Y(r) - 0.1 * P * iy, kind, ix != 0)

    def path_power(a, z):
        """Port power on the path a-z: a mirror's 'left' port faces its cell's centre (or, at the edge, the
        source), its 'right' port faces the neighbouring cell (or the grid)."""
        if a.startswith("center") or z.startswith("center"):
            m = z if a.startswith("center") else a
            return side.get(f"{m}.left", 0.0)
        if a.startswith("boundary") or z.startswith("boundary"):
            m = z if a.startswith("boundary") else a
            return side.get(f"{m}.left", 0.0)
        return max(side.get(f"{a}.right", 0.0), side.get(f"{z}.right", 0.0))
    chains = []
    for r in (1, 2, 3):
        chains.append([f"boundary{r}0", f"m{r}0"] + sum([[f"ml{r}{c}", f"center{r}{c}", f"mr{r}{c}"]
                                                          for c in (1, 2, 3)], []) + [f"m{r}4", f"boundary{r}4"])
    for c in (1, 2, 3):
        chains.append([f"boundary0{c}", f"m0{c}"] + sum([[f"mt{r}{c}", f"center{r}{c}", f"mb{r}{c}"]
                                                          for r in (1, 2, 3)], []) + [f"m4{c}", f"boundary4{c}"])
    top = np.log10(3.5e6)
    for ch in chains:
        for a, z in zip(ch, ch[1:]):
            p = path_power(a, z)
            (xa, ya, *_), (xz, yz, *_) = place[a], place[z]
            if p >= 1:
                ax.plot([xa, xz], [ya, yz], color=ACC if p > 1e6 else "#d9a3ad",
                        lw=0.4 + 3.4 * min(np.log10(p) / top, 1), solid_capstyle="butt", zorder=1)
            else:
                ax.plot([xa, xz], [ya, yz], color="#e6e6e6", lw=0.4, zorder=0)
    for n, (x, y, kind, vert) in place.items():
        refl = par.get(f"{n} :: reflectivity")
        faint = refl is not None and refl < 0.01
        if kind == "mirror":
            light = par.get(f"{n}sus :: mass", 1e9) < 1.0
            h, w = 0.1 * P, 0.045 * P
            if light:
                ax.add_patch(plt.Rectangle((x - w, y - h) if vert else (x - h, y - w), 2 * w if vert else 2 * h,
                                           2 * h if vert else 2 * w, fc="white", ec=INK, lw=0.8, zorder=3))
            else:
                seg = ([x, x], [y - h, y + h]) if vert else ([x - h, x + h], [y, y])
                ax.plot(*seg, color="#d0d0d0" if faint else INK, lw=1.3, solid_capstyle="butt", zorder=3)
        elif kind in ("bs", "dbs"):
            h = 0.1 * P
            faint = faint or (kind == "dbs" and max(side.get(f"{n}.{s}", 0) for s in ("left", "right", "top", "bottom")) < 1)
            ax.add_patch(plt.Rectangle((x - h, y - h), 2 * h, 2 * h, fc="#d9d9d9" if kind == "dbs" else "white",
                                       ec="#c8c8c8" if faint else INK, lw=0.6, zorder=3))
            sgn = 1 if vert else -1
            ax.plot([x - h, x + h], [y - sgn * h, y + sgn * h], color="#c8c8c8" if faint else INK, lw=0.6, zorder=4)
        else:
            on = (par.get(f"{n} :: power", 0) > 1e-3) if kind == "laser" else \
                (par.get(f"{n} :: db", 0) > 0.1 if kind == "squeezer" else True)
            m = {"laser": "s", "squeezer": "o", "balanced_homodyne": "D", "detector": "D"}[kind]
            fc = {"laser": INK, "squeezer": "white", "balanced_homodyne": GREY, "detector": GREY}[kind]
            ax.scatter([x], [y], s=16, marker=m, fc=fc if on else "white", ec=INK if on else "#cccccc", lw=0.6,
                       zorder=4)
    ax.set_xlim(-0.3, 4.3), ax.set_ylim(-4.3, 0.3), ax.set_aspect("equal", anchor="N"), ax.axis("off")
    x, y, *_ = place[D["scan_component"]]
    ax.add_patch(plt.Circle((x, y), 0.16, ec=ACC, lw=0.85, fill=False, zorder=5))
    ax.annotate("2a", xy=(x + 0.08, y + 0.14), xytext=(1.5, -2.45), ha="center",
                va="center", color=ACC, fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6, color=ACC, shrinkA=0, shrinkB=0))
    ax.text(2, -4.58, "Open bars: mirrors below 1 kg", ha="center", fontsize=7.5)
