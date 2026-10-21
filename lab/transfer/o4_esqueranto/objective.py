"""Heralded non-Gaussian state preparation on esQueranto (fixed circuit template).

Template (one per vocabulary = modes M, photon cutoff C, displacement on/off):

    vacuum^M -> [laser(m, amp_m, aph_m)] -> sms(m, r_m, sph_m)      every mode m
             -> rectangular beam-splitter mesh bs(a, b, t_k, p_k)  M(M-1)/2 splitters
             -> ps(0, out)                                         output phase
             -> PNR on modes 1..M-1 with herald pattern n           ideal, or efficiency eta

The conditional state of mode 0 is compared with a pure single-mode target:
loss = 1 - F + lam * max(0, log10(p_min / P))^2 + leak_w * max(0, leak - leak_max),
F = |<t|psi>|^2 / (<t|t><psi|psi>) (esQueranto `fidelity`), P the herald probability, leak
= 1 - retained norm before detection (photon-cutoff truncation). The P floor stops designs
buying fidelity with vanishing success probability; the leak term stops them exploiting the
cutoff (the probe found F 0.96 at cutoff 16 collapsing to 0.49 at cutoff 24 without it).
Every instance in a family shares the parameter keys, so a donor transplants by key.

The parameter vector x has a fixed key order (`Template.names`). Box coordinates
(amp, r, t) are clipped to their bounds; phases (aph, sph, p, out) are wrapped.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property, lru_cache

import jax
import jax.numpy as jnp
import numpy as np


def use_float64() -> None:
    """Enable float64 (called by entry points, not at import)."""
    jax.config.update("jax_enable_x64", True)


def mesh(modes: int) -> list[tuple[int, int]]:
    """Rectangular (Clements-order) nearest-neighbour mesh: M(M-1)/2 splitters, depth M."""
    out = []
    for layer in range(modes):
        out += [(a, a + 1) for a in range(layer % 2, modes - 1, 2)]
    return out


@dataclass(frozen=True)
class Template:
    modes: int = 3
    cutoff: int = 24
    displaced: bool = False
    r_max: float = 1.0
    amp_max: float = 1.5
    efficiency: float = 1.0
    p_min: float = 1e-4
    lam: float = 0.01
    leak_max: float = 1e-3
    leak_w: float = 10.0

    @cached_property
    def splitters(self) -> list[tuple[int, int]]:
        return mesh(self.modes)

    @cached_property
    def names(self) -> tuple[str, ...]:
        out = []
        for m in range(self.modes):
            if self.displaced:
                out += [f"amp{m}", f"aph{m}"]
            out += [f"r{m}", f"sph{m}"]
        for k in range(len(self.splitters)):
            out += [f"t{k}", f"p{k}"]
        return tuple(out + ["out"])

    @property
    def dim(self) -> int:
        return len(self.names)

    @cached_property
    def bounds(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(lo, hi, periodic) per key: phases periodic on [-pi, pi]."""
        lo, hi, per = [], [], []
        for n in self.names:
            if n.startswith("amp"):
                lo.append(0.0), hi.append(self.amp_max), per.append(False)
            elif n.startswith("r"):
                lo.append(0.0), hi.append(self.r_max), per.append(False)
            elif n.startswith("t"):
                lo.append(0.0), hi.append(np.pi / 2), per.append(False)
            else:
                lo.append(-np.pi), hi.append(np.pi), per.append(True)
        return np.array(lo), np.array(hi), np.array(per)

    def project(self, x):
        lo, hi, per = self.bounds
        wrapped = jnp.mod(x + np.pi, 2 * np.pi) - np.pi
        return jnp.where(per, wrapped, jnp.clip(x, lo, hi))

    def random(self, rng, count: int) -> np.ndarray:
        lo, hi, _ = self.bounds
        return rng.uniform(lo, hi, (count, self.dim))

    def group_of(self, name: str) -> str:
        """Same-type group for the shuffled control (key family without its index)."""
        return name.rstrip("0123456789")

    def circuit_ops(self):
        import esQueranto as eq

        ops = []
        for m in range(self.modes):
            if self.displaced:
                ops.append(eq.laser(m, f"amp{m}", f"aph{m}"))
            ops.append(eq.sms(m, f"r{m}", f"sph{m}"))
        for k, (a, b) in enumerate(self.splitters):
            ops.append(eq.bs(a, b, f"t{k}", f"p{k}"))
        ops.append(eq.ps(0, "out"))
        return ops

    @property
    def output_levels(self) -> int:
        return self.cutoff + 1  # upper bound; the herald removes sum(pattern) levels


@lru_cache(maxsize=None)
def compiled(tpl: Template, pattern: tuple[int, ...]):
    """Batched (value, aux) and value_and_grad over x [B, dim]; target is a runtime argument.

    target: complex Fock amplitudes of mode 0 on levels 0..cutoff - sum(pattern).
    aux = (fidelity, herald probability); value is the penalised loss.
    """
    import esQueranto as eq

    if len(pattern) != tpl.modes - 1:
        raise ValueError("herald pattern needs one count per herald mode")
    space = eq.space(tpl.modes, tpl.cutoff)
    vac = eq.state(space, (0,) * tpl.modes)
    defaults = {n: 0.1 for n in tpl.names}
    evaluate, _ = eq.compile(vac, eq.circuit(*tpl.circuit_ops()), parameters=defaults)
    heralds = tuple(range(1, tpl.modes))

    def single(x, target):
        x = tpl.project(x)
        out = evaluate({n: x[i] for i, n in enumerate(tpl.names)})
        leak = 1.0 - out.probability
        if tpl.efficiency < 1.0:
            cond, prob = eq.pnr(out, measured_modes=heralds, outcome=pattern,
                                efficiency=tpl.efficiency)
            # Detector loss keeps higher output photon numbers: pad the target with zeros.
            padded = jnp.pad(target, (0, cond.space.dimension - target.shape[0]))
            tgt = eq.state(cond.space, padded)
            fid = eq.fidelity(cond, tgt)
        else:
            cond, prob = eq.pnr(out, measured_modes=heralds, outcome=pattern)
            psi = cond.data.reshape(-1)
            amp = jnp.vdot(target, psi)
            fid = jnp.real(amp * amp.conj()) / (jnp.real(jnp.vdot(psi, psi)) * jnp.real(jnp.vdot(target, target)))
            fid = jnp.where(prob > 0, fid, 0.0)
        short = jnp.maximum(0.0, jnp.log10(tpl.p_min) - jnp.log10(jnp.maximum(prob, 1e-300)))
        penalty = tpl.lam * short**2 + tpl.leak_w * jnp.maximum(0.0, leak - tpl.leak_max)
        return 1.0 - fid + penalty, (fid, prob)

    value = jax.jit(jax.vmap(single, in_axes=(0, None)))
    vg = jax.jit(jax.vmap(jax.value_and_grad(single, has_aux=True), in_axes=(0, None)))
    return value, vg


def output_dim(tpl: Template, pattern: tuple[int, ...]) -> int:
    return tpl.cutoff - sum(pattern) + 1
