"""Core drawing kit: palette, fonts, easing, primitives. Pure functions only."""
import math, functools
import numpy as np
import skia

# ---------------------------------------------------------------- palette
def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
import os as _os
DAYMODE = _os.environ.get('L2D_THEME', 'light') == 'light'   # light is the house look; L2D_THEME=dark for the old one
# INK = background, PAPER = primary ink. Light mode swaps them and deepens the accents for contrast on paper.
INK, PAPER, STONE, HAIR, SIGNAL, GRID = (hexc(x) for x in
    (('#F4F1EA', '#17160F', '#6F6B61', '#D3CDBF', '#EA4A16', '#E6E1D5') if DAYMODE else
     ('#0E0E0C', '#ECE6D8', '#9A968B', '#3A3934', '#FF5A26', '#1B1B18')))
OURS = hexc('#2B7A92' if DAYMODE else '#8EC5D6')   # second accent: our methods in charts (SIGNAL stays reserved for loss < 0 / deep basins)

def argb(rgb, a=1.0):
    a = max(0.0, min(1.0, a))
    return skia.ColorSetARGB(int(round(a * 255)), *rgb)

def mix(c1, c2, k):
    return tuple(int(round(a + (b - a) * k)) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- fonts
import os
G = os.environ.get('L2D_FONTS', os.path.expanduser('~/.cache/l2d-studio/fonts')) + '/'   # flat dir of Google Fonts TTFs
FONT_FILES = {
    'serif': G + 'Inter-VariableFont_opsz,wght.ttf',      # display face: Inter SemiBold (registered below at wght 620)
    'serifm': G + 'InstrumentSerif-Regular.ttf',           # math only (equation symbols)
    'serifi': G + 'InstrumentSerif-Italic.ttf',
    'sans': G + 'Inter-VariableFont_opsz,wght.ttf',
    'mono': G + 'IBMPlexMono-Medium.ttf',
    'monor': G + 'IBMPlexMono-Regular.ttf',
    'monol': G + 'IBMPlexMono-Light.ttf',
}
assert all(os.path.exists(p) for p in FONT_FILES.values()), f'fonts missing under {G}'
_provider = skia.textlayout.TypefaceFontProvider()
def _wght(tf, w):
    VP = skia.FontArguments.VariationPosition
    tag = (ord('w') << 24) | (ord('g') << 16) | (ord('h') << 8) | ord('t')
    fa = skia.FontArguments(); fa.setVariationDesignPosition(VP(VP.Coordinates([VP.Coordinate(tag, float(w))])))
    return tf.makeClone(fa)
for _alias, _p in FONT_FILES.items():
    _tf = skia.Typeface.MakeFromFile(_p)
    _provider.registerTypeface(_wght(_tf, 620) if _alias == 'serif' else _tf, _alias)
_fc = skia.textlayout.FontCollection()
_fc.setDefaultFontManager(_provider)

def ts(size):
    """Readability floor: small labels grow (14 px -> ~19 px at 1080p) so they survive a 720p blog embed."""
    return size if size >= 30 else size * (1 + 0.38 * min(1.0, (30 - size) / 16))

@functools.lru_cache(maxsize=4096)
def para(text, family, size, rgb, alpha_q, tracking=0.0, width=4000.0):
    if family == 'serif':                       # display: Inter is wider than the old serif; tighten like Apple keynote type
        size = size * 0.80; tracking = -0.018 * size
    size = ts(size); tracking = tracking * 0.8
    style = skia.textlayout.TextStyle()
    style.setFontFamilies([family])
    style.setFontSize(size)
    style.setColor(argb(rgb, alpha_q / 64.0))
    if tracking:
        style.setLetterSpacing(tracking)
    ps = skia.textlayout.ParagraphStyle()
    ps.setTextStyle(style)
    b = skia.textlayout.ParagraphBuilder.make(ps, _fc, skia.Unicode())
    b.pushStyle(style)
    b.addText(text)
    p = b.Build()
    p.layout(width)
    return p

_KEEP = {'N', 'L', 'C', 'C2', 'LC16', 'MW', 'A100', 'H100', 'AUC', 'LIGO', 'GWTC-3', 'R3', 'GW150914', '×', 'II', 'III', 'IV', 'V'}
_MAP = {'VOYAGER': 'Voyager', 'DB': 'dB', 'SEPT': 'Sept', 'ADAM': 'Adam', 'NEURIPS': 'NeurIPS', 'H': 'h', 'MIN': 'min', 'HZ': 'Hz', 'KHZ': 'kHz'}

def quiet(s):
    """'MEAN BEST LOSS · LOWER IS BETTER' -> 'Mean best loss · lower is better' (keeps acronyms and numbers)."""
    out = []
    for i, w in enumerate(s.split(' ')):
        core_ = w.strip('(),:;.')
        if core_ in _KEEP or any(ch.isdigit() for ch in core_) and core_.upper() == core_ and any(ch.isalpha() for ch in core_) and len(core_) > 2:
            out.append(w)
        elif core_ in _MAP:
            out.append(w.replace(core_, _MAP[core_]))
        else:
            out.append(w.lower())
    r_ = ' '.join(out)
    for i, ch in enumerate(r_):
        if ch.isalpha(): return r_[:i] + ch.upper() + r_[i + 1:]
    return r_

def _is_shout(s):
    letters = [ch for ch in s if ch.isalpha()]
    return len(letters) >= 3 and all(ch.isupper() for ch in letters)

def text(c, s, x, y, family='sans', size=30, rgb=PAPER, alpha=1.0, tracking=0.0, align='left'):
    """Draw single-line text with its *baseline* at y. Returns advance width."""
    if family in ('mono', 'monor') and s and _is_shout(s):
        s, family, tracking = quiet(s), 'sans', 0.0
    if alpha <= 0.004 or not s:
        return text_width(s, family, size, tracking)
    p = para(s, family, float(size), rgb, int(round(max(0, min(1, alpha)) * 64)), float(tracking))
    w = p.LongestLine
    if align == 'right': x -= w
    elif align == 'center': x -= w / 2
    p.paint(c, x, y - p.AlphabeticBaseline)
    return w

def text_width(s, family='sans', size=30, tracking=0.0):
    if not s: return 0.0
    if family in ('mono', 'monor') and _is_shout(s):
        s, family, tracking = quiet(s), 'sans', 0.0
    return para(s, family, float(size), PAPER, 64, float(tracking)).LongestLine

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lin(x): return clamp(x)
def out_cubic(x): x = clamp(x); return 1 - (1 - x) ** 3
def out_quart(x): x = clamp(x); return 1 - (1 - x) ** 4
def out_expo(x): x = clamp(x); return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
def inout_cubic(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def inout_quint(x):
    x = clamp(x); return 16 * x ** 5 if x < .5 else 1 - (-2 * x + 2) ** 5 / 2
def inout_sine(x): x = clamp(x); return -(math.cos(math.pi * x) - 1) / 2
def spring(x, zeta=0.55, omega=13.0):
    """Damped spring step response, x in seconds-normalised [0,1] -> overshoots once."""
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    t = x * 1.25
    wd = omega * math.sqrt(1 - zeta ** 2)
    return 1 - math.exp(-zeta * omega * t) * (math.cos(wd * t) + zeta * omega / wd * math.sin(wd * t))

def ph(t, t0, dur, ease=lin):
    """Phase of an animation starting at t0 lasting dur (seconds)."""
    if dur <= 0: return 1.0 if t >= t0 else 0.0
    return ease((t - t0) / dur)

def lerp(a, b, k): return a + (b - a) * k

# ---------------------------------------------------------------- primitives
def stroke(rgb, w=2.0, a=1.0, cap='round', dash=None, trim=None):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=argb(rgb, a))
    p.setStrokeCap(skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    eff = None
    if dash:
        eff = skia.DashPathEffect.Make(list(dash), 0)
    if trim is not None:
        t0, t1 = trim
        te = skia.TrimPathEffect.Make(max(0, t0), min(1, t1))
        eff = te if eff is None else skia.PathEffect.MakeCompose(eff, te)
    if eff is not None: p.setPathEffect(eff)
    return p

def fill(rgb, a=1.0):
    return skia.Paint(AntiAlias=True, Style=skia.Paint.kFill_Style, Color=argb(rgb, a))

def path_of(pts, close=False):
    path = skia.Path()
    pts = np.asarray(pts, dtype=float)
    if len(pts) == 0: return path
    path.moveTo(*pts[0])
    for p in pts[1:]: path.lineTo(*p)
    if close: path.close()
    return path

def poly(c, pts, rgb, w=2.0, a=1.0, upto=1.0, start=0.0, dash=None, cap='round'):
    """Polyline drawn on from `start` to `upto` (0..1 of its length)."""
    if upto <= start + 1e-4 or a <= 0.003 or len(pts) < 2: return
    trim = None if (upto >= 1 and start <= 0) else (start, upto)
    if dash and trim:  # dash + trim: trim geometry first (keeps dash phase stable)
        pts = trim_pts(pts, start, upto); trim = None
    c.drawPath(path_of(pts), stroke(rgb, w, a, cap=cap, dash=dash, trim=trim))

def trim_pts(pts, t0, t1):
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)])
    tot = L[-1] if L[-1] > 0 else 1
    a, b = t0 * tot, t1 * tot
    keep = [p for p, l in zip(pts, L) if a < l < b]
    def at(d):
        i = int(np.clip(np.searchsorted(L, d) - 1, 0, len(seg) - 1))
        k = (d - L[i]) / seg[i] if seg[i] > 0 else 0
        return pts[i] + (pts[i + 1] - pts[i]) * k
    return np.array([at(a)] + keep + [at(b)])

def line(c, x0, y0, x1, y1, rgb, w=1.0, a=1.0, upto=1.0, dash=None, cap='round'):
    poly(c, [(x0, y0), (lerp(x0, x1, 1), lerp(y0, y1, 1))], rgb, w, a, upto=upto, dash=dash, cap=cap)

def circle(c, x, y, r, rgb, a=1.0, w=None, upto=1.0):
    if a <= 0.003 or r <= 0: return
    if w is None:
        c.drawCircle(x, y, r, fill(rgb, a)); return
    if upto >= 1:
        c.drawCircle(x, y, r, stroke(rgb, w, a)); return
    if upto <= 0: return
    path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -90, 360 * upto)
    c.drawPath(path, stroke(rgb, w, a))

def rect(c, x, y, w, h, rgb, a=1.0, sw=None):
    r = skia.Rect.MakeXYWH(x, y, w, h)
    c.drawRect(r, fill(rgb, a) if sw is None else stroke(rgb, sw, a, cap='butt'))

# ---------------------------------------------------------------- typographic motion
def headline(c, lines, x, y, t, t_in, t_out=None, size=76, rgb=PAPER, family='serif', lead=1.06,
             stagger=0.13, dur=0.42, out_dur=0.28, word_stagger=0.045):
    """Masked rise. y = baseline of first line. No opacity fade: text slides out of a clip."""
    lh = size * lead
    for i, s in enumerate(lines):
        base = y + i * lh
        k_in = out_expo(ph(t, t_in + i * stagger, dur))
        if k_in <= 0: continue
        k_out = 0.0
        if t_out is not None:
            k_out = inout_cubic(ph(t, t_out + i * 0.05, out_dur))
            if k_out >= 1: continue
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(x - 40, base - size * 0.98, x + 3000, base + size * 0.30))
        # word-by-word kinetic rise inside the line mask
        words = s.split(' ')
        xx = x
        sp = text_width(' ', family, size)
        for wi, w in enumerate(words):
            kw = out_expo(ph(t, t_in + i * stagger + wi * word_stagger, dur))
            off = (1 - kw) * lh * 0.95 - k_out * lh * 1.0
            if kw > 0:
                text(c, w, xx, base + off, family, size, rgb)
            xx += text_width(w, family, size) + sp
        c.restore()

def label(c, s, x, y, t, t_in, t_out=None, size=18, rgb=STONE, align='left', family='mono', tracking=None):
    """Mono snap: 5 frames, 10px slide, no lingering fade."""
    k = out_quart(ph(t, t_in, 5 / 30))
    if k <= 0: return
    if t_out is not None:
        ko = ph(t, t_out, 5 / 30)
        if ko >= 1: return
        k = min(k, 1 - ko)
    tr = size * 0.06 if tracking is None else tracking
    dx = (1 - k) * -10
    text(c, s, x + dx, y, family, size, rgb, alpha=k, tracking=tr, align=align)

def count(t, t0, dur, value):
    return value * out_cubic(ph(t, t0, dur))

def fmt_signed(v, nd=3):
    s = f"{abs(v):.{nd}f}"
    return ('+' if v >= 0 else '\u2212') + s
