import numpy as np
import jax
import jax.numpy as jnp


def search(ctx):
    D = ctx.dim
    lb = np.asarray(ctx.lb, dtype=np.float64)
    ub = np.asarray(ctx.ub, dtype=np.float64)
    span = np.maximum(ub - lb, 1e-12)
    tm = np.asarray(ctx.tuning_mask).astype(bool)
    ZC = 14.0
    rng = ctx.rng

    def clipz(z):
        return np.clip(z, -ZC, ZC)

    def x_to_z(X):
        Z = ctx.to_z(X)
        Z = np.nan_to_num(np.asarray(Z, dtype=np.float64), nan=0.0, posinf=ZC, neginf=-ZC)
        return clipz(Z)

    def snap(X):
        X = np.array(X, dtype=np.float64)
        sg = np.where(X[:, tm] >= 0, 1.0, -1.0)
        X[:, tm] = np.where(sg > 0, ub[tm], lb[tm])
        return X

    def pad64(Z):
        n = Z.shape[0]
        r = (-n) % 64
        if r:
            Z = np.concatenate([Z, Z[rng.integers(0, n, r)]], 0)
        return Z

    def eval_all(Z):
        n = Z.shape[0]
        Zp = pad64(Z)
        out = []
        for i in range(0, Zp.shape[0], 64):
            f, _ = ctx.eval_z(Zp[i:i + 64])
            out.append(np.asarray(f))
        return np.concatenate(out)[:n]

    def refine(Z, steps):
        Z = clipz(np.array(Z, dtype=np.float64))
        n = Z.shape[0]
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        bestf = np.full(n, np.inf)
        bestz = Z.copy()
        for s in range(1, steps + 1):
            f, g = ctx.eval_z(Z)
            f = np.asarray(f)
            g = np.nan_to_num(np.asarray(g, dtype=np.float64))
            imp = f < bestf
            bestf = np.where(imp, f, bestf)
            bestz[imp] = Z[imp]
            g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            Z = clipz(Z - ctx.lr(s, steps) * np.asarray(d))
        return bestz, bestf

    def halving(Z, sched):
        Zc = Z
        fc = None
        for steps, keep in sched:
            Zc, fc = refine(Zc, steps)
            k = max(64, (int(len(Zc) * keep) // 64) * 64)
            if k < len(Zc):
                o = np.argsort(fc)[:k]
                keepz, keepf = Zc[o], fc[o]
                # record dropped rows too
                archive_add(Zc, fc)
                Zc = keepz
            else:
                archive_add(Zc, fc)
        return Zc, fc

    A_X = []
    A_F = []

    def archive_add(Z, f):
        X = np.asarray(ctx.to_x(Z), dtype=np.float64)
        for xi, fi in zip(X, f):
            if np.isfinite(fi) and fi < 500:
                A_X.append(xi)
                A_F.append(float(fi))

    # ---- VAE ----
    L = 16
    H = 256

    def feat(X):
        X = np.asarray(X, dtype=np.float64)
        u = (X - lb) / span
        sg = np.where(X >= 0, 1.0, -1.0)
        return np.where(tm, sg, 2 * u - 1).astype(np.float32)

    tmj = jnp.asarray(tm)

    def init(key):
        k = jax.random.split(key, 4)
        def lin(kk, i, o):
            return (jax.random.normal(kk, (i, o)) * (1.0 / np.sqrt(i)), jnp.zeros(o))
        return {"e1": lin(k[0], D, H), "e2": lin(k[1], H, 2 * L),
                "d1": lin(k[2], L, H), "d2": lin(k[3], H, D)}

    def enc(p, x):
        h = jnp.tanh(x @ p["e1"][0] + p["e1"][1])
        o = h @ p["e2"][0] + p["e2"][1]
        return o[:, :L], o[:, L:]

    def dec(p, z):
        h = jnp.tanh(z @ p["d1"][0] + p["d1"][1])
        return h @ p["d2"][0] + p["d2"][1]

    def loss(p, x, key):
        mu, lv = enc(p, x)
        lv = jnp.clip(lv, -8, 4)
        z = mu + jnp.exp(0.5 * lv) * jax.random.normal(key, mu.shape)
        out = dec(p, z)
        rec_c = jnp.sum(jnp.where(tmj, 0.0, (out - x) ** 2), -1)
        rec_t = jnp.sum(jnp.where(tmj, jax.nn.softplus(-x * out), 0.0), -1)
        kl = -0.5 * jnp.sum(1 + lv - mu ** 2 - jnp.exp(lv), -1)
        return jnp.mean(rec_c + rec_t + 0.05 * kl)

    @jax.jit
    def step(p, mo, ve, x, key, t):
        l, g = jax.value_and_grad(loss)(p, x, key)
        mo = jax.tree_util.tree_map(lambda a, b: 0.9 * a + 0.1 * b, mo, g)
        ve = jax.tree_util.tree_map(lambda a, b: 0.999 * a + 0.001 * b * b, ve, g)
        p = jax.tree_util.tree_map(
            lambda w, a, b: w - 2e-3 * (a / (1 - 0.9 ** t)) / (jnp.sqrt(b / (1 - 0.999 ** t)) + 1e-8),
            p, mo, ve)
        return p, mo, ve, l

    enc_j = jax.jit(enc)
    dec_j = jax.jit(dec)
    seed = int(rng.integers(0, 2 ** 31 - 1))
    key = jax.random.PRNGKey(seed)
    params = init(key)

    def train(params, X, F, iters):
        F = np.asarray(F)
        w = np.exp(-(F - F.min()) / 0.15)
        w = w / w.sum()
        feats = feat(X)
        mo = jax.tree_util.tree_map(jnp.zeros_like, params)
        ve = jax.tree_util.tree_map(jnp.zeros_like, params)
        kk = jax.random.PRNGKey(int(rng.integers(0, 2 ** 31 - 1)))
        for t in range(1, iters + 1):
            idx = rng.choice(len(F), size=128, p=w)
            kk, sub = jax.random.split(kk)
            params, mo, ve, l = step(params, mo, ve, jnp.asarray(feats[idx]), sub, float(t))
        return params, feats, w

    def decode_to_Z(params, lat, jitter):
        out = np.asarray(dec_j(params, jnp.asarray(lat.astype(np.float32))), dtype=np.float64)
        u = np.clip((out + 1) / 2, 0.002, 0.998)
        u = np.clip(u + rng.normal(0, jitter, u.shape), 0.002, 0.998)
        X = lb + span * u
        pt = 1 / (1 + np.exp(-np.clip(out, -30, 30)))
        sg = rng.random(out.shape) < pt
        X[:, tm] = np.where(sg[:, tm], ub[tm], lb[tm])
        return x_to_z(X)

    # ---- stage A: library ----
    try:
        lib = np.asarray(ctx.transplant_all(), dtype=np.float64)
    except Exception:
        lib = np.asarray([ctx.transplant(e) for e in ctx.library], dtype=np.float64)
    Xs = snap(lib)
    Zs = x_to_z(Xs)
    f0 = eval_all(Zs)
    archive_add(Zs, f0)
    order = np.argsort(f0)
    top = Zs[order[:256]]
    sched_A = [(40, 0.5), (100, 0.5)]
    halving(top, sched_A)
    ctx.log("stage A done", ctx.best()[0])

    sched_B = [(40, 0.25), (120, 1.0)]
    rnd = 0
    while True:
        rnd += 1
        AX = np.array(A_X)
        AF = np.array(A_F)
        if len(AF) > 3000:
            o = np.argsort(AF)[:3000]
            AX, AF = AX[o], AF[o]
        params, feats, w = train(params, AX, AF, 400)
        # prior samples
        T = rng.uniform(0.7, 1.2, (128, 1))
        lat1 = rng.normal(0, 1, (128, L)) * T
        Z1 = decode_to_Z(params, lat1, 0.01)
        # elite-perturbed samples
        el = np.argsort(AF)[:min(64, len(AF))]
        mu, _ = enc_j(params, jnp.asarray(feats[el]))
        mu = np.asarray(mu, dtype=np.float64)
        pick = rng.integers(0, len(el), 128)
        lat2 = mu[pick] + rng.normal(0, 0.4, (128, L))
        Z2 = decode_to_Z(params, lat2, 0.01)
        Zb = np.concatenate([Z1, Z2], 0)
        halving(Zb, sched_B)
        ctx.log("round", rnd, ctx.best()[0])
