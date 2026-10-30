"""Displacement noise per suspended optic, scaled from pygwinc's Voyager budget (Oct 21, post-competition).

Source: `data/voyager_gwinc.json` (gwinc_export.py, pygwinc 0.6.2 Voyager: 123 K silicon test masses of
200 kg, aSi/SiO2-like coatings phi_high 1e-5 / phi_low 1e-4, beam radii 5.9 cm (ITM) and 8.4 cm (ETM),
2 um). Every suspended optic of a design (mirrors and non-directional beamsplitters with a free mass) gets
the displacement of one average Voyager test mass, scaled to its mass m with geometrically similar
optics and suspensions:

- beam radius w(m) = w_V (m / 200 kg)^(1/3), w_V = mean Voyager beam radius (the largest beam a scaled
  optic holds with Voyager's clipping margin; a favourable choice for the design);
- coating Brownian + thermo-optic ASD ~ 1/w (Harry et al. 2002, Levin 1998: S_x ~ d phi / (w^2 Y));
- substrate Brownian ASD ~ w^(-1/2) (Liu & Thorne 2000; thermo-elastic negligible at 123 K);
- suspension thermal ASD ~ m^(-1/2) (same pendulum frequencies and loss: S_x = 4 k T w0^2 phi / (m w^5));
- seismic and Newtonian noise: mass independent, incoherent between optics (pessimistic for optics that
  share a platform, see the research note).

Directional beamsplitters (ideal circulators, no free mass in the model) get no displacement noise.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).with_name("data") / "voyager_gwinc.json"
GROUPS = ("coating", "substrate", "suspension", "seismic", "newtonian")
LAMBDA_MODEL = 1064e-9  # differometor's carrier wavelength (beam-size feasibility only)


def load(path=DATA):
    return json.loads(Path(path).read_text())


def _interp(f, f0, y0):
    return np.exp(np.interp(np.log(f), np.log(f0), np.log(np.maximum(y0, 1e-60))))


class Budget:
    def __init__(self, data=None):
        self.d = data or load()
        p = self.d["params"]
        self.m_ref = p["mass"]
        self.w_ref = 0.5 * (p["beam_itm"] + p["beam_etm"])
        self.f0 = np.asarray(self.d["freq"])

    def beam(self, mass):
        return self.w_ref * (mass / self.m_ref) ** (1.0 / 3.0)

    def scale(self, group, mass):
        r = mass / self.m_ref
        return {
            "coating": r ** (-1 / 3),
            "substrate": r ** (-1 / 6),
            "suspension": r**-0.5,
            "seismic": 1.0,
            "newtonian": 1.0,
        }[group]

    def displacement(self, freqs, mass, groups=GROUPS):
        """Per-group displacement ASD (m/rtHz) of one optic of `mass` kg on `freqs`."""
        base = self.d["displacement_per_test_mass"]
        return {g: _interp(freqs, self.f0, np.asarray(base[g])) * self.scale(g, mass) for g in groups}

    def strain_terms(self, freqs, gains, signal, masses, groups=GROUPS):
        """Per-group noise in the model's strain units: sqrt(sum_M |g_M|^2 x_M^2) / |T|."""
        out = {g: np.zeros(len(freqs)) for g in groups}
        for name, g in gains.items():
            x = self.displacement(freqs, masses[name], groups)
            for k in groups:
                out[k] += (g * x[k]) ** 2
        return {k: np.sqrt(v) / signal for k, v in out.items()}

    def per_optic(self, freqs, gains, signal, masses, groups=GROUPS):
        """Total classical strain noise of each optic (for ranking the dominant ones)."""
        out = {}
        for name, g in gains.items():
            x = self.displacement(freqs, masses[name], groups)
            out[name] = g * np.sqrt(sum(x[k] ** 2 for k in groups)) / signal
        return out


def beam_feasible(mass, adjacent_length, budget: Budget, lam=LAMBDA_MODEL):
    """Can an optic of this mass hold the smallest beam a space of this length allows (confocal)?"""
    w_min = np.sqrt(lam * adjacent_length / np.pi)
    return bool(budget.beam(mass) >= w_min), float(w_min)
