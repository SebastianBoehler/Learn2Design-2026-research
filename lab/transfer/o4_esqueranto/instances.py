"""Instance families: (target state of mode 0, herald pattern) on one Template.

Spec strings identify an instance and are the archive/test key:

    cat:a=1.40:par=0:n=2,2        even (par 0) / odd (par 1) cat |a> +- |-a>
    on:a=0.80:k=3:n=2,1           ON state |0> + a|k> (normalised)
    gkp:d=0.40:n=3,3              finite-energy GKP |0_L>, envelope width d (Fock-truncated)

Archive and test specs come from disjoint seed ranges (ARCHIVE_SEED0, TEST_SEED0).
"""

from __future__ import annotations

from math import factorial

import numpy as np

from .objective import Template, output_dim

ARCHIVE_SEED0, TEST_SEED0 = 0, 100_000


def parse(spec: str) -> tuple[str, dict, tuple[int, ...]]:
    kind, *fields = spec.split(":")
    kv = dict(f.split("=") for f in fields)
    pattern = tuple(int(v) for v in kv.pop("n").split(","))
    return kind, kv, pattern


def pattern_of(spec: str) -> tuple[int, ...]:
    return parse(spec)[2]


def _cat(alpha: float, parity: int, levels: int) -> np.ndarray:
    n = np.arange(levels)
    coh = np.array([alpha**k / np.sqrt(float(factorial(k))) for k in n])
    return coh * (1 + (-1) ** (n + parity))


def _gkp(delta: float, levels: int) -> np.ndarray:
    """Position-space GKP |0_L> (peaks at 2 s sqrt(pi), Gaussian envelope and peaks of width delta),
    projected on Fock states via Hermite functions on a fine grid."""
    q = np.linspace(-12, 12, 4001)
    psi = np.zeros_like(q)
    for s in range(-6, 7):
        c = 2 * s * np.sqrt(np.pi)
        psi += np.exp(-0.5 * (delta * c) ** 2) * np.exp(-0.5 * ((q - c) / delta) ** 2)
    h = np.zeros((levels, q.size))  # normalised Hermite functions
    h[0] = np.pi**-0.25 * np.exp(-q**2 / 2)
    if levels > 1:
        h[1] = np.sqrt(2) * q * h[0]
    for k in range(2, levels):
        h[k] = np.sqrt(2 / k) * q * h[k - 1] - np.sqrt((k - 1) / k) * h[k - 2]
    return h @ psi * (q[1] - q[0])


def target_state(tpl: Template, spec: str) -> np.ndarray:
    """Normalised complex Fock amplitudes of mode 0 on the conditional space of `spec`."""
    kind, kv, pattern = parse(spec)
    levels = output_dim(tpl, pattern)
    if kind == "cat":
        t = _cat(float(kv["a"]), int(kv["par"]), levels).astype(complex)
    elif kind == "on":
        t = np.zeros(levels, complex)
        t[0], t[int(kv["k"])] = 1.0, float(kv["a"])
    elif kind == "gkp":
        t = _gkp(float(kv["d"]), levels).astype(complex)
    else:
        raise ValueError(f"unknown family {kind!r}")
    return t / np.linalg.norm(t)


KINDS = ("cat", "gkp", "on")


def _spec(kind: str, seed: int) -> str:
    rng = np.random.default_rng(seed)
    if kind == "cat":
        a, par = rng.uniform(1.0, 2.0), int(rng.integers(2))
        n = (2, 2) if par == 0 else (2, 1)
        return f"cat:a={a:.3f}:par={par}:n={n[0]},{n[1]}"
    if kind == "on":
        k, a = int(rng.integers(2, 5)), rng.uniform(0.5, 1.5)
        return f"on:a={a:.3f}:k={k}:n=2,{k - 2 if k > 2 else 2}"
    if kind == "gkp":
        return f"gkp:d={rng.uniform(0.35, 0.6):.3f}:n=3,3"
    raise ValueError(f"unknown family {kind!r}")


def family_specs(family: str, count: int, seed0: int) -> list[str]:
    """`count` specs of one family; instance i draws its parameters from seed0 + i.

    family "mix" (the campaign family) cycles cat, gkp, on by index.
    """
    return [_spec(KINDS[i % 3] if family == "mix" else family, seed0 + i) for i in range(count)]


def archive_specs(count: int) -> list[str]:
    return family_specs("mix", count, ARCHIVE_SEED0)


def test_specs(count: int, archive: list[str] | None = None) -> list[str]:
    """Test specs; one that equals an archive spec (3-decimal coincidence) is redrawn from
    seed + 50000 * attempt with the same kind, so test indices stay fixed."""
    specs = family_specs("mix", count, TEST_SEED0)
    archive = set(archive_specs(48) if archive is None else archive)
    for i, spec in enumerate(specs):
        attempt = 0
        while spec in archive:
            attempt += 1
            spec = _spec(KINDS[i % 3], TEST_SEED0 + i + 50_000 * attempt)
        specs[i] = spec
    return specs
