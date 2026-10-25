"""Exact MaxCut QAOA statevector simulation with adjoint gradients (JAX, float64).

Parameters x = [gamma_1..gamma_p, beta_1..beta_p]. State |+>^n, layer k applies
U_C(gamma_k) = exp(-i gamma_k C) (C = cut count, diagonal) then U_B(beta_k) = exp(-i beta_k sum_j X_j).
Loss = 1 - <C> / MaxCut (one minus the approximation ratio).

Gradients use the adjoint method (forward pass, then undo the layers on the state and on
lambda = C|psi> together), so memory is O(2^n) per candidate independent of p. Exact; the
tests check them against finite differences and an independent dense NumPy simulation.

Symmetries of the family (random 3-regular graphs, odd degree), valid for every graph:
beta period pi/2; time reversal (gamma, beta) -> (-gamma, -beta); and gamma_k + pi together
with beta_j -> -beta_j for all j >= k. `canonical` maps a vector to one representative so that
donor statistics (median, shuffles) compare like with like.
"""

from __future__ import annotations

from functools import lru_cache

import jax
import jax.numpy as jnp
import numpy as np

GAMMA_PERIOD, BETA_PERIOD = 2 * np.pi, np.pi / 2


def use_float64() -> None:
    jax.config.update("jax_enable_x64", True)


def cut_vector(n: int, edges) -> np.ndarray:
    """Cut size of every bitstring z (index bit j = qubit j, big-endian)."""
    z = (np.arange(2**n)[:, None] >> (n - 1 - np.arange(n))[None, :]) & 1
    c = np.zeros(2**n)
    for i, j in edges:
        c += z[:, i] != z[:, j]
    return c


BLOCK = 4  # qubits fused per mixer matmul (16x16): ~2x faster than one RX pass per qubit on XLA CPU


def _blocks(n: int) -> list[tuple[int, int]]:
    return [(j, min(BLOCK, n - j)) for j in range(0, n, BLOCK)]


def _block(psi, j: int, w: int, n: int, m):
    """Apply m (2^w x 2^w) to qubits j..j+w-1 of a flat 2^n vector."""
    v = psi.reshape(2**j, 2**w, 2 ** (n - j - w))
    return jnp.einsum("ajc,ij->aic", v, m.astype(psi.dtype)).reshape(-1)


def _kron_power(m, w: int):
    out = m
    for _ in range(w - 1):
        out = jnp.kron(out, m)
    return out


def _mixer(psi, beta, n: int):
    """exp(-i beta sum X_j) = tensor product of RX(2 beta), applied BLOCK qubits at a time."""
    cb, sb = jnp.cos(beta), jnp.sin(beta)
    rx = jnp.array([[cb, -1j * sb], [-1j * sb, cb]])
    for j, w in _blocks(n):
        psi = _block(psi, j, w, n, _kron_power(rx, w))
    return psi


def _x_sum(w: int) -> jnp.ndarray:
    x = np.array([[0.0, 1.0], [1.0, 0.0]])
    return jnp.asarray(sum(np.kron(np.kron(np.eye(2**q), x), np.eye(2 ** (w - q - 1))) for q in range(w)))


def _b_apply(psi, n: int):
    """(sum_j X_j) psi, as the sum over blocks of (sum of X on the block's qubits)."""
    return sum(_block(psi, j, w, n, _x_sum(w)) for j, w in _blocks(n))


@lru_cache(maxsize=None)
def kernels(n: int, p: int):
    """(value, value_and_grad), each batched over x [batch, 2p]; args (x, c [2^n], cmax)."""
    def energy(x, c):
        g, b = x[:p], x[p:]
        cs = c
        psi = jnp.full(2**n, 2.0 ** (-n / 2), dtype=jnp.complex128)

        def layer(psi, gb):
            return _mixer(jnp.exp(-1j * gb[0] * cs) * psi, gb[1], n), None

        psi, _ = jax.lax.scan(layer, psi, jnp.stack([g, b], axis=1))
        return psi, jnp.sum(cs * jnp.abs(psi) ** 2)

    def value(x, c, cmax):
        return 1.0 - energy(x, c)[1] / cmax

    def value_grad(x, c, cmax):
        g, b = x[:p], x[p:]
        cs = c
        psi, e = energy(x, c)
        lam = cs * psi

        def back(carry, gb):
            psi, lam = carry
            gk, bk = gb[0], gb[1]
            d_beta = 2 * jnp.imag(jnp.vdot(lam, _b_apply(psi, n)))
            psi, lam = _mixer(psi, -bk, n), _mixer(lam, -bk, n)
            d_gamma = 2 * jnp.imag(jnp.vdot(lam, cs * psi))
            ph = jnp.exp(1j * gk * cs)
            return (ph * psi, ph * lam), jnp.stack([d_gamma, d_beta])

        _, grads = jax.lax.scan(back, (psi, lam), jnp.stack([g, b], axis=1), reverse=True)
        grad = jnp.concatenate([grads[:, 0], grads[:, 1]])
        return 1.0 - e / cmax, -grad / cmax

    v = jax.jit(jax.vmap(value, in_axes=(0, None, None)))
    vg = jax.jit(jax.vmap(value_grad, in_axes=(0, None, None)))
    return v, vg


def wrap(x: np.ndarray, p: int) -> np.ndarray:
    """Gamma into [-pi, pi), beta into [-pi/4, pi/4) (periods 2 pi and pi/2)."""
    x = np.array(x, dtype=float, copy=True)
    x[..., :p] = (x[..., :p] + np.pi) % GAMMA_PERIOD - np.pi
    x[..., p:] = (x[..., p:] + np.pi / 4) % BETA_PERIOD - np.pi / 4
    return x


def wrap_jax(x, p: int):
    g = (x[..., :p] + jnp.pi) % GAMMA_PERIOD - jnp.pi
    b = (x[..., p:] + jnp.pi / 4) % BETA_PERIOD - jnp.pi / 4
    return jnp.concatenate([g, b], axis=-1)


def random_angles(rng, count: int, p: int) -> np.ndarray:
    """Uniform over one full period box (the cold-start distribution)."""
    g = rng.uniform(-np.pi, np.pi, (count, p))
    b = rng.uniform(-np.pi / 4, np.pi / 4, (count, p))
    return np.concatenate([g, b], axis=1)


def _fold_gamma(x: np.ndarray, p: int) -> np.ndarray:
    x = wrap(x, p)
    for k in range(p):
        if x[k] < 0:  # gamma_k + pi flips the sign of every later beta (odd-degree symmetry)
            x[k] += np.pi
            x[p + k:] *= -1
    x[p:] = (x[p:] + np.pi / 4) % BETA_PERIOD - np.pi / 4
    return x


def canonical(x: np.ndarray, p: int) -> np.ndarray:
    """Representative with every gamma in [0, pi) and gamma_1 <= pi/2 where time reversal allows."""
    a = _fold_gamma(np.asarray(x, float), p)
    b = _fold_gamma(-np.asarray(x, float), p)
    return a if a[0] <= b[0] else b


def shuffle_layers(x: np.ndarray, p: int, rng) -> np.ndarray:
    """Permute gammas among layers and betas among layers (independently): keeps value statistics,
    destroys the schedule."""
    out = np.array(x, copy=True)
    out[:p] = out[:p][rng.permutation(p)]
    out[p:] = out[p:][rng.permutation(p)]
    return out


def interp_up(x: np.ndarray, p: int) -> np.ndarray:
    """INTERP (Zhou et al., PRX 10, 021067, 2020): depth p -> p + 1,
    v'_i = (i-1)/p v_{i-1} + (p-i+1)/p v_i for i = 1..p+1 with v_0 = v_{p+1} = 0."""
    out = []
    for v in (x[:p], x[p:]):
        pad = np.concatenate([[0.0], v, [0.0]])
        i = np.arange(1, p + 2)
        out.append((i - 1) / p * pad[i - 1] + (p - i + 1) / p * pad[i])
    return np.concatenate(out)
