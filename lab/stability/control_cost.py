"""Sensitivity cost of local control: differometor loss with every mass under a local PD loop.

The free-mass susceptibility in differometor's FUNCTIONS registry is replaced by
chi_c = 1 / (m (s^2 + 2 wc s + wc^2)) (critically damped local loop of bandwidth fc, same for all masses),
and the design is re-scored with differometor-fast (it shares the patched registry) on its own grid;
fc = 0 recovers the stored loss.
Sensor noise of the local loop is not modelled, so this is a lower bound on the cost.

    PYTHONPATH=<differometor-fast>/src .venv/bin/python -m lab.stability.control_cost --ids R3-650941223 ...
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import jax.numpy as jnp

import differometor.components as dc


def _pd(fc):
    def susceptibility(parameters):
        W, wc = 2 * jnp.pi * parameters[0], 2 * jnp.pi * fc
        chi = 1.0 / (parameters[1] * (wc**2 - W**2 + 2j * wc * W))
        return -dc.standardize_output([chi])  # differometor stores -chi (see components.susceptibility)

    return susceptibility


def loss_with_control(d, fcs):
    from lab.mechanism.core import build_problem, make_probe

    idx = dc.FUNCTIONS.index(dc.susceptibility)
    orig = dc.FUNCTIONS[idx]
    out = []
    if d.get("topology"):  # GraviTune designs are given by topology string
        from dfbench.problems import UIFOProblem

        p = UIFOProblem(size=3, topology=d["topology"], n_frequencies=50)
    else:  # build looks the susceptibility up by identity: build before patching
        p = build_problem(d["topology_seed"], d["band"])
    try:
        for fc in fcs:
            dc.FUNCTIONS[idx] = orig if fc == 0 else _pd(fc)
            r = make_probe(p, engine="fast")(np.asarray(d["x"])[None])
            out.append(dict(fc=fc, loss=float(r["loss"][0]), penalty=float(r["penalty"][0])))
    finally:
        dc.FUNCTIONS[idx] = orig
    return out


def main():
    from lab.stability.designs import design_set

    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--fcs", nargs="*", type=float, default=[0, 0.1, 1, 3, 10, 100, 1e3, 1e4, 1e5])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    for d in design_set(a.set):
        if a.ids and d["id"] not in a.ids:
            continue
        row = dict(id=d["id"], arm=d["arm"], band=d["band"], stored=d["loss"], cost=loss_with_control(d, a.fcs))
        with open(a.out, "a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
