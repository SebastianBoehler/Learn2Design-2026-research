"""GM1 model: conditional flow matching over whole designs, a small set transformer over key tokens (pure JAX + optax).

Each token is one parameter key: the sum of learned embeddings of its role features (lab/gm1/encoding.py), a linear
map of its current two-channel value, the flow time and the design's loss condition. Self-attention over all keys of
the design carries the topology and the joint operating point; the output is the velocity of both channels.
Rectified flow: x_t = (1 - t) x0 + t x1, x0 ~ N(0, I), target x1 - x0; sampling integrates t: 0 -> 1 with Euler.
Loss condition: q = clip(loss, Q_LO, Q_HI) as a scalar, dropped to a null embedding with probability P_NULL so that
sampling can use classifier-free guidance; at sampling q is set to a deep value.
"""
import pickle
from functools import partial
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np
import optax

import encoding as E

Q_LO, Q_HI, P_NULL = -1.0, 0.3, 0.15


def init_params(key, d=128, layers=4, mlp=256):
    ks = iter(jax.random.split(key, 64))
    n = lambda *s: jax.random.normal(next(ks), s) * (1.0 / np.sqrt(s[0]))  # noqa: E731
    p = dict(emb={f: jax.random.normal(next(ks), (E.VOCAB[f] + 1, d)) * 0.02 for f in E.FEATURES},
             val=n(2, d), t1=n(32, d), t2=n(d, d), q=n(16, d), qnull=jnp.zeros(d), out=n(d, 2) * 0.01, ln_g=jnp.ones(d),
             blocks=[])
    for _ in range(layers):
        p['blocks'].append(dict(g1=jnp.ones(d), wqkv=n(d, 3 * d), wo=n(d, d), g2=jnp.ones(d), w1=n(d, mlp), w2=n(mlp, d)))
    return p


def _ln(x, g):
    m = x.mean(-1, keepdims=True)
    return g * (x - m) / jnp.sqrt(((x - m) ** 2).mean(-1, keepdims=True) + 1e-5)


def _fourier(s, n):
    f = jnp.exp(jnp.linspace(0.0, np.log(100.0), n // 2))
    return jnp.concatenate([jnp.sin(s[..., None] * f), jnp.cos(s[..., None] * f)], -1)


def apply(p, feats, mask, xt, t, q, qnull, heads=4):
    """feats (B,T,F) int, mask (B,T) bool, xt (B,T,2), t (B,), q (B,), qnull (B,) bool -> velocity (B,T,2)."""
    h = sum(p['emb'][f][feats[..., i]] for i, f in enumerate(E.FEATURES)) + xt @ p['val']
    te = jax.nn.gelu(_fourier(t * 10.0, 32) @ p['t1']) @ p['t2']
    qe = jnp.where(qnull[:, None], p['qnull'], _fourier((q - Q_LO) / (Q_HI - Q_LO) * 6.0, 16) @ p['q'])
    h = h + (te + qe)[:, None, :]
    B, T, d = h.shape
    bias = jnp.where(mask[:, None, None, :], 0.0, -1e9)
    for b in p['blocks']:
        x = _ln(h, b['g1'])
        qkv = (x @ b['wqkv']).reshape(B, T, 3, heads, d // heads)
        qq, kk, vv = qkv[:, :, 0], qkv[:, :, 1], qkv[:, :, 2]
        att = jnp.einsum('bthd,bshd->bhts', qq, kk) / np.sqrt(d // heads) + bias
        o = jnp.einsum('bhts,bshd->bthd', jax.nn.softmax(att, -1), vv).reshape(B, T, d)
        h = h + o @ b['wo']
        h = h + jax.nn.gelu(_ln(h, b['g2']) @ b['w1']) @ b['w2']
    return _ln(h, p['ln_g']) @ p['out']


def loss_fn(p, batch, key):
    feats, mask, x1, q = batch['feats'], batch['mask'], batch['x'], batch['q']
    k1, k2, k3 = jax.random.split(key, 3)
    B = x1.shape[0]
    t = jax.random.uniform(k1, (B,))
    x0 = jax.random.normal(k2, x1.shape)
    xt = (1 - t[:, None, None]) * x0 + t[:, None, None] * x1
    qnull = jax.random.uniform(k3, (B,)) < P_NULL
    v = apply(p, feats, mask, xt, t, q, qnull)
    err = ((v - (x1 - x0)) ** 2).sum(-1) * mask
    return err.sum() / mask.sum()


def pack(entries, tmax):
    """Entries {topology, kv, loss} -> padded arrays."""
    n = len(entries)
    feats = np.zeros((n, tmax, len(E.FEATURES)), np.int32)
    x = np.zeros((n, tmax, 2), np.float32)
    mask = np.zeros((n, tmax), bool)
    for i, e in enumerate(entries):
        keys = list(e['kv'])
        k = len(keys)
        feats[i, :k] = E.features(keys, e['topology'])
        x[i, :k] = E.encode([e['kv'][kk] for kk in keys], keys)
        mask[i, :k] = True
    q = np.clip(np.array([e['loss'] for e in entries], np.float32), Q_LO, Q_HI)
    return dict(feats=feats, x=x, mask=mask, q=q)


def train(data, weights, steps, seed=0, batch=128, lr=3e-4, log=print, val=None):
    key = jax.random.PRNGKey(seed)
    p = init_params(key)
    sched = optax.warmup_cosine_decay_schedule(0.0, lr, min(1000, steps // 10), steps, lr * 0.05)
    opt = optax.chain(optax.clip_by_global_norm(1.0), optax.adamw(sched, weight_decay=1e-4))
    st = opt.init(p)

    @jax.jit
    def step(p, st, b, k):
        l, g = jax.value_and_grad(loss_fn)(p, b, k)
        upd, st = opt.update(g, st, p)
        return optax.apply_updates(p, upd), st, l

    vloss = jax.jit(loss_fn)
    rng = np.random.default_rng(seed)
    w = np.asarray(weights, float) / np.sum(weights)
    hist, best = [], (np.inf, None, 0)
    for s in range(1, steps + 1):
        idx = rng.choice(len(w), size=batch, p=w)
        b = {k: jnp.asarray(v[idx]) for k, v in data.items()}
        p, st, l = step(p, st, b, jax.random.fold_in(key, s))
        if s % 500 == 0 or s == steps:
            row = dict(step=s, loss=float(l))
            if val is not None:
                vk = jax.random.PRNGKey(10_000)
                row['val'] = float(np.mean([vloss(p, {k: jnp.asarray(v[i:i + 256]) for k, v in val.items()},
                                                  jax.random.fold_in(vk, i)) for i in range(0, len(val['q']), 256)]))
                if row['val'] < best[0]:
                    best = (row['val'], jax.tree_util.tree_map(np.asarray, p), s)
            hist.append(row)
            log(row)
    if best[1] is not None:  # the flow-loss minimum on held-out orbits, not the last step
        log(dict(best_val=best[0], best_step=best[2]))
        return jax.tree_util.tree_map(jnp.asarray, best[1]), hist
    return p, hist


@partial(jax.jit, static_argnums=6)
def _vel(p, f, m, x, t, q, w):
    """Euler velocity with classifier-free guidance; every array is an argument (no constant folding of params)."""
    n = x.shape[0]
    tt = jnp.full((n,), t)
    vc = apply(p, f, m, x, tt, q, jnp.zeros((n,), bool))
    if w == 1.0:
        return vc
    vu = apply(p, f, m, x, tt, q, jnp.ones((n,), bool))
    return vu + w * (vc - vu)


def sample(p, feats, mask, n, q, w=1.0, steps=64, seed=0):
    """n designs for one topology (feats (T,F), mask (T,)) at condition q, CFG weight w -> (n, T, 2) channels."""
    f = jnp.broadcast_to(jnp.asarray(feats), (n,) + feats.shape)
    m = jnp.broadcast_to(jnp.asarray(mask), (n,) + mask.shape)
    qv = jnp.full((n,), q, jnp.float32)
    x = jax.random.normal(jax.random.PRNGKey(seed), (n,) + feats.shape[:1] + (2,))
    for i in range(steps):
        x = x + _vel(p, f, m, x, jnp.float32(i / steps), qv, float(w)) / steps
    return np.asarray(x)


def save(p, path, meta):
    Path(path).write_bytes(pickle.dumps(dict(params=jax.tree_util.tree_map(np.asarray, p), meta=meta)))


def load(path):
    d = pickle.loads(Path(path).read_bytes())
    return jax.tree_util.tree_map(jnp.asarray, d['params']), d['meta']
