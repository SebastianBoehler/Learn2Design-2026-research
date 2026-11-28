import numpy as np
import jax
import jax.numpy as jnp
import time


def search(ctx):
    dim = ctx.dim
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = np.maximum(ub - lb, 1e-9)
    tmk = np.asarray(ctx.tuning_mask)
    if tmk.dtype != bool:
        m = np.zeros(dim, bool)
        m[tmk.astype(int)] = True
        tmk = m
    rng = ctx.rng

    def clipx(X):
        return np.clip(X, lb, ub)

    def snap(X):
        X = clipx(np.array(X, float))
        t = X[:, tmk]
        r = np.round(t / 180.0) * 180.0
        t = np.where(np.abs(t - r) < 30.0, r, t)
        X[:, tmk] = t
        return clipx(X)

    def ev(X):
        X = np.asarray(X, float)
        n = len(X)
        pad = (-n) % 64
        if pad:
            X = np.concatenate([X, X[rng.integers(0, n, pad)]], 0)
        f, g = ctx.eval_x(X)
        f = np.nan_to_num(np.asarray(f), nan=1e9, posinf=1e9)
        return f[:n]

    def refine(X, steps):
        n = len(X)
        pad = (-n) % 64
        Xp = X if not pad else np.concatenate([X, X[rng.integers(0, n, pad)]], 0)
        z = np.asarray(ctx.to_z(Xp), float)
        m = np.zeros_like(z)
        v = np.zeros_like(z)
        bm = np.full(len(z), 1e18)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ctx.eval_z(z)
            f = np.nan_to_num(np.asarray(f), nan=1e9, posinf=1e9)
            g = np.nan_to_num(np.asarray(g))
            imp = f < bm
            bm = np.where(imp, f, bm)
            bz[imp] = z[imp]
            m, v, d = ctx.adam(m, v, g, s)
            z = z - ctx.lr(s, steps) * np.asarray(d)
        return np.asarray(ctx.to_x(bz))[:n], bm[:n]

    # ---------- data ----------
    T = np.asarray(ctx.transplant_all(), float)
    T = np.nan_to_num(T)
    lib = ctx.library
    try:
        L = np.array([e["loss"] for e in lib], float)
        if len(L) != len(T):
            L = np.zeros(len(T))
    except Exception:
        L = np.zeros(len(T))
    T = snap(T)
    U_lib = np.clip((T - lb) / span, 0, 1)

    # ---------- VAE ----------
    H, Z = 256, 16

    def init(key):
        ks = jax.random.split(key, 5)
        def lin(k, i, o):
            return (jax.random.normal(k, (i, o)) * np.sqrt(1.0 / i), jnp.zeros(o))
        return {"e1": lin(ks[0], dim, H), "mu": lin(ks[1], H, Z), "lv": lin(ks[2], H, Z),
                "d1": lin(ks[3], Z, H), "d2": lin(ks[4], H, H),
                "d3": (jnp.zeros((H, dim)), jnp.zeros(dim))}

    def enc(p, u):
        h = jnp.tanh(u @ p["e1"][0] + p["e1"][1])
        return h @ p["mu"][0] + p["mu"][1], h @ p["lv"][0] + p["lv"][1]

    def dec(p, z):
        h = jnp.tanh(z @ p["d1"][0] + p["d1"][1])
        h = jnp.tanh(h @ p["d2"][0] + p["d2"][1])
        return jax.nn.sigmoid(h @ p["d3"][0] + p["d3"][1])

    def loss_fn(p, u, key):
        mu, lv = enc(p, u)
        z = mu + jnp.exp(0.5 * lv) * jax.random.normal(key, mu.shape)
        r = dec(p, z)
        rec = jnp.mean(jnp.sum((r - u) ** 2, -1))
        kl = jnp.mean(-0.5 * jnp.sum(1 + lv - mu ** 2 - jnp.exp(lv), -1))
        return rec * 20.0 + 0.05 * kl

    @jax.jit
    def step(p, mo, ve, u, key, t):
        l, g = jax.value_and_grad(loss_fn)(p, u, key)
        mo = jax.tree_util.tree_map(lambda a, b: 0.9 * a + 0.1 * b, mo, g)
        ve = jax.tree_util.tree_map(lambda a, b: 0.999 * a + 0.001 * b * b, ve, g)
        p = jax.tree_util.tree_map(
            lambda w, a, b: w - 2e-3 * (a / (1 - 0.9 ** t)) / (jnp.sqrt(b / (1 - 0.999 ** t)) + 1e-8),
            p, mo, ve)
        return p, mo, ve, l

    state = {"p": init(jax.random.PRNGKey(int(rng.integers(1 << 30)))), "t": 0}
    state["m"] = jax.tree_util.tree_map(jnp.zeros_like, state["p"])
    state["v"] = jax.tree_util.tree_map(jnp.zeros_like, state["p"])

    def fit(U, w, steps, B=256):
        w = np.asarray(w, float)
        w = w / w.sum()
        for _ in range(steps):
            idx = rng.choice(len(U), size=B, p=w)
            state["t"] += 1
            key = jax.random.PRNGKey(int(rng.integers(1 << 30)))
            state["p"], state["m"], state["v"], _l = step(
                state["p"], state["m"], state["v"], jnp.asarray(U[idx], jnp.float32),
                key, float(state["t"]))

    def weights(Ls):
        Ls = np.asarray(Ls, float)
        if Ls.std() < 1e-9:
            return np.ones(len(Ls))
        tau = 0.5 * Ls.std() + 1e-3
        w = np.exp(-(Ls - Ls.min()) / tau)
        return 0.8 * w / w.sum() + 0.2 / len(w)

    def sample(n, elites_U):
        p = state["p"]
        out = []
        n1 = n if elites_U is None else n // 2
        sig = rng.choice([0.6, 1.0, 1.4], size=(n1, 1))
        zs = rng.standard_normal((n1, Z)) * sig
        out.append(np.asarray(dec(p, jnp.asarray(zs, jnp.float32))))
        if elites_U is not None:
            n2 = n - n1
            e = elites_U[rng.integers(0, len(elites_U), n2)]
            mu, lv = enc(p, jnp.asarray(e, jnp.float32))
            zs = np.asarray(mu) + rng.choice([0.15, 0.3, 0.5], size=(n2, 1)) * rng.standard_normal((n2, Z))
            out.append(np.asarray(dec(p, jnp.asarray(zs, jnp.float32))))
        U = np.concatenate(out, 0).astype(float)
        return snap(lb + span * U)

    # ---------- initial fit ----------
    fit(U_lib, weights(L), 1200)
    ctx.log("vae fit", ctx.elapsed())

    # initial elites: best donors by true loss
    order = np.argsort(L)[:128]
    X0 = T[order]
    f0 = ev(X0)
    pool_X, pool_f = X0, f0

    reserve = 260.0
    rnd = 0
    while ctx.remaining() > reserve:
        rnd += 1
        ok = pool_f < 1000
        eU = None
        if ok.sum() >= 8:
            top = np.argsort(pool_f)[:64]
            eU = np.clip((pool_X[top] - lb) / span, 0, 1)
        C = sample(1024, eU)
        fc = ev(C)
        sel = np.argsort(fc)[:128]
        Xr, fr = refine(C[sel], 60)
        pool_X = np.concatenate([pool_X, Xr], 0)
        pool_f = np.concatenate([pool_f, fr], 0)
        keep = np.argsort(pool_f)[:256]
        pool_X, pool_f = pool_X[keep], pool_f[keep]
        ctx.log("round", rnd, "best pool", float(pool_f.min()), "t", ctx.elapsed())
        # refit: library plus elites (feasible, weighted by merit)
        good = pool_f < 1000
        if good.sum() >= 16:
            Ue = np.clip((pool_X[good] - lb) / span, 0, 1)
            Ua = np.concatenate([U_lib, Ue, Ue], 0)
            La = np.concatenate([L, pool_f[good], pool_f[good]], 0)
            fit(Ua, weights(La), 400)

    # ---------- final polish ----------
    top = np.argsort(pool_f)[:64]
    X = pool_X[top]
    while True:
        rem = ctx.remaining()
        steps = max(30, int((rem - 3.0) / 0.37))
        X, fb = refine(X, steps)
        X = np.asarray(X)
