"""JAX reimplementation of the PyTheus post-selected fidelity for a complete graph.

Vocabulary: n vertices, local dimension d, every edge (i, j, ci, cj) with i < j,
in PyTheus `buildAllEdges` order. A weight vector of length C(n,2) * d**2 is
reshaped to [pairs, d, d]. The graph state is the sum over uncolored perfect
matchings of the tensor product of the matched edge matrices (computed by a
memoized recursion), i.e. the PyTheus state catalog summed per ket. Fidelity = (t . psi)^2 / (|t|^2 |psi|^2), equal to
PyTheus `lossfunctions.fidelity` (heralding_out=False, real weights) as 1 - loss.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from functools import cached_property, lru_cache

import jax
import jax.numpy as jnp
import numpy as np


def use_float64() -> None:
    """Enable float64 (called by the command-line entry points, not at import)."""
    jax.config.update("jax_enable_x64", True)


def perfect_matchings(vertices: tuple[int, ...]) -> list[tuple[tuple[int, int], ...]]:
    if not vertices:
        return [()]
    first, rest = vertices[0], vertices[1:]
    out = []
    for k, partner in enumerate(rest):
        remaining = rest[:k] + rest[k + 1:]
        for tail in perfect_matchings(remaining):
            out.append(((first, partner),) + tail)
    return out


@dataclass(frozen=True)
class Vocabulary:
    n: int
    d: int

    def __post_init__(self):
        if self.n % 2 or self.n < 2:
            raise ValueError("vertex count must be even and >= 2")

    @cached_property
    def pairs(self) -> list[tuple[int, int]]:
        return list(itertools.combinations(range(self.n), 2))

    @cached_property
    def edges(self) -> list[tuple[int, int, int, int]]:
        return [(i, j, a, b) for i, j in self.pairs for a in range(self.d) for b in range(self.d)]

    @property
    def num_edges(self) -> int:
        return len(self.pairs) * self.d * self.d

    @cached_property
    def matchings(self) -> list[tuple[tuple[int, int], ...]]:
        return perfect_matchings(tuple(range(self.n)))

    def state(self, weights: jnp.ndarray) -> jnp.ndarray:
        """Unnormalized graph state, flat vector of length d**n (ket = colors per vertex)."""
        return self.state_batched(jnp.asarray(weights)[None])[0]

    def state_batched(self, weights: jnp.ndarray) -> jnp.ndarray:
        """[B, num_edges] -> [B, d**n] by the hafnian-style recursion over the lowest vertex.

        psi(S) = sum_{j in S, j > min S} W[min S, j] (x) psi(S minus {min S, j}), memoized
        on vertex subsets; equal to the sum over all perfect matchings of S.
        """
        batch = weights.shape[0]
        mats = weights.reshape(batch, len(self.pairs), self.d, self.d)
        index = {p: k for k, p in enumerate(self.pairs)}
        memo: dict[tuple[int, ...], jnp.ndarray] = {}

        def psi(verts: tuple[int, ...]) -> jnp.ndarray:  # axes: batch, then verts in order
            if verts in memo:
                return memo[verts]
            first, rest = verts[0], verts[1:]
            total = 0.0
            for k, j in enumerate(rest):
                edge = mats[:, index[(first, j)]]
                remaining = rest[:k] + rest[k + 1:]
                if not remaining:
                    term = edge
                else:
                    sub = psi(remaining)
                    term = edge.reshape(edge.shape + (1,) * len(remaining)) * sub.reshape(
                        (batch, 1, 1) + sub.shape[1:])
                    # axes now: batch, first, j, *remaining -> reorder to sorted verts
                    order = (first, j) + remaining
                    term = jnp.transpose(term, (0,) + tuple(1 + order.index(v) for v in verts))
                total = total + term
            memo[verts] = total
            return total

        return psi(tuple(range(self.n))).reshape(batch, -1)

    def ket_index(self, colors) -> int:
        return int(np.ravel_multi_index(tuple(colors), (self.d,) * self.n))


def fidelity(vocab: Vocabulary, weights, target) -> jnp.ndarray:
    psi = vocab.state(weights)
    overlap = jnp.dot(target, psi)
    return overlap**2 / (jnp.dot(target, target) * jnp.dot(psi, psi) + 1e-300)


def make_loss(vocab: Vocabulary, target):
    target = jnp.asarray(target)

    def loss(weights):
        return 1.0 - fidelity(vocab, weights, target)

    return loss


def batched_losses(vocab: Vocabulary, weights, target):
    """[B, E] weights, [d**n] target -> [B] losses (1 - fidelity)."""
    psi = vocab.state_batched(weights)
    overlap = psi @ target
    return 1.0 - overlap**2 / (jnp.dot(target, target) * jnp.sum(psi * psi, axis=1) + 1e-300)


@lru_cache(maxsize=None)
def compiled(vocab: Vocabulary):
    """(value, value_and_grad) jitted once per vocabulary; the target is a runtime argument.

    Candidates are independent, so the gradient of the summed loss is the per-candidate gradient.
    """
    def value(weights, target):
        return batched_losses(vocab, weights, target)

    def value_and_grad(weights, target):
        def total(w):
            per = batched_losses(vocab, w, target)
            return jnp.sum(per), per
        (_, per), grad = jax.value_and_grad(total, has_aux=True)(weights)
        return per, grad

    return jax.jit(value), jax.jit(value_and_grad)
