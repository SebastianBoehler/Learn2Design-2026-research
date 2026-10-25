"""Instances: random 3-regular graphs (MaxCut), identified by spec strings

    u3r:n=14:s=100003      n vertices, graph drawn from seed s (pairing model, simple + connected)

Archive and test graphs come from disjoint seed ranges; sizes cycle over SIZES by index,
so the archive holds every size 12-18 and donors reach a test graph from other graphs and sizes;
test graphs are 12-16 (an n = 18 test run would cost ~1 h per arm and seed at p = 10).
The exact MaxCut is brute force over the cut vector (2^n entries, n <= 18).
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from .qaoa import cut_vector

ARCHIVE_SEED0, TEST_SEED0 = 0, 100_000
SIZES = (12, 14, 16, 18)
TEST_SIZES = (12, 14, 16)  # n = 18 (0.25 s per evaluation at p = 10) only in the archive: cost


def random_regular(n: int, d: int, seed: int) -> list[tuple[int, int]]:
    """Uniform simple d-regular graph by the pairing model with rejection; connected graphs only."""
    rng = np.random.default_rng(seed)
    while True:
        stubs = rng.permutation(np.repeat(np.arange(n), d)).reshape(-1, 2)
        edges = {tuple(sorted(map(int, e))) for e in stubs}
        if len(edges) == len(stubs) and all(a != b for a, b in edges) and _connected(n, edges):
            return sorted(edges)


def _connected(n: int, edges) -> bool:
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b), adj[b].add(a)
    seen, todo = {0}, [0]
    while todo:
        for nb in adj[todo.pop()] - seen:
            seen.add(nb), todo.append(nb)
    return len(seen) == n


def parse(spec: str) -> tuple[int, int]:
    kv = dict(f.split("=") for f in spec.split(":")[1:])
    return int(kv["n"]), int(kv["s"])


@lru_cache(maxsize=8)
def instance(spec: str) -> dict:
    """{'n', 'edges', 'cut' (float array 2^n), 'maxcut'}."""
    n, s = parse(spec)
    edges = random_regular(n, 3, s)
    c = cut_vector(n, edges)
    return {"spec": spec, "n": n, "edges": edges, "cut": c, "maxcut": float(c.max())}


def specs(count: int, seed0: int, sizes=SIZES) -> list[str]:
    return [f"u3r:n={sizes[i % len(sizes)]}:s={seed0 + i}" for i in range(count)]


def archive_specs(count: int) -> list[str]:
    return specs(count, ARCHIVE_SEED0)


def test_specs(count: int, archive_count: int = 48) -> list[str]:
    """Test specs; one whose graph fingerprint equals an archive graph's (n = 12 has only 85 cubic graphs,
    so repeats are likely) is redrawn from seed + 50000 * attempt at the same size: no test graph is a
    relabelled archive graph, and test indices stay fixed."""
    out = specs(count, TEST_SEED0, TEST_SIZES)
    taken = {graph_key(s) for s in archive_specs(archive_count)}
    for i, spec in enumerate(out):
        n, attempt = parse(spec)[0], 0
        while graph_key(spec) in taken:
            attempt += 1
            spec = f"u3r:n={n}:s={TEST_SEED0 + i + 50_000 * attempt}"
        out[i] = spec
        taken.add(graph_key(spec))
    return out


@lru_cache(maxsize=None)
def graph_key(spec: str) -> tuple:
    """Isomorphism-invariant fingerprint (cut-value histogram; equal for isomorphic graphs, conservative)."""
    n, s = parse(spec)
    vals, counts = np.unique(cut_vector(n, random_regular(n, 3, s)), return_counts=True)
    return (n, tuple(vals.tolist()), tuple(counts.tolist()))
