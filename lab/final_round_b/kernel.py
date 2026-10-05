"""Native Adam arithmetic with independent chain update ages and RNG streams."""
import jax
import jax.numpy as jnp


@jax.jit
def advance(x, m, v, count, keys, gradient, lr, sigma, b1, b2, eps, clip):
    g = jnp.where(jnp.isfinite(gradient), gradient, 0.)
    norm = jnp.linalg.norm(g, axis=1, keepdims=True)
    g = g * jnp.minimum(1., clip / (norm + 1e-12))
    m = b1 * m + (1 - b1) * g
    v = b2 * v + (1 - b2) * g * g
    count = count + 1
    mhat = m / (1 - b1 ** count[:, None])
    vhat = v / (1 - b2 ** count[:, None])
    x = x - lr * mhat / (jnp.sqrt(vhat) + eps)
    split = jax.vmap(lambda key: jax.random.split(key, 2))(keys)
    noise = jax.vmap(lambda key: jax.random.normal(key, (x.shape[1],), dtype=x.dtype))(split[:, 1])
    return x + sigma * noise, m, v, count, split[:, 0]
