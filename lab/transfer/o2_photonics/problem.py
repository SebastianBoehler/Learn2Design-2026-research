"""O2 photonics instance family: invrs-gym lightweight wavelength demultiplexer (ceviche FDFD).

An instance is a channel pair (lam1_nm, lam2_nm): lam1 must leave through output port 2, lam2 through
port 3 (the invrs-gym WDM transmission window: >= -3 dB in the right port, <= -20 dB back-reflection
and crosstalk). Every instance shares the same 3.2 x 3.2 um design region, so at a fixed grid
spacing donors transplant pixel for pixel. Mirroring the design across the input axis swaps the
output ports, so a donor for (a, b) mirrored is a candidate for (b, a).

Design parametrisation (all arms): latent theta (H x W) -> sigmoid -> Gaussian blur -> tanh
projection with sharpness beta -> invrs fixed border pixels. Lock = the *binarised* design meets
the spec (invrs eval_metric >= 0).

Runs only in .venv-o2 (invrs-gym, jax 0.10); the main .venv pins jax for differometor-fast.
"""
from __future__ import annotations

import dataclasses
import functools

import jax
import jax.numpy as jnp
import numpy as np

jax.config.update("jax_enable_x64", False)

DESIGN_NM = 3200
WG_OFFSET_NM = 400
BASE_GRID_NM = 40
BLUR_SIGMA_PX = 1.0  # at the 40 nm base grid; minimum width target is 3 px = 120 nm
ETA = 0.5


@functools.lru_cache(maxsize=64)
def challenge(lam1_nm: float, lam2_nm: float, grid_nm: int = BASE_GRID_NM):
    """invrs-gym WDM challenge for one channel pair; geometry identical to `lightweight_wdm`."""
    from ceviche_challenges import units as u
    import ceviche_challenges as cc
    import ceviche_challenges.wdm.model as wdm_model
    from invrs_gym.challenges.ceviche import challenge as C
    from invrs_gym.challenges.ceviche import defaults as D

    model = wdm_model.WdmModel(
        params=cc.params.CevicheSimParams(
            resolution=grid_nm * u.nm, wavelengths=u.Array([float(lam1_nm), float(lam2_nm)], u.nm)),
        spec=D.wdm_spec(design_extent_ij=u.Array([DESIGN_NM, DESIGN_NM], u.nm),
                        design_wg_offset=u.Quantity(WG_OFFSET_NM, u.nm),
                        intended_sim_resolution=grid_nm * u.nm),
    )
    return C.CevicheChallenge(
        component=C.CevicheComponent(model, density_initializer=C.density_initializer),
        transmission_lower_bound=D.WDM_TRANSMISSION_LOWER_BOUND,
        transmission_upper_bound=D.WDM_TRANSMISSION_UPPER_BOUND,
    )


def seed_density(ch):
    return ch.component.seed_density


def design_shape(grid_nm: int = BASE_GRID_NM) -> tuple[int, int]:
    return tuple(int(s) for s in seed_density(challenge(1270.0, 1290.0, grid_nm)).array.shape)


def _gauss_kernel(sigma: float) -> jnp.ndarray:
    r = max(1, int(np.ceil(2.5 * sigma)))
    x = np.arange(-r, r + 1)
    k = np.exp(-0.5 * (x[:, None] ** 2 + x[None, :] ** 2) / sigma ** 2)
    return jnp.asarray(k / k.sum(), jnp.float32)


def _blur(x: jnp.ndarray, sigma: float) -> jnp.ndarray:
    k = _gauss_kernel(sigma)
    r = k.shape[0] // 2
    xp = jnp.pad(x, r, mode="edge")
    return jax.scipy.signal.convolve2d(xp, k, mode="valid")


def project(x: jnp.ndarray, beta) -> jnp.ndarray:
    num = jnp.tanh(beta * ETA) + jnp.tanh(beta * (x - ETA))
    return num / (jnp.tanh(beta * ETA) + jnp.tanh(beta * (1.0 - ETA)))


def apply_fixed(rho: jnp.ndarray, sd) -> jnp.ndarray:
    rho = jnp.where(jnp.asarray(sd.fixed_solid), 1.0, rho)
    return jnp.where(jnp.asarray(sd.fixed_void), 0.0, rho)


def density(theta: jnp.ndarray, beta, sd) -> jnp.ndarray:
    return apply_fixed(project(_blur(jax.nn.sigmoid(theta), BLUR_SIGMA_PX), beta), sd)


def binarize(theta: jnp.ndarray, beta, sd) -> np.ndarray:
    return np.asarray(density(theta, beta, sd) > 0.5, dtype=np.float32)


def theta_from_design(rho_binary: np.ndarray, scale: float = 3.0) -> jnp.ndarray:
    """Latent that reproduces a binary donor design (sigmoid(+-scale) ~ 0.95 / 0.05)."""
    return jnp.asarray(scale * (2.0 * np.asarray(rho_binary, np.float32) - 1.0))


def _response(ch, rho: jnp.ndarray):
    params = dataclasses.replace(seed_density(ch), array=rho)
    resp, _ = ch.component.response(params)
    return resp


# Both entry points are jitted once per (instance, grid). Un-jitted calls rebuild ceviche's agjax
# wrapper every time; jax's primitive cache (4096 entries) then pins each wrapper's last autograd
# tape (fields, sparse system) and memory grows by MBs per evaluation (OOM at 70 GB on Galvani).
@functools.lru_cache(maxsize=64)
def value_and_grad_fn(lam1_nm: float, lam2_nm: float, grid_nm: int = BASE_GRID_NM):
    """theta, beta -> (loss, grad). One call = one simulation evaluation in the budget."""
    ch = challenge(lam1_nm, lam2_nm, grid_nm)
    sd = seed_density(ch)

    def loss(theta, beta):
        return ch.loss(_response(ch, density(theta, beta, sd)))

    return jax.jit(jax.value_and_grad(loss)), sd


@functools.lru_cache(maxsize=64)
def forward_fn(lam1_nm: float, lam2_nm: float, grid_nm: int = BASE_GRID_NM):
    ch = challenge(lam1_nm, lam2_nm, grid_nm)

    def fwd(rho):
        resp = _response(ch, rho)
        return ch.loss(resp), ch.eval_metric(resp), jnp.abs(resp.s_parameters) ** 2

    return jax.jit(fwd)


def evaluate_design(rho: np.ndarray, lam1_nm: float, lam2_nm: float, grid_nm: int = BASE_GRID_NM) -> dict:
    """Forward-only evaluation of an explicit density (binary or not). One budget evaluation."""
    loss, metric, t = forward_fn(lam1_nm, lam2_nm, grid_nm)(jnp.asarray(rho, jnp.float32))
    t = np.asarray(t)  # (wavelength, excite, port)
    return {
        "loss": float(loss),
        "eval_metric": float(metric),
        "transmission_db": (10 * np.log10(np.maximum(t[:, 0, :], 1e-12))).round(3).tolist(),
    }


def upsample(rho: np.ndarray, factor: int) -> np.ndarray:
    return np.kron(np.asarray(rho), np.ones((factor, factor), np.float32))


def mirror(rho: np.ndarray) -> np.ndarray:
    """Reflect across the input-waveguide axis (swaps output ports 2 and 3)."""
    return np.asarray(rho)[:, ::-1].copy()


def pack(rho_binary: np.ndarray) -> str:
    return np.packbits(np.asarray(rho_binary, bool).ravel()).tobytes().hex()


def unpack(hex_str: str, shape) -> np.ndarray:
    bits = np.unpackbits(np.frombuffer(bytes.fromhex(hex_str), np.uint8))
    return bits[: int(np.prod(shape))].reshape(shape).astype(np.float32)
