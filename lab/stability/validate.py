"""Validation of the K(f) extraction and the Nyquist count on textbook cases.

    .venv/bin/python -m lab.stability.validate --out .journal/day-review-20261011/fused2/data/stability-20261021

1. Detuned Fabry-Perot (lab/finesse_check/simple_setups.fp, 10 W, 4 km, ITM R = 0.986): differometor's
   K_etm,etm(f) vs the exact-delay textbook model (textbook.py) on 0.01 Hz .. 37 kHz, and the unstable-pole
   count from the real-axis Nyquist construction vs a 2-D contour count + Newton roots of the analytic model.
   Expected physics: K(0) > 0 (anti-restoring) => one real unstable root (static); K(0) < 0 (restoring) =>
   anti-damped complex pair (dynamic); tuned => stable.
2. Voyager and aLIGO (differometor.setups): tuned cavities, so no longitudinal optical spring is expected;
   the count must be 0 with 1 Hz pendulums, and K must be tiny relative to m w_p^2.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import jax.numpy as jnp

from lab.stability.kmatrix import Coupling
from lab.stability.nyquist import KCache, count, max_growth
from lab.stability import textbook


def setup_coupling(S):
    from differometor.simulate import run_build_step

    arr, *_ = run_build_step(S, [("f", "frequency")], jnp.array([[1.0]]))
    masses = {n: float(d["properties"]["mass"]) for n, d in S.nodes(data=True) if d["component"] == "free_mass"}
    return Coupling(arr, np.zeros(1), S, masses)


def fp_cases():
    from lab.finesse_check.simple_setups import fp

    rows = []
    f = np.geomspace(0.01, 3.7e4, 300)
    for tuning in (0.0, 0.002, -0.002, 0.01, -0.01, 0.05):
        cp = setup_coupling(fp("space_modulation", tuning=tuning))
        K = cp(f)[0][:, 1, 1]
        phi = -2 * np.radians(tuning)
        Ka, Pc = textbook.fp_spring(2j * np.pi * f, 0.986, 1 - 5e-6 - 1e-3, 4000, 10, phi)
        rel = float(np.max(np.abs(K - Ka)) / np.max(np.abs(Ka))) if tuning else float(np.max(np.abs(K)))
        kc = KCache(cp, keep=[1])
        for m, fpend in ((40.0, 1.0), (0.01, 1.0), (40.0, 1e-3)):
            r = count(kc, [m], fp=fpend, Q=1e4)
            if tuning:
                smax = 2 * np.pi * max(3 * np.sqrt(abs(Ka[0].real) / m) / (2 * np.pi), 50)
                N, roots = textbook.rhp_roots(
                    m, fpend, 1e4, smax, R1=0.986, R2=1 - 5e-6 - 1e-3, L=4000, P_in=10, phi=phi
                )
            else:
                N, roots = 0, []
            s_t = np.array([50 + 2j * np.pi * 30, 300 + 2j * np.pi * 1000])  # continuation check off-axis
            Kc = cp(s_t / (2j * np.pi))[0][:, 1, 1]
            Kca = textbook.fp_spring(s_t, 0.986, 1 - 5e-6 - 1e-3, 4000, 10, phi)[0]
            g = max_growth(kc, [m], r["Z"], fpend, 1e4)["max_growth"]
            rows.append(
                dict(
                    case="fp",
                    tuning=tuning,
                    mass=m,
                    fp=fpend,
                    K0=float(K[0].real),
                    Pc=float(Pc),
                    K_cont_rel_err=float(np.max(np.abs(Kc - Kca) / np.maximum(np.abs(Kca), 1e-300)))
                    if tuning
                    else None,
                    growth=g,
                    growth_analytic=float(max([z.real for z in roots], default=0.0)),
                    K_rel_err=rel,
                    Z=r["Z"],
                    Z_raw=r["Z_raw"],
                    static=r["static"],
                    unresolved=r["unresolved"],
                    Z_analytic=N,
                    roots=[[z.real, z.imag] for z in roots],
                )
            )
            print(
                json.dumps({k: v for k, v in rows[-1].items() if k != "roots"}),
                "roots",
                [f"{z.real:.3g}{z.imag:+.3g}j" for z in roots],
                flush=True,
            )
    return rows


def detector_cases():
    from differometor.setups import voyager, aligo

    rows = []
    for name, fn in (("voyager", voyager), ("aligo", aligo)):
        S, *_ = fn()
        cp = setup_coupling(S)
        kc = KCache(cp)
        r = count(kc, cp.m, fp=1.0, Q=1e4)
        K0 = kc.get(np.array([1e-3]))[0]
        rows.append(
            dict(
                case=name,
                masses=cp.names,
                Z=r["Z"],
                Z_raw=r["Z_raw"],
                static=r["static"],
                unresolved=r["unresolved"],
                max_K0=float(np.max(np.abs(K0))),
                growth=max_growth(kc, cp.m, r["Z"], 1.0, 1e4, fmax=r["fmax"]),
                min_mwp2=float(np.min(cp.m) * (2 * np.pi) ** 2),
                fmax=r["fmax"],
            )
        )
        print(json.dumps(rows[-1]), flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = fp_cases() + detector_cases()
    (out / "validation.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
