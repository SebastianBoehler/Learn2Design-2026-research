"""Cavity graph, carrier-power scans and pattern locks for the resonance-enumeration stage 0 (Oct 25).

Conventions (differometor/Finesse plane-wave, `differometor.components`): reflection from a mirror's left
side carries exp(+2i phi), from its right side exp(-2i phi); a carrier space contributes -1 per pass and
no length phase. A Fabry-Perot cavity between mirrors a and b therefore has round-trip phase
2 radians(psi) with psi = s_a phi_a + s_b phi_b (s = +1 if the cavity faces the element's left/top port,
-1 for right/bottom), resonant at psi = 0 mod 180 in isolation. Its half-width in psi is about
degrees((T_a + T_b) / 4). Couplings to the rest of the grid shift the measured peak; locks are therefore
done on measured carrier power, never on the analytic phase alone.

Only Fabry-Perot cavities (both ends mirrors with R > 0.01) are enumerated. Beamsplitter and
directional-beamsplitter paths and the cavities' common-mode phases are "routing" phases the pattern does
not fix. See docs/research/2026-10-25-resonance-enumeration-protocol.md.
"""

from __future__ import annotations

import numpy as np

MIN_R = 0.01
PLUS_SIDES = ("left", "top")
SCAN_DECADES = (-9.0, 1.95)  # psi offsets 1e-9 .. ~89 deg on both sides of the centre
SCAN_POINTS = 45
SCAN_PASSES = 6  # each refinement pass costs 2 * SCAN_POINTS + 1 carrier solves
MIN_CONTRAST = 2.0  # peak / trough power below this: no resonance found in the scan
DETUNED_MAX = 3.0  # |delta| in half-widths up to which a target is expressed in half-widths


def wrap90(d):
    """Wrap a psi difference into [-90, 90) (psi is 180-periodic)."""
    return (np.asarray(d, float) + 90.0) % 180.0 - 90.0


def cavities(problem, x, pair_index, port_index) -> list[dict]:
    """Fabry-Perot cavities of design x, ordered by decreasing finesse."""
    nodes = dict(problem._setup[0].nodes(data=True))
    out = []
    for u, v, d in problem._setup[0].edges(data=True):
        if nodes[u].get("component") != "mirror" or nodes[v].get("component") != "mirror":
            continue
        ends = []
        for name, side in ((u, d.get("source_port")), (v, d.get("target_port"))):
            r, t = pair_index.get((name, "reflectivity")), pair_index.get((name, "tuning"))
            p = port_index.get(f"{name}.{side}.out")
            if r is None or t is None or p is None or x[r] <= MIN_R:
                break
            ends.append(dict(name=name, sign=1.0 if side in PLUS_SIDES else -1.0, tuning=t, refl=r, port=int(p)))
        if len(ends) != 2:
            continue
        trans = sum(1.0 - x[e["refl"]] for e in ends)
        out.append(
            dict(
                name=f"{u}_{v}",
                ends=ends,
                T=float(trans),
                finesse=float(np.pi / max(trans, 1e-15)),
                hwhm_analytic=float(np.degrees(trans / 4.0)),
            )
        )
    return sorted(out, key=lambda c: -c["finesse"])


def psi(x, cav) -> float:
    return float(sum(e["sign"] * x[e["tuning"]] for e in cav["ends"]))


def shift_psi(x, cav, delta, lb, ub):
    """Copy of x with psi moved by delta (min-norm: half on each end), tunings kept in bounds mod 180."""
    y = np.array(x, float, copy=True)
    for e in cav["ends"]:
        j = e["tuning"]
        val = y[j] + e["sign"] * delta / 2.0
        while val > ub[j]:
            val -= 180.0
        while val < lb[j]:
            val += 180.0
        y[j] = val
    return y


def set_psi(x, cav, target, lb, ub):
    return shift_psi(x, cav, float(wrap90(target - psi(x, cav))), lb, ub)


def half_width(off, pw, k) -> float:
    """Distance from the peak at off[k] to where power falls to half, mean of the sides found."""
    half, widths = pw[k] / 2.0, []
    for step in (-1, 1):
        i = k
        while 0 <= i + step < len(off) and pw[i + step] > half:
            i += step
        j = i + step
        if 0 <= j < len(off):
            f = (pw[i] - half) / max(pw[i] - pw[j], 1e-300)
            widths.append(abs(off[i] + f * (off[j] - off[i]) - off[k]))
    return float(np.mean(widths)) if widths else float("nan")


def cavity_power(port_powers, cav) -> np.ndarray:
    """Circulating power of the cavity: the larger of its two travelling directions."""
    p = np.asarray(port_powers)
    return np.maximum(p[:, cav["ends"][0]["port"]], p[:, cav["ends"][1]["port"]])


def measure(x, cav, carrier_power, lb, ub) -> dict:
    """Scan psi around psi(x): peak offset, half-width, contrast and the design's own detuning.

    Offsets are relative to the current psi. delta = -peak / hwhm is the current point seen from the peak
    in half-widths. Passes: a log grid around the current point, then log grids around the best sample
    whose reach is twice the gap to its nearest sampled neighbour (narrow peaks far from the start).
    """
    off, pw = np.empty(0), np.empty(0)
    centre, reach = 0.0, 10 ** SCAN_DECADES[1]
    for _ in range(SCAN_PASSES):
        grid = centre + np.concatenate(
            [
                -np.logspace(SCAN_DECADES[0], np.log10(reach), SCAN_POINTS)[::-1],
                [0.0],
                np.logspace(SCAN_DECADES[0], np.log10(reach), SCAN_POINTS),
            ]
        )
        new = cavity_power(carrier_power(np.array([shift_psi(x, cav, o, lb, ub) for o in grid])), cav)
        off, pw = np.concatenate([off, grid]), np.concatenate([pw, new])
        order = np.argsort(off)
        off, pw = off[order], pw[order]
        k = int(np.argmax(pw))
        gaps = [off[k] - off[k - 1]] if k > 0 else []
        gaps += [off[k + 1] - off[k]] if k + 1 < len(off) else []
        centre, reach = float(off[k]), 2.0 * max(min(gaps), 10 ** SCAN_DECADES[0])
        if reach <= 1e-8:
            break
    k = int(np.argmax(pw))
    peak, hw = float(off[k]), half_width(off, pw, k)
    contrast = float(pw[k] / max(pw.min(), 1e-300))
    found = bool(contrast >= MIN_CONTRAST and np.isfinite(hw) and hw > 0)
    return dict(
        peak=peak,
        hwhm=hw,
        contrast=contrast,
        found=found,
        p_peak=float(pw[k]),
        delta=float(-peak / hw) if found else float("nan"),
        deg_from_peak=float(-peak),
    )


def target_of(meas: dict) -> dict:
    """Lock target that reproduces a measured state (from `measure` at the reference design)."""
    if meas["found"] and abs(meas["delta"]) <= DETUNED_MAX:
        return dict(delta=meas["delta"])
    return dict(deg=meas["deg_from_peak"])


def lock(x, cavs, targets, carrier_power, lb, ub, sweeps: int = 2) -> tuple[np.ndarray, list[dict]]:
    """Sequential (Gauss-Seidel) lock of each cavity to its target, in the given (finesse) order.

    targets[name] = dict(delta=d): place psi d half-widths from the measured peak; dict(deg=g): place it
    g degrees from the peak. A cavity whose scan finds no resonance keeps its psi (logged as failed).
    """
    y, log = np.array(x, float, copy=True), []
    for sweep in range(sweeps):
        for cav in cavs:
            tg = targets.get(cav["name"])
            if tg is None:
                continue
            m = measure(y, cav, carrier_power, lb, ub)
            if not m["found"]:
                log.append(dict(cavity=cav["name"], sweep=sweep, failed=True, contrast=m["contrast"]))
                continue
            move = m["peak"] + (tg["delta"] * m["hwhm"] if "delta" in tg else tg["deg"])
            y = shift_psi(y, cav, move, lb, ub)
            log.append(
                dict(cavity=cav["name"], sweep=sweep, failed=False, peak=m["peak"], hwhm=m["hwhm"], move=float(move))
            )
    return y, log
