"""Target-state instances on a shared complete-graph vocabulary.

Spec strings are deterministic and self-describing, so instances are regenerated
from their spec and never stored:

- ``planted:k=<pms>:seed=<s>``  state of a hidden sparse graph built from k random
  colored perfect matchings with weights +-U(0.5, 1). Fidelity 1 is reachable by
  construction (planted optimum); the hidden graph is never shown to any arm.
- ``ghz``, ``w``, ``dicke:k=<excitations>``, ``ghz:levels=<m>``  named states.

The archive and test sets use disjoint seed ranges (see ``archive_specs`` and
``test_specs``); a test target identical to an archive target is rejected.
"""

from __future__ import annotations

import itertools

import numpy as np

from .objective import Vocabulary

ARCHIVE_SEED0 = 0
TEST_SEED0 = 100_000


def _parse(spec: str) -> tuple[str, dict[str, int]]:
    head, *rest = spec.split(":")
    return head, {k: int(v) for k, v in (item.split("=") for item in rest)}


def _ket_vector(vocab: Vocabulary, kets, amps=None) -> np.ndarray:
    t = np.zeros(vocab.d**vocab.n)
    for k, colors in enumerate(kets):
        t[vocab.ket_index(colors)] += 1.0 if amps is None else amps[k]
    return t / np.linalg.norm(t)


def planted_graph(vocab: Vocabulary, k: int, seed: int) -> np.ndarray:
    """Hidden sparse weight vector: union of k random colored perfect matchings."""
    rng = np.random.default_rng(seed)
    w = np.zeros(vocab.num_edges)
    edge_index = {e: i for i, e in enumerate(vocab.edges)}
    pms = vocab.matchings
    for _ in range(k):
        pm = pms[rng.integers(len(pms))]
        for i, j in pm:
            a, b = rng.integers(vocab.d, size=2)
            w[edge_index[(i, j, int(a), int(b))]] = rng.choice([-1.0, 1.0]) * rng.uniform(0.5, 1.0)
    return w


def target_state(vocab: Vocabulary, spec: str) -> np.ndarray:
    kind, args = _parse(spec)
    n, d = vocab.n, vocab.d
    if kind == "planted":
        psi = np.asarray(vocab.state(planted_graph(vocab, args["k"], args["seed"])))
        norm = np.linalg.norm(psi)
        if norm == 0:
            raise ValueError(f"{spec}: planted graph has no perfect matching")
        return psi / norm
    if kind == "ghz":
        m = args.get("levels", d)
        return _ket_vector(vocab, [(c,) * n for c in range(m)])
    if kind == "w":
        return _ket_vector(vocab, [tuple(int(v == i) for v in range(n)) for i in range(n)])
    if kind == "dicke":
        kets = [tuple(int(v in s) for v in range(n)) for s in itertools.combinations(range(n), args["k"])]
        return _ket_vector(vocab, kets)
    raise ValueError(f"unknown instance kind {kind!r}")


def num_kets(target: np.ndarray, tol: float = 1e-9) -> int:
    return int(np.sum(np.abs(target) > tol))


def _planted_specs(vocab: Vocabulary, seed0: int, count: int, ks, min_kets: int = 3) -> list[str]:
    """Deterministic planted specs, skipping degenerate targets (fewer than min_kets kets)."""
    specs, seed = [], seed0
    while len(specs) < count:
        k = ks[len(specs) % len(ks)]
        spec = f"planted:k={k}:seed={seed}"
        seed += 1
        try:
            if num_kets(target_state(vocab, spec)) >= min_kets:
                specs.append(spec)
        except ValueError:
            continue
    return specs


def archive_specs(vocab: Vocabulary, count: int, ks=(3, 4)) -> list[str]:
    return _planted_specs(vocab, ARCHIVE_SEED0, count, ks)


def test_specs(vocab: Vocabulary, count: int, ks=(3, 4), archive: list[str] | None = None) -> list[str]:
    specs = _planted_specs(vocab, TEST_SEED0, count, ks)
    if archive:
        arch = [target_state(vocab, s) for s in archive]
        for s in specs:
            t = target_state(vocab, s)
            if any(abs(abs(float(t @ a)) - 1.0) < 1e-9 for a in arch):
                raise ValueError(f"test target {s} duplicates an archive target")
    return specs
