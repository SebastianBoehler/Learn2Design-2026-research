"""F2 synthetic market with a planted optimum (transfer testbed, Oct 20, 2026).

Generative process (numpy, deterministic given seeds):
  * S observed exogenous signals z[s, t] ~ N(0, 1) i.i.d. (think order-flow imbalance, news scores).
  * A assets. Hidden alpha mu[a, t] = sum_s beta[a, s] * (k*_{a,s} conv z_s)[t], where k* is a unit-L2
    Gaussian bump over lags centred on a hidden delay d[a, s] with width w*[a, s]. Most (a, s) pairs are
    inactive (beta = 0): lead-lag relations are sparse.
  * Two-state Markov volatility regime g_t (shared by all assets): next return
    r[a, t+1] = kappa[g_t] * mu[a, t] + sigma[a] * m[g_t] * eps.
  * Observable volatility proxy: EMA (0.94) of squared returns up to t.

Strategy (shared parametrisation over the family, D = 3*A*S + 3*A = 84 for A=4, S=6):
  per (a, s): weight, bump centre (sigmoid to [0, L-1]), bump width (sigmoid to [WMIN, WMAX]);
  per asset: bias, position-smoothing lambda (FIR, K taps), volatility-scaling exponent e.
  target[a, t] = tanh((b_a + sum_s w_as f_as[t]) * vol[a, t] ** -e_a);  pos = FIR-EMA(target, lambda).
Utility per step pnl = sum_a pos r_next - c_a sqrt(dpos^2 + EPS^2) - eta dpos^2 and
J = mean(pnl) - GAMMA/2 var(pnl). Loss = -J (minimised). The true kernel family equals the strategy's
kernel family, so the planted delays/widths are representable; the in-class optimum is found by refining
the planted parameters on a large independent population set (see reference.py).
"""
import json

import numpy as np
import jax
import jax.numpy as jnp

A, S, L, K = 4, 6, 48, 16           # assets, signals, max lag, FIR taps
WMIN, WMAX = 0.6, 4.0               # bump width range (lags)
LAM_MAX, E_MAX = 0.9, 3.0
EPS, GAMMA, VOL_DECAY = 1e-3, 0.1, 0.94
BURN = L + K + 64
NSLOT = A * S
D = 3 * NSLOT + 3 * A
FAMILY = dict(family_seed=2026102001, jitter=1.5, p_flip=0.1, p_sign=0.1, ic=(0.06, 0.12),
              n_train=8, horizons=(2048, 3072, 4096), n_test=32, n_pop=64, t_eval=2048)


def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def bump(center, width, xp=np):
    lags = xp.arange(L, dtype=xp.float32)
    k = xp.exp(-0.5 * ((lags - center[..., None]) / width[..., None]) ** 2)
    return k / xp.sqrt(xp.sum(k * k, axis=-1, keepdims=True) + 1e-12)


def draw_instance(instance_seed, family=FAMILY):
    """Instance = one market: archetype (family seed) + per-instance jitter. Returns a JSON-able dict."""
    f = family
    ar = np.random.default_rng(f["family_seed"])
    active0 = np.zeros((A, S), bool)
    for a in range(A):
        active0[a, ar.choice(S, 2, replace=False)] = True
    d0, w0 = ar.uniform(4, L - 8, (A, S)), ar.uniform(1.0, 2.5, (A, S))
    sign0 = ar.choice([-1.0, 1.0], (A, S))
    rng = np.random.default_rng([f["family_seed"], instance_seed])
    active = active0 ^ (rng.random((A, S)) < f["p_flip"])
    for a in range(A):
        if not active[a].any():
            active[a] = active0[a]
    sign = sign0 * np.where(rng.random((A, S)) < f["p_sign"], -1.0, 1.0)
    return dict(
        instance_seed=int(instance_seed), family=json.loads(json.dumps(f)),
        active=active.tolist(), sign=sign.tolist(),
        delay=np.clip(d0 + f["jitter"] * rng.standard_normal((A, S)), 1.0, L - 3.0).tolist(),
        width=np.clip(w0 * np.exp(0.2 * rng.standard_normal((A, S))), WMIN, WMAX).tolist(),
        ic=(rng.uniform(*f["ic"], (A, S)) * active).tolist(),
        sigma=rng.uniform(0.7, 1.4, A).tolist(),
        p_stay=[float(rng.uniform(0.97, 0.995)), float(rng.uniform(0.90, 0.98))],
        vol_mult=[1.0, float(rng.uniform(1.5, 2.5))], kappa=[1.0, float(rng.uniform(0.3, 1.5))],
        cost=rng.uniform(0.005, 0.03, A).tolist(), eta=float(rng.uniform(0.0, 0.02)),
        horizon=int(rng.choice(f["horizons"])))


def simulate(inst, n_paths, T, seed):
    """Paths for one market. Returns float32 arrays z [P,S,n], ret [P,A,T+K] (r_{t+1}), vol [P,A,T+K]."""
    rng = np.random.default_rng([inst["instance_seed"], int(seed)])
    n = T + BURN + 1
    z = rng.standard_normal((n_paths, S, n))
    kstar = bump(np.asarray(inst["delay"]), np.asarray(inst["width"]))           # [A,S,L]
    beta = np.asarray(inst["ic"]) * np.asarray(inst["sign"]) * np.asarray(inst["sigma"])[:, None]
    mu = np.zeros((n_paths, A, n))
    for a in range(A):
        for s in range(S):
            if beta[a, s] != 0.0:
                c = np.apply_along_axis(lambda x: np.convolve(x, kstar[a, s])[:n], 1, z[:, s])
                mu[:, a] += beta[a, s] * c
    p_stay = np.asarray(inst["p_stay"])
    g = np.zeros((n_paths, n), int)
    u = rng.random((n_paths, n))
    for t in range(1, n):
        stay = u[:, t] < p_stay[g[:, t - 1]]
        g[:, t] = np.where(stay, g[:, t - 1], 1 - g[:, t - 1])
    kap, vm = np.asarray(inst["kappa"])[g], np.asarray(inst["vol_mult"])[g]   # [P,n]
    sig = np.asarray(inst["sigma"])[None, :, None]
    r = np.zeros((n_paths, A, n))                                             # r[:,:,t] realised at t
    r[:, :, 1:] = kap[:, None, :-1] * mu[:, :, :-1] + sig * vm[:, None, :-1] * rng.standard_normal((n_paths, A, n - 1))
    v = np.empty_like(r)
    v[:, :, 0] = sig[:, :, 0] ** 2
    for t in range(1, n):
        v[:, :, t] = VOL_DECAY * v[:, :, t - 1] + (1 - VOL_DECAY) * r[:, :, t] ** 2
    t0 = BURN - K                                                             # first feature time
    sl = slice(t0, t0 + T + K)
    return dict(z=z.astype(np.float32), ret=r[:, :, t0 + 1:t0 + 1 + T + K].astype(np.float32),
                vol=np.sqrt(v[:, :, sl]).astype(np.float32), t0=t0, T=T)


def unpack(z):
    """Flat parameter vector (z-space, unconstrained) -> strategy quantities (jnp)."""
    slot = z[:3 * NSLOT].reshape(3, A, S)
    per = z[3 * NSLOT:].reshape(3, A)
    center = (L - 1) * jax.nn.sigmoid(slot[1])
    width = WMIN + (WMAX - WMIN) * jax.nn.sigmoid(slot[2])
    return dict(w=slot[0], center=center, width=width, b=per[0],
                lam=LAM_MAX * jax.nn.sigmoid(per[1]), e=E_MAX * jax.nn.sigmoid(per[2]))


def pack(w, center, width, b, lam, e):
    """Inverse of unpack (numpy), used for the planted parameters."""
    uc = _logit(np.asarray(center) / (L - 1))
    uw = _logit((np.asarray(width) - WMIN) / (WMAX - WMIN))
    slot = np.stack([np.asarray(w, float), uc, uw]).ravel()
    per = np.stack([np.asarray(b, float) * np.ones(A), _logit(np.asarray(lam) / LAM_MAX * np.ones(A)),
                    _logit(np.asarray(e) / E_MAX * np.ones(A))]).ravel()
    return np.concatenate([slot, per]).astype(np.float32)


def random_init(rng, n):
    """Cold-start distribution shared by the cold and random-restart arms."""
    out = np.zeros((n, D), np.float32)
    out[:, :NSLOT] = 0.3 * rng.standard_normal((n, NSLOT))
    out[:, NSLOT:2 * NSLOT] = _logit(rng.uniform(0.02, 0.98, (n, NSLOT)))
    out[:, 2 * NSLOT:3 * NSLOT] = rng.standard_normal((n, NSLOT))
    out[:, 3 * NSLOT + A:] = rng.standard_normal((n, 2 * A))
    return out


def _path_stats(z_path, ret, vol, T, params, inst_c):
    """Sum and sum-of-squares of per-step pnl on one path for one parameter vector."""
    p = unpack(params)
    t0 = BURN - K
    win = jnp.stack([jax.lax.dynamic_slice_in_dim(z_path, t0 - l, T + K, axis=1) for l in range(L)], -1)
    kern = bump(p["center"], p["width"], jnp)                                  # [A,S,L]
    feat = jnp.einsum("stl,asl->ats", win, kern)                               # [A,T+K,S]
    sig = p["b"][:, None] + jnp.einsum("ats,as->at", feat, p["w"])
    tgt = jnp.tanh(sig * vol ** (-p["e"][:, None]))
    k = jnp.arange(K, dtype=jnp.float32)
    taps = (1 - p["lam"][:, None]) * p["lam"][:, None] ** k / (1 - p["lam"][:, None] ** K)   # [A,K]
    pos = sum(taps[:, j:j + 1] * tgt[:, K - 1 - j:K - 1 - j + T + 1] for j in range(K))      # [A,T+1]
    dp = pos[:, 1:] - pos[:, :-1]
    pnl = jnp.sum(pos[:, 1:] * ret[:, K:K + T] - inst_c[:A, None] * jnp.sqrt(dp * dp + EPS ** 2)
                  - inst_c[A] * dp * dp, axis=0)
    return jnp.stack([jnp.sum(pnl), jnp.sum(pnl * pnl)])


def make_objective(inst, data, chunk=4):
    """Returns loss(Z [B,D]) -> [B] (= -J), deterministic given the data. Paths are processed in chunks."""
    T, P = data["T"], data["z"].shape[0]
    chunk = min(chunk, P)
    assert P % chunk == 0
    zs = jnp.asarray(data["z"]).reshape(P // chunk, chunk, *data["z"].shape[1:])
    rs = jnp.asarray(data["ret"][:, :, :T + K]).reshape(P // chunk, chunk, A, T + K)
    vs = jnp.asarray(data["vol"]).reshape(P // chunk, chunk, A, T + K)
    inst_c = jnp.asarray(list(inst["cost"]) + [inst["eta"]], jnp.float32)
    one = lambda zp, rp, vp, prm: _path_stats(zp, rp, vp, T, prm, inst_c)
    per_chunk = jax.vmap(jax.vmap(one, (None, None, None, 0)), (0, 0, 0, None))   # [chunk,B,2]

    def loss(Z):
        tot = jax.lax.map(lambda c: per_chunk(c[0], c[1], c[2], Z).sum(0), (zs, rs, vs)).sum(0)
        n = P * T
        mean, m2 = tot[:, 0] / n, tot[:, 1] / n
        return -(mean - 0.5 * GAMMA * (m2 - mean * mean))
    return loss


def planted(inst):
    """Planted parameters: true delays and widths, weights ~ ic / (GAMMA sigma), smoothing 0.5, e = 1."""
    sig = np.asarray(inst["sigma"])[:, None]
    w = np.asarray(inst["ic"]) * np.asarray(inst["sign"]) / (GAMMA * sig)
    act = np.asarray(inst["active"])
    center = np.where(act, inst["delay"], (L - 1) / 2)
    width = np.where(act, inst["width"], 1.5)
    return pack(w, center, width, 0.0, 0.5, 1.0)


def delay_recovery(z, inst, tol=2.0):
    """Fraction of active pairs whose bump centre is within `tol` lags of the planted delay with the planted
    sign: an exact, overfitting-free measure of basin finding (possible only because the truth is planted)."""
    p = unpack(jnp.asarray(z))
    act = np.asarray(inst["active"])
    ok = (np.abs(np.asarray(p["center"]) - np.asarray(inst["delay"])) <= tol) & \
         (np.sign(np.asarray(p["w"])) == np.asarray(inst["sign"]))
    return float(ok[act].mean())
