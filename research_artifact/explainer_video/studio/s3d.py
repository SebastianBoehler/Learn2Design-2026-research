"""3D scene objects for the lesson: MEASURED slice (SIM-GRID), SCHEMATIC terrain, ribbons (r3diag cuts, waterfall)."""
import json, math, os, functools
import numpy as np
import skia
from scipy.interpolate import RegularGridInterpolator
from core import *
from g3d import *
import terrain as TR

SIMD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sim')

# ======================================================================== MEASURED slice
def load_grid():
    rows = [json.loads(l) for l in open(os.path.join(SIMD, 'grid.jsonl'))]
    Dv = sorted(set(round(r['d'], 9) for r in rows)); Sv = sorted(set(r['s'] for r in rows))
    L = np.full((len(Sv), len(Dv)), np.nan); F = np.zeros(L.shape, bool); P = np.zeros(L.shape)
    for r in rows:
        i = Sv.index(r['s']); j = Dv.index(round(r['d'], 9))
        L[i, j] = r['loss']; F[i, j] = r['feas']; P[i, j] = r['pen']
    complete = not np.isnan(L).any()
    if not complete:   # PROTOTYPE ONLY: fill gaps from the nearest measured value in the same column/row
        for i in range(L.shape[0]):
            for j in range(L.shape[1]):
                if np.isnan(L[i, j]):
                    col = [(abs(Sv[k] - Sv[i]), L[k, j], F[k, j]) for k in range(len(Sv)) if not np.isnan(L[k, j])]
                    if col: _, L[i, j], F[i, j] = min(col)
                    else: L[i, j] = np.nanmean(L[i]) if not np.isnan(L[i]).all() else 0.5; F[i, j] = True
    return np.array(Dv), np.array(Sv), L, F, P, complete, len(rows)

class Slice:
    """x <- tuning offset d (deg, asinh-warped axis so the fine structure near the design is visible; ticks are true values),
    y <- laser scale s, z <- display(loss) * ZS: linear up to +0.4, then squashed (tanh) so penalties stay on screen."""
    ZS = 0.85
    DW = 0.015
    ZK = 0.40; ZC = 0.30
    def __init__(self):
        self.D, self.S, self.L, self.F, self.P, self.complete, self.n = load_grid()
        self.dlo, self.dhi = self.D.min(), self.D.max()
        self.slo, self.shi = self.S.min(), self.S.max()
        self.XR = (-1.0, 1.0); self.YR = (-0.75, 0.75)
        self.interp = RegularGridInterpolator((self.S, np.arcsinh(self.D / self.DW)), self.L, method='linear', bounds_error=False, fill_value=None)
        self.finterp = RegularGridInterpolator((self.S, np.arcsinh(self.D / self.DW)), self.F.astype(float), method='linear', bounds_error=False, fill_value=None)
        self.base_loss = float(self.L[list(self.S).index(1.0), list(self.D).index(0.0)])
        self.zfloor = -0.32 * self.ZS - 0.10
        self.wlo, self.whi = self.w(self.dlo), self.w(self.dhi)
        self._tex = None
    # coordinate maps
    def w(self, d): return np.arcsinh(np.asarray(d, float) / self.DW)
    def d_of_w(self, w): return self.DW * np.sinh(np.asarray(w, float))
    def un(self, d): return (self.w(d) - self.wlo) / (self.whi - self.wlo)      # 0..1 along the warped tuning axis
    def X(self, d): return lerp(self.XR[0], self.XR[1], self.un(d))
    def Y(self, s): return lerp(self.YR[0], self.YR[1], (np.asarray(s) - self.slo) / (self.shi - self.slo))
    def d_of(self, x): return self.d_of_w(self.wlo + (np.asarray(x) - self.XR[0]) / (self.XR[1] - self.XR[0]) * (self.whi - self.wlo))
    def s_of(self, y): return self.slo + (np.asarray(y) - self.YR[0]) / (self.YR[1] - self.YR[0]) * (self.shi - self.slo)
    def loss(self, d, s):
        d = np.asarray(d, float); s = np.asarray(s, float)
        return self.interp(np.c_[s.ravel(), self.w(d).ravel()]).reshape(d.shape)
    def zcomp(self, l):
        l = np.asarray(l, float)
        return np.where(l <= self.ZK, l, self.ZK + self.ZC * np.tanh((l - self.ZK) / self.ZC))
    def zdisp(self, l): return self.zcomp(l) * self.ZS
    @property
    def ztop(self): return float(self.zdisp(min(np.nanmax(self.L), self.ZK + self.ZC)) + 0.04)
    def hw(self, x, y):   # world height at world (x, y)
        return self.zdisp(self.loss(self.d_of(x), self.s_of(y)))
    def wall_s(self):
        """power-wall position per d column: midpoint between last feasible and first infeasible s (MEASURED flags)."""
        out = []
        for j in range(len(self.D)):
            col = self.F[:, j]
            idx = [i for i in range(len(self.S) - 1) if col[i] and not col[i + 1]]
            out.append(0.5 * (self.S[idx[0]] + self.S[idx[0] + 1]) if idx else self.shi)
        return np.array(out)
    # texture -----------------------------------------------------------------
    TW, TH = 1400, 1050
    def texture(self, hatch_infeasible=0.0):
        key = round(hatch_infeasible, 2)
        if self._tex is None: self._tex = {}
        if key in self._tex: return self._tex[key]
        u = self.d_of_w(np.linspace(self.wlo, self.whi, self.TW)); v = np.linspace(self.shi, self.slo, self.TH)
        UU, VV = np.meshgrid(u, v)
        Hh = self.zcomp(self.loss(UU, VV))
        gu = self.un(self.D) * (self.TW - 1)
        gv = (self.shi - self.S) / (self.shi - self.slo) * (self.TH - 1)
        tex = height_texture(Hh, -0.32, 0.45, 0.025, 0.1, grid_u=gu, grid_v=gv, line_w=1.6, tint_full=0.32, tint_max=0.80).astype(float)
        if hatch_infeasible > 0:
            fe = self.finterp(np.c_[VV.ravel(), self.w(UU).ravel()]).reshape(UU.shape)
            yy, xx = np.mgrid[0:self.TH, 0:self.TW]
            stripe = ((xx + yy) % 22) < 5
            m = (fe < 0.5)[..., None]
            tex[..., :3] = np.where(m, tex[..., :3] * (1 - 0.45 * hatch_infeasible), tex[..., :3])
            tex[..., :3] = np.where(m & stripe[..., None], tex[..., :3] * (1 - 0.6 * hatch_infeasible) + 255 * 0.55 * hatch_infeasible * 0.6, tex[..., :3])
        tex = tex.astype(np.uint8)
        atlas = atlas_with_extras(tex)
        self._tex[key] = (img_of(atlas), atlas.shape)
        return self._tex[key]
    def uv(self, d, s):
        return np.c_[self.un(d) * (self.TW - 1),
                     (self.shi - np.asarray(s)) / (self.shi - self.slo) * (self.TH - 1)]
    def add_mesh(self, b, k_extrude=1.0, s_center=1.0, nx=90, ny=70, alpha=1.0, xform=None):
        """Surface + skirts. k_extrude: 0 = only the s_center row, 1 = full slice."""
        s_lo = lerp(s_center, self.slo, k_extrude); s_hi = lerp(s_center, self.shi, k_extrude)
        if s_hi - s_lo < 1e-4: return
        ds = self.d_of_w(np.linspace(self.wlo, self.whi, nx))
        ss = np.linspace(s_lo, s_hi, max(2, int(ny * max(k_extrude, 0.05))))
        Ld = self.loss(*np.meshgrid(ds, ss))
        Z = self.zdisp(Ld)
        V, T, N = grid_mesh(self.X(ds), self.Y(ss), Z)
        DD, SSm = np.meshgrid(ds, ss)
        UV = self.uv(DD.ravel(), SSm.ravel())
        sh = shade_normals(N)
        RGBA = np.c_[sh, sh, sh, np.full_like(sh, alpha)]
        if xform is not None: V = xform(V)
        b.add(V, T, UV, RGBA)
        # skirts (solid slab look)
        for edge in ('front', 'back', 'left', 'right'):
            if edge in ('front', 'back'):
                s_e = s_lo if edge == 'front' else s_hi
                xs = self.X(ds); ys = np.full(nx, self.Y(s_e)); zt = self.zdisp(self.loss(ds, np.full(nx, s_e)))
            else:
                d_e = self.dlo if edge == 'left' else self.dhi
                xs = np.full(len(ss), self.X(d_e)); ys = self.Y(ss); zt = self.zdisp(self.loss(np.full(len(ss), d_e), ss))
            add_skirt(b, xs, ys, zt, self.zfloor, alpha, xform)

def atlas_with_extras(tex, hatch_h=96, strip=16):
    """Atlas = surface texture | hatch band (for walls) | white strip (for flat-shaded triangles)."""
    TH, TW = tex.shape[:2]
    yy, xx = np.mgrid[0:hatch_h, 0:TW]
    hatch = np.full((hatch_h, TW, 4), 255, np.uint8)
    st = ((xx + yy * 1.0) % 18) < 3
    hatch[..., :3] = np.where(st[..., None], 255, 150).astype(np.uint8)
    white = np.full((strip, TW, 4), 255, np.uint8)
    return np.concatenate([tex, hatch, white], 0)

def white_uv(shape, n):
    H_, W_ = shape[:2]
    return np.tile([[W_ / 2, H_ - 8]], (n, 1)).astype(float)

def hatch_uv(shape, u, v):   # u, v in 0..1 along wall length / height
    H_, W_ = shape[:2]
    tex_h = H_ - 96 - 16
    return np.c_[np.asarray(u) * (W_ - 1), tex_h + 2 + np.asarray(v) * 92]

_ATLAS_SHAPE = {}
def add_skirt(b, xs, ys, zt, zfloor, alpha, xform=None, shade=None):
    shade = (0.86 if DAYMODE else 0.30) if shade is None else shade
    n = len(xs)
    V = np.r_[np.c_[xs, ys, zt], np.c_[xs, ys, np.full(n, zfloor)]]
    i = np.arange(n - 1)
    T = np.r_[np.c_[i, i + 1, i + 1 + n], np.c_[i, i + 1 + n, i + n]]
    UV = np.tile([[2.0, 2.0]], (2 * n, 1))   # replaced by caller-specific white uv below
    RGBA = np.tile([shade, shade, shade * 0.97, alpha], (2 * n, 1))
    if xform is not None: V = xform(V)
    b.add(V, T, UV, RGBA)
    b.UV[-1] = None   # mark: needs white uv (resolved in Batch.draw via fix_white)

def fix_white(b, shape):
    for k in range(len(b.UV)):
        if b.UV[k] is None: b.UV[k] = white_uv(shape, len(b.P[k]))

def add_wall(b, shape, xs, ys, zb, zt, alpha=0.35, tint=None):
    """Vertical translucent hatched wall along the polyline (xs, ys) from zb to zt (arrays)."""
    tint = ((0.30, 0.29, 0.27) if DAYMODE else (0.93, 0.90, 0.85)) if tint is None else tint
    n = len(xs)
    V = np.r_[np.c_[xs, ys, zb], np.c_[xs, ys, zt]]
    i = np.arange(n - 1)
    T = np.r_[np.c_[i, i + 1, i + 1 + n], np.c_[i, i + 1 + n, i + n]]
    seg = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]
    u = seg / max(seg[-1], 1e-6) * min(1.0, seg[-1] / 2.2 + 0.05)
    UV = np.r_[hatch_uv(shape, u, np.zeros(n)), hatch_uv(shape, u, np.ones(n))]
    RGBA = np.tile([tint[0], tint[1], tint[2], alpha], (2 * n, 1))
    b.add(V, T, UV, RGBA)

# ======================================================================== visibility
def visible(cam, P, hfun, dom=(-1, 1, -1, 1), eps=0.012, n=40):
    """P (m,3). Returns alpha 0..1 per point: 0 if the heightfield blocks the ray to the eye."""
    P = np.asarray(P, float)
    if len(P) == 0: return np.zeros(0)
    tau = np.linspace(0.015, 0.9, n)
    Q = P[:, None, :] + (cam.eye[None, None, :] - P[:, None, :]) * tau[None, :, None]
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    inside = (x >= dom[0]) & (x <= dom[1]) & (y >= dom[2]) & (y <= dom[3])
    hz = hfun(np.clip(x, dom[0], dom[1]), np.clip(y, dom[2], dom[3]))
    block = inside & (hz > z + eps)
    return np.where(block.any(1), 0.0, 1.0)

# ======================================================================== SCHEMATIC terrain
class Terrain:
    ZS = 0.30
    TW = 1500
    def __init__(self):
        self.zfloor = -0.75 * self.ZS - 0.08
        u = np.linspace(-1, 1, self.TW); v = np.linspace(1, -1, self.TW)
        UU, VV = np.meshgrid(u, v)
        Hh = TR.h(UU, VV)
        tex = height_texture(Hh, -0.6, 2.3, 0.1, 0.5, line_w=1.5).astype(float)
        inf = (UU < TR.wall_x(VV))[..., None]
        tex[..., :3] = np.where(inf, tex[..., :3] * 0.45, tex[..., :3])
        self.base = tex.astype(np.uint8)
        self.atlas = atlas_with_extras(self.base)
        self.base_img = img_of(self.atlas)
    def hw(self, x, y): return TR.h(x, y) * self.ZS
    def uv(self, x, y):
        return np.c_[(np.asarray(x) + 1) / 2 * (self.TW - 1), (1 - (np.asarray(y) + 1) / 2) * (self.TW - 1)]
    def tex_with(self, draw_fn):
        """Per-frame texture: base + overlay drawn in texture pixel space by draw_fn(canvas, uvmap)."""
        if draw_fn is None: return self.base_img
        s = skia.Surface(self.atlas.shape[1], self.atlas.shape[0])
        with s as c:
            c.drawImage(self.base_img, 0, 0)
            draw_fn(c, lambda xy: self.uv(np.asarray(xy)[:, 0], np.asarray(xy)[:, 1]))
        return s.makeImageSnapshot()
    def add_mesh(self, b, rise=1.0, n=96, alpha=1.0):
        xs = np.linspace(-1, 1, n); ys = np.linspace(-1, 1, n)
        XX, YY = np.meshgrid(xs, ys)
        Hh = TR.h(XX, YY)
        Z = (Hh * rise + 0.6 * (1 - rise)) * self.ZS
        V, T, N = grid_mesh(xs, ys, Z)
        UV = self.uv(V[:, 0], V[:, 1])
        sh = shade_normals(N)
        b.add(V, T, UV, np.c_[sh, sh, sh, np.full_like(sh, alpha)])
        for edge in range(4):
            if edge == 0: ex, ey = xs, np.full(n, -1.0)
            elif edge == 1: ex, ey = xs, np.full(n, 1.0)
            elif edge == 2: ex, ey = np.full(n, -1.0), ys
            else: ex, ey = np.full(n, 1.0), ys
            zt = (TR.h(ex, ey) * rise + 0.6 * (1 - rise)) * self.ZS
            add_skirt(b, ex, ey, zt, self.zfloor, alpha)
    def add_walls(self, b, k=1.0, fence=1.0):
        if k > 0:
            Y = np.linspace(-1, 1, 60); X = TR.wall_x(Y)
            zb = TR.h(X, Y) * self.ZS
            add_wall(b, self.atlas.shape, X, Y, zb, zb + 0.30 * k, alpha=0.30 * min(1, k * 2))
        if fence > 0:
            for (x0, y0, x1, y1) in ((-1, 1, 1, 1), (1, 1, 1, -1), (-1, -1, 1, -1), (-1, -1, -1, 1)):
                X = np.linspace(x0, x1, 40); Y = np.linspace(y0, y1, 40)
                zb = TR.h(X, Y) * self.ZS
                add_wall(b, self.atlas.shape, X, Y, zb, zb + 0.10 * fence, alpha=0.22 * fence)

def path3(hw, xy, lift=0.012):
    xy = np.asarray(xy, float)
    return np.c_[xy[:, 0], xy[:, 1], hw(xy[:, 0], xy[:, 1]) + lift]
