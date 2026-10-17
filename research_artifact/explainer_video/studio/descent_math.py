"""Numbers behind the "where does the direction come from" scenes (chapter 12, 13). Pure numpy, seeded, no data files.
Everything here is a worked toy (MATH / SCHEMATIC): a 1-D loss, a 2-D bowl, a narrow canyon, random-direction statistics."""
import numpy as np

# ---- one knob, one slope (scene `nudge`) -------------------------------------------------------------------------
def f1(u):
    return 0.14 + 1.9 * (u - 0.62) ** 2 + 0.10 * np.sin(6 * u)

def df1(u, h=1e-5):
    return (f1(u + h) - f1(u - h)) / (2 * h)

U_MIN = float(np.linspace(0, 1, 4001)[np.argmin(f1(np.linspace(0, 1, 4001)))])
NUDGE = 0.07

# ---- two knobs, one arrow (scene `stack`) ------------------------------------------------------------------------
_th = np.deg2rad(32)
_R = np.array([[np.cos(_th), -np.sin(_th)], [np.sin(_th), np.cos(_th)]])
A2 = _R @ np.diag([1.0, 0.30]) @ _R.T
P0 = np.array([-1.0, 1.5])

def L2(p): return 0.5 * p @ A2 @ p
def g2(p): return A2 @ p

def bowl_path(lr=0.9, n=7):
    p = P0.copy(); out = [p.copy()]
    for _ in range(n): p = p - lr * g2(p); out.append(p.copy())
    return np.array(out)

# ---- random directions in N dimensions (scene `randomdir`) ---------------------------------------------------------
def alignment(n, m=30000, seed=5):
    """cosine between a random unit step and the (fixed) downhill direction, in n dimensions."""
    r = np.random.default_rng(seed + n).normal(size=(m, n))
    return r[:, 0] / np.linalg.norm(r, axis=1)

ALIGN = {n: alignment(n) for n in (2, 20, 200)}
ALIGN_STD = {n: float(v.std()) for n, v in ALIGN.items()}      # = 1/sqrt(n)
BINS = np.linspace(-1, 1, 41)
ALIGN_HIST = {n: np.histogram(v, BINS, density=True)[0] for n, v in ALIGN.items()}

# ---- learning rate on f = u^2 (scene `rate`) ----------------------------------------------------------------------
def lr_run(lr, n, u0=1.0):
    u = [u0]
    for _ in range(n): u.append(u[-1] - lr * 2 * u[-1])
    return np.array(u)

LR_CASES = [('too small', 0.04, 12), ('too big', 1.08, 5), ('about right', 0.35, 6)]

# ---- narrow canyon: plain steps vs momentum (scene `canyon`) -------------------------------------------------------
_phi = np.deg2rad(-18)
_d = np.array([np.cos(_phi), np.sin(_phi)]); _n = np.array([-np.sin(_phi), np.cos(_phi)])
AC = 1.0 * np.outer(_n, _n) + 0.02 * np.outer(_d, _d)
PC0 = -3.1 * _d + 0.95 * _n

def LC(p): return 0.5 * p @ AC @ p

def canyon_gd(lr=1.8, n=40):
    p = PC0.copy(); out = [p.copy()]
    for _ in range(n): p = p - lr * (AC @ p); out.append(p.copy())
    return np.array(out)

def canyon_mom(lr=0.8, beta=0.8, n=40):
    p = PC0.copy(); v = 0 * p; out = [p.copy()]
    for _ in range(n): v = beta * v - lr * (AC @ p); p = p + v; out.append(p.copy())
    return np.array(out)

CANYON_GD, CANYON_MOM = canyon_gd(), canyon_mom()

if __name__ == '__main__':
    print('u_min', U_MIN, 'std', ALIGN_STD, 'bowl L(P0)', L2(P0))
    print('canyon along-axis progress after 40 steps: gd', float(CANYON_GD[-1] @ _d), 'mom', float(CANYON_MOM[-1] @ _d), 'start', float(PC0 @ _d))
