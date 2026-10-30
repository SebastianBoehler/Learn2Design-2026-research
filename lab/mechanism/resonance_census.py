"""Parameter-only census of cavity states in library designs (Oct 25; feasibility check, no simulation).

    ../../../.venv/bin/python -m lab.mechanism.resonance_census \
        --library .journal/day-review-20261011/fused2/assets/endpoint_library.json --out OUT.json

For every library entry with loss < 0 it counts, over the 24 inter-element spaces of the 3x3 UIFO (the
length keys), the spaces whose two end mirrors are both non-transparent (R > 0.01, "cavities") and both
high-R (R > 0.99). For each HR-HR cavity it estimates the detuning in half-linewidths from the two end
tunings, delta/gamma = 4 dev / (T_a + T_b), where dev (rad) is the distance of the combined one-way tuning
from the nearest multiple of 90 deg (resonant or anti-resonant). Sum and difference of the end tunings
are both reported because the sign convention is not identifiable from parameters alone. Intra-cell
spaces and paths through beamsplitters are ignored, so this bounds the counts; it does not classify
states (that needs carrier-power scans, see docs/research/2026-10-25-resonance-enumeration-protocol.md).
"""

from __future__ import annotations

import argparse
import json
import re

import numpy as np

TRANSPARENT, HIGH_R = 0.01, 0.99
SPACE = re.compile(r"([a-z]+\d\d_[a-z]+\d\d)")


def split(kv: dict) -> tuple[dict, dict]:
    """Reflectivity and tuning per component name from a library key-value dict."""
    refl, tune = {}, {}
    for k, v in kv.items():
        name = k.split("|")[0].strip("'")
        if k.endswith("'reflectivity'"):
            refl[name] = float(v)
        elif k.endswith("'tuning'"):
            tune[name] = float(v)
    return refl, tune


def cavity_rows(kv: dict) -> tuple[int, int, list[tuple[float, float]]]:
    """(# cavities, # HR-HR cavities, [(delta/gamma by sum, by difference)] per HR-HR cavity)."""
    refl, tune = split(kv)
    n_cav = n_hr = 0
    rows = []
    for k in kv:
        if "length" not in k:
            continue
        for space in SPACE.findall(k):
            a, b = space.split("_")
            if a not in refl or b not in refl:
                continue
            n_cav += refl[a] > TRANSPARENT and refl[b] > TRANSPARENT
            if refl[a] <= HIGH_R or refl[b] <= HIGH_R:
                continue
            n_hr += 1
            width = (1 - refl[a]) + (1 - refl[b])
            dg = []
            for phase in (tune[a] + tune[b], tune[a] - tune[b]):
                m = np.mod(phase, 90.0)
                dg.append(float(np.deg2rad(min(m, 90.0 - m)) * 4 / width))
            rows.append(tuple(dg))
    return n_cav, n_hr, rows


def summarize(entries: list[dict]) -> dict:
    deep = [e for e in entries if e["loss"] < 0]
    counts, dgs = [], []
    for e in deep:
        n_cav, n_hr, rows = cavity_rows(e["kv"])
        counts.append((n_cav, n_hr))
        dgs.extend(rows)
    c, d = np.array(counts), np.array(dgs)
    q = lambda v: dict(
        median=float(np.median(v)),
        p25=float(np.percentile(v, 25)),
        p75=float(np.percentile(v, 75)),
        min=float(v.min()),
        max=float(v.max()),
    )
    shares = {
        conv: dict(
            below_0p1=float(np.mean(d[:, i] < 0.1)),
            from_0p1_to_3=float(np.mean((d[:, i] >= 0.1) & (d[:, i] < 3))),
            above_3=float(np.mean(d[:, i] >= 3)),
        )
        for i, conv in enumerate(("sum", "difference"))
    }
    return dict(
        designs=len(deep),
        topologies=len({e["topology_seed"] for e in deep}),
        cavities=q(c[:, 0]),
        hr_cavities=q(c[:, 1]),
        hr_cavity_rows=len(d),
        delta_over_gamma_shares=shares,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.library) as fh:
        out = summarize(json.load(fh)["entries"])
    out["library"] = a.library
    with open(a.out, "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
