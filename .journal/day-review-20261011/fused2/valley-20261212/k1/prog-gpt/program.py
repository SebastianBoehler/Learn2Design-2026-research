"""Seed matched Fabry-Perot Michelsons embedded in the supplied optical grid."""

import math
import re

import numpy as np


# Physical directions run left, top, right, bottom. The shift maps them
# to the splitter's local ports, in that same order.
STEP = ((0, -1), (-1, 0), (0, 1), (1, 0))
SHIFT = dict(zip("ABCDEFGH", (0, 2, 3, 1) * 2))


def _adjacent(cell, direction):
    dr, dc = STEP[direction]
    return f"{int(cell[0]) + dr}{int(cell[1]) + dc}"


def _mirror(cell, direction):
    return "m" + "ltrb"[direction] + cell


def _far(cell, direction, grid):
    other = _adjacent(cell, direction)
    return _mirror(other, direction ^ 2) if other in grid else "m" + other


def _reflection(code, port):
    shift = SHIFT[code]
    return (((port + shift) % 4 ^ 1) - shift) % 4


def _paths(grid, cell, port, target, used):
    nxt = _adjacent(cell, port)
    if nxt in used:
        return
    if nxt not in grid:
        if nxt in target:
            yield (), nxt
        return
    # Close the two unused ports of a directional four-cycle with mirrors.
    # This leaves a two-port route for any choice of entry and exit.
    entry = port ^ 2
    code = grid[nxt]
    exits = (port, _reflection(code, entry)) if code <= "D" else range(4)
    for out in exits:
        if out == entry:
            continue
        for tail, edge in _paths(grid, nxt, out, target, used | {nxt}):
            yield ((nxt, entry, out),) + tail, edge


def _layouts(grid, lasers, detectors):
    for cell, code in grid.items():
        if code > "D":
            continue
        for bright in range(4):
            arms = (bright ^ 2, _reflection(code, bright))
            dark = arms[1] ^ 2
            for receive in _paths(grid, cell, dark, detectors, {cell}):
                used = {cell} | {hop[0] for hop in receive[0]}
                for send in _paths(grid, cell, bright, lasers, used):
                    yield cell, arms, bright, dark, send, receive


def _interferometer(rng, grid, layout, params, names, lengths):
    cell, arms, bright, dark, send, receive = layout
    pi = math.pi

    def logdraw(lo, hi):
        return math.exp(rng.uniform(math.log(lo), math.log(hi)))

    # Isolate all unused ports. Random phases break parasitic resonances.
    closed = 1 - 2e-10
    clear = 2e-10
    optics = {name: (closed, rng.uniform(-pi, pi))
              for name, prop in names if prop == "reflectivity"}
    for path, edge in (send, receive):
        optics["m" + edge] = clear, 0.
        for node, entry, out in path:
            optics[_mirror(node, entry)] = clear, 0.
            optics[_mirror(node, out)] = clear, 0.
            if grid[node] <= "D":
                optics["center" + node] = (clear if (entry ^ 2) == out else closed), 0.

    # Choose the input coupler and nominal recycling gain together.
    # G = (1 + r)/(1 - r) for a lossless, resonant power recycler.
    arm_t = logdraw(.0014, .008)
    gain = logdraw(8., 36.)
    pump = min(rng.uniform(650., 1870.), arm_t * rng.uniform(.72e6, 1.48e6))
    laser = min(195., pump / gain)
    pr = ((gain - 1) / (gain + 1)) ** 2

    # An antiresonant signal mirror broadens the arm pole. Draw the
    # desired effective arm transmission, not two independent couplings.
    broadening = logdraw(.025, .24) / arm_t
    sr = ((broadening - 1) / (broadening + 1)) ** 2
    detune = rng.choice([-1., 1.]) * logdraw(.002, 1.2)
    optics[_mirror(cell, bright)] = pr, 0.
    optics[_mirror(cell, dark)] = sr, pi + detune

    # Quadrature splitter reflection makes identical arm returns cancel
    # at the readout. Leave a small differential phase for DC readout.
    offset = logdraw(.0007, .036) * math.sqrt(broadening / pump)
    optics["center" + cell] = .5, rng.choice([-pi / 2, pi / 2])
    bh = "boundary" + receive[1] + "bhbs"
    if bh in optics:
        optics[bh] = .5, rng.uniform(-pi, pi)
        offset = 0.

    # Both ends face the long gap with their right ports. Opposite
    # microscopic tunings conserve round-trip phase in each arm.
    length = rng.uniform(3650., 3999.8)
    mass = rng.uniform(142., 199.9)
    active_masses, gaps = set(), set()
    for port, phase in zip(arms, (offset, -offset)):
        near, far = _mirror(cell, port), _far(cell, port, grid)
        optics[near] = 1 - arm_t, phase
        optics[far] = 1 - 2e-11, -phase
        active_masses.update((near + "sus", far + "sus"))
        gaps.add(lengths[near])

    values = []
    for i, ((name, prop), p) in enumerate(zip(names, params)):
        if prop == "reflectivity":
            x = optics[name][0]
        elif prop == "tuning":
            phase = (optics[name][1] + pi) % (2 * pi) - pi
            x = math.degrees(phase) / p["chart_gamma"]
        elif prop == "mass":
            x = mass if name in active_masses else rng.uniform(105., 199.)
        elif prop == "length":
            x = length if i in gaps else logdraw(.4, 80.)
        elif prop == "power":
            x = laser if name == "boundary" + send[1] else 1e-9
        elif prop == "db":
            x = rng.uniform(.2, 4.)
        elif prop == "angle":
            x = rng.uniform(-179., 179.) / p["chart_gamma"]
        else:
            raise ValueError(prop)
        values.append(x)
    return values


def _unrouted(rng, rows, params):
    # Some grids have no ordinary splitter or no disjoint routes. Keep
    # the better rejects' phase relationships and change slow coordinates.
    row = rows[int(rng.random() ** 2 * len(rows))]
    values = list(row["design"])
    drive = rng.uniform(.46, .97)
    for i, p in enumerate(params):
        if p["property"] == "length":
            values[i] = rng.uniform(.78, .999) * p["high"] if rng.random() < .6 else values[i]
        elif p["property"] == "mass":
            values[i] = rng.uniform(.65, .999) * p["high"]
        elif p["property"] == "power":
            values[i] *= drive
    return values


def generate(rejects: dict, n: int, seed: int) -> list[list[float]]:
    rng = np.random.default_rng(seed)
    params = rejects["parameters"]
    names = [(p["key"].split("'")[1], p["property"]) for p in params]
    lengths = {}
    for i, p in enumerate(params):
        if p["property"] == "length":
            for mirror in re.findall(r"m[ltrb]?\d\d", p["key"]):
                lengths[mirror] = i
    codes = rejects["topology"].split("-")[0]
    side = math.isqrt(len(codes))
    grid = {f"{i // side + 1}{i % side + 1}": c for i, c in enumerate(codes)}
    lasers = {name[-2:] for name, prop in names if prop == "power"}
    squeeze = {name[-2:] for name, prop in names if prop == "db"}
    edges = {name[1:] for name, _ in names if re.fullmatch(r"m\d\d", name)}
    layouts = list(_layouts(grid, lasers, edges - lasers - squeeze))
    if layouts:
        costs = [len(send[0]) + 1.3 * len(receive[0]) for *_, send, receive in layouts]
        weights = np.exp(-.8 * np.array(costs))
        picks = rng.choice(len(layouts), n, p=weights / weights.sum())
        designs = [_interferometer(rng, grid, layouts[j], params, names, lengths) for j in picks]
    else:
        rows = sorted(rejects["rejects"], key=lambda r: (not r["feasible"], r["loss"]))
        designs = [_unrouted(rng, rows, params) for _ in range(n)]

    low = np.array([p["low"] for p in params], dtype=float)
    high = np.array([p["high"] for p in params], dtype=float)
    for i, p in enumerate(params):
        if p["chart_gamma"]:
            limit = 180. / p["chart_gamma"]
            low[i], high[i] = max(low[i], -limit), min(high[i], limit)
    return np.clip(np.asarray(designs).reshape(n, len(params)),
                   np.nextafter(low, high), np.nextafter(high, low)).tolist()
