"""Tiny 3D engine for the lesson: orbit camera, perspective projection, painter-sorted textured triangles
(skia drawVertices), Lambert lighting with a FIXED world light (lighting does not swim when the camera orbits),
2x supersampled stage for antialiased silhouettes. Pure functions of their inputs (deterministic)."""
import math, functools
import numpy as np
import skia
from core import *

SS = 2  # supersampling factor for the 3D stage

class Camera:
    def __init__(self, az, el, dist, target=(0, 0, 0), fov=28.0, cx=960, cy=540, scale=1.0):
        self.az, self.el, self.dist = az, el, dist
        self.target = np.asarray(target, float)
        a, e = math.radians(az), math.radians(el)
        self.eye = self.target + dist * np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
        f = self.target - self.eye; f /= np.linalg.norm(f)
        r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
        u = np.cross(r, f)
        self.f, self.r, self.u = f, r, u
        self.focal = 540.0 / math.tan(math.radians(fov) / 2) * scale
        self.cx, self.cy = cx, cy

    def project(self, P):
        P = np.asarray(P, float)
        d = P - self.eye
        xc, yc, zc = d @ self.r, d @ self.u, d @ self.f
        zc = np.maximum(zc, 1e-3)
        s = self.focal / zc
        return self.cx + xc * s, self.cy - yc * s, zc

    def p2(self, x, y, z):
        sx, sy, _ = self.project(np.array([[x, y, z]]))
        return float(sx[0]), float(sy[0])

LIGHT = np.array([-0.45, -0.55, 0.70]); LIGHT /= np.linalg.norm(LIGHT)
GRIDLINE = np.array([0.40, 0.39, 0.36]) if DAYMODE else np.array([0.75, 0.73, 0.68])

def shade_normals(N, amb=0.50, diff=0.62):
    lam = np.clip(N @ LIGHT, 0, 1)
    return np.clip(amb + diff * lam, 0, 1)

def grid_mesh(X, Y, Z):
    """X (nx,), Y (ny,), Z (ny, nx) -> vertices (ny*nx,3), tris (m,3), normals (ny*nx,3)."""
    nx, ny = len(X), len(Y)
    XX, YY = np.meshgrid(X, Y)
    V = np.c_[XX.ravel(), YY.ravel(), Z.ravel()]
    idx = np.arange(nx * ny).reshape(ny, nx)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c_ = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
    T = np.r_[np.c_[a, b, c_], np.c_[a, c_, d]]
    # normals from central differences
    dzdx = np.gradient(Z, X, axis=1); dzdy = np.gradient(Z, Y, axis=0)
    N = np.dstack([-dzdx, -dzdy, np.ones_like(Z)]).reshape(-1, 3)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    return V, T, N

class Batch:
    """Collects triangles (3D verts, uv in atlas px, ARGB colors) from several meshes, sorts, draws once."""
    def __init__(self):
        self.P, self.UV, self.C, self.T = [], [], [], []
        self.n = 0
    def add(self, V, T, UV, RGBA):
        """V (n,3); T (m,3) int; UV (n,2) atlas px; RGBA (n,4) floats 0..1 (unpremultiplied)."""
        self.P.append(V); self.UV.append(UV); self.C.append(RGBA); self.T.append(T + self.n); self.n += len(V)
    def draw(self, c, cam, atlas_img, ox=0.0, oy=0.0, k=SS):
        if not self.P: return
        P = np.concatenate(self.P); UV = np.concatenate(self.UV); C = np.concatenate(self.C); T = np.concatenate(self.T)
        sx, sy, zc = cam.project(P)
        depth = zc[T].mean(1)
        T = T[np.argsort(-depth, kind='stable')]
        flat = T.ravel()
        X = (sx[flat] - ox) * k; Yy = (sy[flat] - oy) * k
        pts = [skia.Point(float(a), float(b)) for a, b in zip(X, Yy)]
        uv = UV[flat]
        tex = [skia.Point(float(a), float(b)) for a, b in uv]
        cc = np.clip(C[flat], 0, 1)
        A = (cc[:, 3] * 255 + .5).astype(np.uint32); R = (cc[:, 0] * 255 + .5).astype(np.uint32)
        G = (cc[:, 1] * 255 + .5).astype(np.uint32); B = (cc[:, 2] * 255 + .5).astype(np.uint32)
        cols = ((A << 24) | (R << 16) | (G << 8) | B).tolist()
        v = skia.Vertices.MakeCopy(skia.Vertices.kTriangles_VertexMode, pts, tex, cols)
        sh = atlas_img.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp,
                                  skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        c.drawVertices(v, skia.Paint(Shader=sh, AntiAlias=False), skia.BlendMode.kModulate)

def stage(c, rect, draw_fn):
    """Render draw_fn(canvas, ox, oy, k) on a 2x offscreen surface covering rect=(x0,y0,x1,y1), composite down."""
    x0, y0, x1, y1 = rect
    w, h = int(x1 - x0), int(y1 - y0)
    s = skia.Surface(w * SS, h * SS)
    with s as cc:
        cc.clear(skia.ColorTRANSPARENT)
        draw_fn(cc, x0, y0, SS)
    img = s.makeImageSnapshot()
    c.drawImageRect(img, skia.Rect.MakeXYWH(x0, y0, w, h),
                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))

# ---------------------------------------------------------------- textures
def height_texture(H, zlo, zhi, step, major, tint_below_zero=True, base_lo=(0.20, 0.20, 0.18), base_hi=(0.48, 0.47, 0.44),
                   line_rgb=(0.93, 0.90, 0.85), grid_u=None, grid_v=None, line_w=1.3, tint_full=0.06, tint_max=0.75):
    """H: (TH, TW) height raster (loss units). Returns RGBA uint8 texture: hypsometric fill + AA contour lines.
    Low ground is BRIGHTER (the eye reads bright = good); below zero turns SIGNAL orange (colour rule)."""
    TH, TW = H.shape
    q = np.clip((H - zlo) / (zhi - zlo), 0, 1)[..., None]
    lo, hi = (np.array([0.99, 0.97, 0.93]), np.array([0.72, 0.70, 0.65])) if DAYMODE else (np.array([0.62, 0.60, 0.56]), np.array([0.20, 0.20, 0.19]))
    if DAYMODE: line_rgb = (0.22, 0.21, 0.19)
    rgb = lo * (1 - q) + hi * q
    sig = np.array(SIGNAL) / 255.0
    if tint_below_zero:
        if DAYMODE: tint_max = min(1.0, tint_max * 1.2)
        b = (np.clip(-H / tint_full, 0, 1) ** 0.9)[..., None] * (H < 0)[..., None]
        rgb = rgb * (1 - tint_max * b) + sig * tint_max * b
    gy, gx = np.gradient(H)
    g = np.hypot(gx, gy) + 1e-9
    def lines(stp, w, strength):
        f = H / stp
        d = np.abs(f - np.round(f)) * stp / g          # distance to nearest contour in px
        return np.clip(1 - (d - w * 0.5), 0, 1) * strength
    a1 = lines(step, line_w, 0.55); a2 = lines(major, line_w * 1.6, 0.9)
    al = np.maximum(a1, a2)[..., None]
    lc = np.array(line_rgb)
    lc_img = np.where((H < 0)[..., None], np.array([0.86, 0.30, 0.10]) if DAYMODE else np.array([1.0, 0.80, 0.68]), lc)
    rgb = rgb * (1 - al) + lc_img * al
    if grid_u is not None:
        for u in grid_u:
            ui = int(round(u));
            if 0 <= ui < TW: rgb[:, max(ui - 1, 0):ui + 1] = rgb[:, max(ui - 1, 0):ui + 1] * 0.55 + 0.45 * GRIDLINE
    if grid_v is not None:
        for v in grid_v:
            vi = int(round(v))
            if 0 <= vi < TH: rgb[max(vi - 1, 0):vi + 1, :] = rgb[max(vi - 1, 0):vi + 1, :] * 0.55 + 0.45 * GRIDLINE
    out = np.concatenate([rgb, np.ones_like(rgb[..., :1])], -1)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)

def with_white_strip(tex, strip=16):
    """Append a white strip at the bottom of the atlas (untextured triangles sample it)."""
    TH, TW = tex.shape[:2]
    white = np.full((strip, TW, 4), 255, np.uint8)
    return np.concatenate([tex, white], 0), (TW / 2.0, TH + strip / 2.0)

def img_of(arr):
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType)
