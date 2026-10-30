"""Loss-per-surface sweep: where does a design stop beating Voyager? (Oct 21, post-competition)

    PYTHONPATH=.:<differometor-fast>/src .venv/bin/python -m lab.realistic_noise.sweep --ids ID ... --out FILE.json

Competition model otherwise (eta 1, no injection loss, no classical noise); the Voyager reference is
recomputed at every loss. Also reports the loss against the fixed competition reference and the
optomechanical split at each loss (all masses rigid), to show what the extra loss removes.
"""

from __future__ import annotations

import argparse
import json

import numpy as np

from lab.realistic_noise import model as M
from lab.realistic_noise.run import design_set, problem_for

LOSSES = [0.0, 2.5e-6, 5e-6, 6e-6, 7e-6, 8e-6, 10e-6, 15e-6, 30e-6, 100e-6]


def sens(e):
    return np.sqrt(e["q"] ** 2 + e["a"] ** 2 + e["f"] ** 2) / e["T"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    designs = {d["id"]: d for d in design_set()}
    out, refs = [], {}
    for i in a.ids:
        d = designs[i]
        p = problem_for(d["topology_seed"], d["band"])
        band = d["band"] or "broadband"
        if band not in refs:
            vm = M.for_voyager(p._frequencies)
            refs[band] = {l: sens(vm.evaluate(np.zeros(0), loss=l)) for l in LOSSES}
        comp_ref = np.asarray(p._target_sensitivities).squeeze()
        m = M.for_problem(p)
        x = np.asarray(d["x"], float)
        rigid = x.copy()
        for c, q, j in m.members:
            if q == "mass":
                rigid[j] = M.RIGID
        rows = []
        for l in LOSSES:
            s, sr = sens(m.evaluate(x, loss=l)), refs[band][l]
            s_rigid = sens(m.evaluate(rigid, loss=l))
            rows.append(
                dict(
                    loss=l,
                    vs_same_ref=float(np.mean(np.log10(s / sr))),
                    vs_comp_ref=float(np.mean(np.log10(s / comp_ref))),
                    ref_vs_comp=float(np.mean(np.log10(sr / comp_ref))),
                    rigid_vs_same_ref=float(np.mean(np.log10(s_rigid / sr))),
                )
            )
            print(
                f"{i} loss {l * 1e6:5.1f} ppm: {rows[-1]['vs_same_ref']:+.3f} (rigid {rows[-1]['rigid_vs_same_ref']:+.3f})",
                flush=True,
            )
        out.append(dict(id=i, band=band, group=d["group"], rows=rows))
        with open(a.out, "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
