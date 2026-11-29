"""HX4 frame: the agent writes only rep2-long's global/explore stage, `explore(ctx, S)`; everything else is rep2-long
(HX1 replicate 2, c4e591e3...) verbatim. Protocol: docs/research/2026-11-28-hx4-protocol.md.

assemble(explore_code) -> the complete candidate module: the agent's code, then FRAME (rep2-long's setup, a commit
deadline guard, and rep2-long's lines 95-114: full-fidelity commit step, long 10-frequency Adam with one full step in
24 and the 100 s refresh). BASE_EXPLORE is rep2-long's own global stage (lines 16-95) in this form; the assembled base
makes the same evaluation calls in the same order as rep2-long (lab/tests/test_hx4.py).
"""
import ast
import hashlib
from pathlib import Path

F2 = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2"
REP2 = F2 / "data/hx1-20261126/cands/followup/rep2-long.py"
REP2_SHA = "c4e591e349e3e57a912dfb15d4aff514d2653113098b59008e1f5c111fc81dc0"
COMMIT_MAX = 0.75  # explore() must return by this fraction of the budget (else no tail runs)
ROWS = 64
DIAG_COLS = ("feasible", "n_hard_at_limit", "max_hard_MW", "n_gt_1MW", "n_soft_at_limit", "legs_gt3MW", "legs_gt1MW",
             "series3", "lock_frac")

FRAME = f'''
# ===== HX4 frozen frame (not written by the agent): rep2-long setup and everything after its global stage =====
class HX4CommitDeadline(BaseException):
    pass


HX4_DIAG_COLS = ("feasible", "n_hard_at_limit", "max_hard_MW", "n_gt_1MW", "n_soft_at_limit", "legs_gt3MW",
                 "legs_gt1MW", "series3", "lock_frac")
HX4_DIAG = {{}}  # deviation v3: replaced by the donor power table when the module is assembled


class HX4Setup:
    def __init__(self, ctx, T0, total, lr_now):
        self.T0, self.total, self.lr_now = T0, total, lr_now
        self.lb = np.asarray(ctx.lb, float)
        self.ub = np.asarray(ctx.ub, float)
        self.span = self.ub - self.lb
        self.tm = np.asarray(ctx.tuning_mask, bool)
        self.rng = ctx.rng
        self.eps = np.where(self.tm, 2e-7, 1e-6)
        self.lo = self.lb + self.eps * self.span
        self.hi = self.ub - self.eps * self.span
        self.rows = {ROWS}
        self.commit_max = {COMMIT_MAX}
        self.diag_cols = HX4_DIAG_COLS
        self.donor_diag = [HX4_DIAG.get(str(e.get("topology")) + "|" + "%.6f" % float(e.get("loss", 0.0)))
                           for e in ctx.library]


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    rng = ctx.rng

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    S = HX4Setup(ctx, T0, total, lr_now)
    deadline = T0 + {COMMIT_MAX} * total
    ez, el = ctx.eval_z, ctx.eval_z_lowfi

    def guard(fn):
        def g(*a, **k):
            if ctx.elapsed() > deadline:
                raise HX4CommitDeadline()
            return fn(*a, **k)
        return g

    ctx.eval_z, ctx.eval_z_lowfi = guard(ez), guard(el)
    try:
        st = explore(ctx, S)
    except HX4CommitDeadline:
        ctx.log("HX4 commit deadline missed at", round((ctx.elapsed() - T0) / total, 3))
        return
    finally:
        ctx.eval_z, ctx.eval_z_lowfi = ez, el

    z = np.nan_to_num(np.asarray(st["z"], float))
    n = z.shape[0]
    m = np.asarray(st["m"], float) if st.get("m") is not None else np.zeros_like(z)
    v = np.asarray(st["v"], float) if st.get("v") is not None else np.zeros_like(z)
    bestlow = np.asarray(st["bestlow"], float) if st.get("bestlow") is not None else np.full(n, 1e9)
    s = int(st.get("s", 0))
    use_low = bool(st.get("use_low", True))
    if n > {ROWS}:
        o = np.argsort(bestlow, kind="stable")[:{ROWS}]
        z, m, v, bestlow = z[o], m[o], v[o], bestlow[o]
    elif n < {ROWS}:
        o = np.arange({ROWS}) % n
        z, m, v, bestlow = z[o], m[o], v[o], bestlow[o]
    best = np.full(z.shape[0], 1e9)
    ctx.log("HX4 commit", n, "rows at frac", round((ctx.elapsed() - T0) / total, 3), "t", round(ctx.elapsed() - T0, 1))

    def step_rows(lowfi):
        nonlocal z, m, v, s, best, bestlow
        s += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            if lowfi:
                f, g = ctx.eval_z_lowfi(z[i:i + 64], 10)
            else:
                f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.concatenate(fs)
        f = np.where(np.isfinite(f), f, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        if lowfi:
            bestlow = np.minimum(bestlow, f)
        else:
            best = np.minimum(best, f)
            bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    best[:] = 1e9
    step_rows(False)
    ctx.log("cut to 64, full merit", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        step_rows(use_low and (k % 24 != 0) and ctx.remaining() > 30.0)
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))
'''

BASE_EXPLORE = '''import numpy as np


def explore(ctx, S):
    """rep2-long's global stage, verbatim: screen every deduplicated lock-snapped transplant on the 10-frequency
    grid (Adam, up to 30 steps until 30 % of the budget), cut to 192, descend (up to 60 steps until 38 %), cut to 64."""
    lo, hi, tm, lr_now = S.lo, S.hi, S.tm, S.lr_now
    X0 = np.asarray(ctx.transplant_all(), float).copy()
    N0 = X0.shape[0]
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(N0):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    XU = X0[np.array(keep)]
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        XU = np.concatenate([XU, XU[np.arange(r) % nU]], 0)

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    bestlow = np.full(z.shape[0], 1e9)   # low-fidelity running best

    use_low = True
    tc = ctx.elapsed()
    try:
        ctx.eval_z_lowfi(z[:64], 10)
        ctx.log("lowfi compile seconds", round(ctx.elapsed() - tc, 1))
    except Exception:
        use_low = False

    def step_rows(lowfi):
        nonlocal z, m, v, s, bestlow
        s += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            if lowfi:
                f, g = ctx.eval_z_lowfi(z[i:i + 64], 10)
            else:
                f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.concatenate(fs)
        f = np.where(np.isfinite(f), f, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    def cut(k, key):
        nonlocal z, m, v, bestlow
        o = np.argsort(key)[:k]
        z, m, v, bestlow = z[o], m[o], v[o], bestlow[o]

    # probe all rows
    for _ in range(30):
        if ctx.elapsed() > S.T0 + 0.30 * S.total:
            break
        step_rows(use_low)
    cut(192, bestlow)
    ctx.log("probe done", float(bestlow.min()), "t", round(ctx.elapsed() - S.T0, 1))

    for _ in range(60):
        if ctx.elapsed() > S.T0 + 0.38 * S.total:
            break
        step_rows(use_low)
    cut(64, bestlow)
    return dict(z=z, m=m, v=v, s=s, bestlow=bestlow, use_low=use_low)
'''

RESERVED = {"search", "prepare", "HX4CommitDeadline", "HX4Setup"}


def check_explore(code):
    """None if the agent's code may be assembled, else a one-line reason (the sandbox check runs on the result)."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"syntax error: {e}"
    names = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))}
    names |= {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    bad = sorted(names & RESERVED)
    if bad:
        return f"defines frozen frame names: {', '.join(bad)} (write only explore(ctx, S) and helpers)"
    if "explore" not in names:
        return "no top-level function explore(ctx, S)"
    return None


PLACEHOLDER = "HX4_DIAG = {}  # deviation v3: replaced by the donor power table when the module is assembled"
TABLE = F2 / "data/hx4-20261128/donor-diag-table.json"


def assemble(explore_code, with_table=False):
    """with_table (deviation v3, rounds >= 32): embed the donor power table (lab/hx4/donor_diag.py) in the frame."""
    code = explore_code.rstrip() + "\n"
    if "import numpy as np" not in code:
        code = "import numpy as np\n" + code
    fr = FRAME.lstrip("\n")
    if with_table:
        import json
        tab = json.loads(TABLE.read_text())
        assert tuple(tab["columns"]) == DIAG_COLS, tab["columns"]
        fr = fr.replace(PLACEHOLDER, "HX4_DIAG = " + repr(tab["rows"]))
    return code + "\n" + fr


def rep2_code():
    code = REP2.read_text()
    assert hashlib.sha256(code.encode()).hexdigest() == REP2_SHA, "rep2-long changed"
    return code
