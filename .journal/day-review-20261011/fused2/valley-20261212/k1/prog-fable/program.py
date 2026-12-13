"""Start law for VALLEY lanes on any UIFO topology (K1 program task).

Three families, all built without a simulator call or objective evaluation:

F1  A Michelson interferometer routed through the grid: a real beamsplitter cell, two
    equal 4 km arms (one horizontal, one vertical, so the strain signal is differential
    and laser noise is common), optional arm cavities and power recycling on resonance,
    a small dark-fringe offset, heavy test masses, and the laser power set so that every
    power limit holds with a margin.
F2  Random interferometers whose laser powers are scaled onto the feasible side of the
    power limits (the carrier field is linear in the laser amplitudes).
F3  The best rejects, continued from their 500-query points.

The power statements come from a plane-wave carrier (DC) model of the grid written here
from the public component conventions: mirrors r = sqrt(R) e^{+-2i phi}, t = i sqrt(T),
beamsplitters the same with phi cos(45 deg), ideal directional beamsplitters, lossless
spaces. It gives port powers only; it does not compute sensitivity.
"""
from __future__ import annotations

import math
import re

import numpy as np

SIDES = "ltrb"
OPP = {"l": "r", "r": "l", "t": "b", "b": "t"}
OFF = {"l": (0, -1), "r": (0, 1), "t": (-1, 0), "b": (1, 0)}
# Beamsplitter port (l, t, r, b) wired to the cell mirrors (ml, mt, mr, mb), per orientation.
PORTS = {"left": "ltrb", "top": "bltr", "right": "rblt", "bottom": "trbl"}
ORIENT = ("left", "right", "top", "bottom")
BS_REFLECT = {"l": "t", "t": "l", "r": "b", "b": "r"}
DBS_ROUTE = {"l": "r", "t": "l", "r": "b", "b": "t"}
LOSS = 5e-6
HARD, SOFT, DET, LO_POWER = 3.5e6, 2e3, 1e-2, 1e-2
COS45 = math.cos(math.radians(45.0))
KEY = re.compile(r"'([^']+)'(?:\||,\s*)'([^']+)'")


class Net:
    """Topology, parameter index and the carrier model of one rejects file."""

    def __init__(self, rejects):
        P = rejects["parameters"]
        self.P, self.dim = P, len(P)
        self.low = np.array([float(p["low"]) for p in P])
        self.high = np.array([float(p["high"]) for p in P])
        self.idx = {}
        for i, p in enumerate(P):
            for name, prop in KEY.findall(p["key"]):
                self.idx[(name, prop)] = i
        inner, edge = rejects["topology"].split("-")
        n = self.n = int(round(math.sqrt(len(inner))))
        if n * n != len(inner) or len(edge) != 4 * n:
            raise ValueError("unexpected topology string")
        self.cells = {}
        for k, ch in enumerate(inner):
            j = ord(ch) - 65
            self.cells[(k // n + 1, k % n + 1)] = ("B" if j < 4 else "D", ORIENT[j % 4])
        pos = [(0, c) for c in range(1, n + 1)]
        for r in range(1, n + 1):
            pos += [(r, 0), (r, n + 1)]
        pos += [(n + 1, c) for c in range(1, n + 1)]
        self.bnd = dict(zip(pos, edge))
        self._wire()

    # ---- names -------------------------------------------------------------------
    @staticmethod
    def mirror(cell, side):
        return f"m{side}{cell[0]}{cell[1]}"

    def face(self, cell, side):
        """Mirror on the far side of the space leaving `cell` through `side`, the name of
        that space and the boundary position (or None)."""
        x, y = cell
        nb = (x + OFF[side][0], y + OFF[side][1])
        a, b = self.mirror(cell, side), None
        if nb in self.cells:
            b = self.mirror(nb, OPP[side])
            name = f"{a}_{b}" if side in "rt" else f"{b}_{a}"
            return b, name, None
        b = f"m{nb[0]}{nb[1]}"
        name = f"{b}_{a}" if side in "lt" else f"{a}_{b}"
        return b, name, nb

    def cell_out(self, cell, s_in, mode):
        kind, orient = self.cells[cell]
        ports = PORTS[orient]
        p = ports[SIDES.index(s_in)]
        q = DBS_ROUTE[p] if kind == "D" else (OPP[p] if mode == "T" else BS_REFLECT[p])
        return SIDES[ports.index(q)]

    # ---- carrier model -------------------------------------------------------------
    def _wire(self):
        base, count = {}, 0
        for name, size in self._components():
            base[name] = count
            count += size
        self.base, self.N = base, count
        partner = -np.ones(count, dtype=int)

        def link(p, q):
            partner[p], partner[q] = q, p

        self.mirrors, self.splitters, self.routers = [], [], []
        self.lasers, self.lo, self.det_ports = [], [], []
        for cell, (kind, orient) in self.cells.items():
            c = base[f"center{cell[0]}{cell[1]}"]
            has = (f"center{cell[0]}{cell[1]}", "reflectivity") in self.idx
            if has != (kind == "B"):
                raise ValueError("topology string and parameters disagree")
            if kind == "B":
                self.splitters.append((c, *self._pair(f"center{cell[0]}{cell[1]}")))
            else:
                self.routers.append(c)
            for k, side in enumerate(SIDES):
                m = self.mirror(cell, side)
                self.mirrors.append((base[m], *self._pair(m, True)))
                link(c + SIDES.index(PORTS[orient][k]), base[m])
                other, _, at = self.face(cell, side)
                if at is None and side in "rb":
                    link(base[m] + 1, base[other] + 1)
                elif at is not None:
                    link(base[m] + 1, base[other] + 1)
        for at, ch in self.bnd.items():
            m = f"m{at[0]}{at[1]}"
            self.mirrors.append((base[m], *self._pair(m, True)))
            src = f"boundary{at[0]}{at[1]}"
            if ch == "L":
                self.lasers.append((base[m], self.idx[(src, "power")], at))
            elif ch == "D":
                self.det_ports.append(base[m])
            elif ch == "H":
                h = base[src + "bhbs"]
                self.splitters.append((h, *self._pair(src + "bhbs")))
                link(base[m], h)
                self.lo.append(h + 3)
                self.det_ports += [h + 1, h + 2]
            elif ch != "S":
                raise ValueError("unknown boundary code")
        if not self.det_ports:
            raise ValueError("no detector")
        self.partner = partner
        self.conn = np.flatnonzero(partner >= 0)

    def _components(self):
        for cell in self.cells:
            yield f"center{cell[0]}{cell[1]}", 4
            for side in SIDES:
                yield self.mirror(cell, side), 2
        for at, ch in self.bnd.items():
            yield f"m{at[0]}{at[1]}", 2
            if ch == "H":
                yield f"boundary{at[0]}{at[1]}bhbs", 4

    def _pair(self, name, required=False):
        r, t = self.idx.get((name, "reflectivity")), self.idx.get((name, "tuning"))
        if required and (r is None or t is None):
            raise ValueError(f"missing mirror parameters for {name}")
        return r, t

    def fields(self, X):
        """Carrier amplitudes (sqrt W) entering and leaving every port, for a batch."""
        X = np.atleast_2d(np.asarray(X, dtype=float))
        B, N = X.shape[0], self.N
        S = np.zeros((B, N, N), dtype=complex)
        for b, ir, it in self.mirrors:
            R, ph = X[:, ir], 2.0 * np.radians(X[:, it])
            r, t = np.sqrt((1 - LOSS) * R), 1j * np.sqrt((1 - LOSS) * (1 - R))
            S[:, b, b], S[:, b + 1, b + 1] = r * np.exp(1j * ph), r * np.exp(-1j * ph)
            S[:, b, b + 1] = S[:, b + 1, b] = t
        for b, ir, it in self.splitters:
            R = X[:, ir] if ir is not None else np.full(B, 0.5)
            ph = 2.0 * np.radians(X[:, it]) * COS45 if it is not None else np.zeros(B)
            r, t = np.sqrt((1 - LOSS) * R), 1j * np.sqrt((1 - LOSS) * (1 - R))
            rl, rr = r * np.exp(1j * ph), r * np.exp(-1j * ph)
            S[:, b, b + 1] = S[:, b + 1, b] = rl
            S[:, b + 2, b + 3] = S[:, b + 3, b + 2] = rr
            S[:, b, b + 2] = S[:, b + 2, b] = t
            S[:, b + 1, b + 3] = S[:, b + 3, b + 1] = t
        for b in self.routers:
            S[:, b + 2, b] = S[:, b, b + 1] = S[:, b + 3, b + 2] = S[:, b + 1, b + 3] = 1.0
        src = np.zeros((B, N), dtype=complex)
        for p, ip, _ in self.lasers:
            src[:, p] = np.sqrt(np.maximum(X[:, ip], 0.0))
        for p in self.lo:
            src[:, p] = math.sqrt(LO_POWER)
        A = np.zeros((B, N, N), dtype=complex)
        A[:, :, self.partner[self.conn]] = -S[:, :, self.conn]
        A[:, np.arange(N), np.arange(N)] += 1.0
        out = np.linalg.solve(A, (S @ src[:, :, None]))[:, :, 0]
        inn = src.copy()
        inn[:, self.conn] += out[:, self.partner[self.conn]]
        return inn, out

    def ratios(self, X):
        """(detector power / limit, largest other power / its limit) for a batch."""
        inn, out = self.fields(X)
        pout = np.abs(out) ** 2
        p = np.maximum(np.abs(inn) ** 2, pout)
        worst = np.zeros(p.shape[0])
        mb = np.array([m[0] for m in self.mirrors])
        left, right = p[:, mb], p[:, mb + 1]
        worst = np.maximum(worst, np.maximum(left, right).max(1) / HARD)
        worst = np.maximum(worst, np.minimum(left, right).max(1) / SOFT)
        if self.splitters:
            sb = np.array([s[0] for s in self.splitters])
            a, b = np.maximum(p[:, sb], p[:, sb + 1]), np.maximum(p[:, sb + 2], p[:, sb + 3])
            worst = np.maximum(worst, np.maximum(a, b).max(1) / HARD)
            worst = np.maximum(worst, np.minimum(a, b).max(1) / SOFT)
        if self.routers:
            rb = np.array(self.routers)[:, None] + np.arange(4)[None, :]
            worst = np.maximum(worst, p[:, rb.ravel()].max(1) / SOFT)
        return pout[:, self.det_ports].max(1) / DET, worst


# ---- Michelson layouts ---------------------------------------------------------------
def _walk(net, cell, s_in, mich, det, modes, seen, path, found, depth=7, budget=None):
    """Enumerate light routes cell by cell. A beamsplitter cell either transmits or
    reflects everything (its mode), a directional cell routes, and a closed cell mirror
    may send the beam back into its own cell (a bounce). Records every arrival at the
    Michelson cell (with the side entered) and every exit towards the detector (None)."""
    if cell == mich:
        found.append((s_in, list(path), dict(modes)))
        return
    budget = [40000] if budget is None else budget
    budget[0] -= 1
    if (cell, s_in) in seen or len(path) >= depth or budget[0] < 0:
        return
    seen = seen | {(cell, s_in)}
    kind = net.cells[cell][0]
    options = ("D",) if kind == "D" else ((modes[cell],) if cell in modes else ("T", "R"))
    for mode in options:
        s_out = net.cell_out(cell, s_in, mode)
        nb = (cell[0] + OFF[s_out][0], cell[1] + OFF[s_out][1])
        new = modes if kind == "D" else {**modes, cell: mode}
        path.append((cell, s_in, s_out, False))
        if nb in net.cells:
            _walk(net, nb, OPP[s_out], mich, det, new, seen, path, found, depth, budget)
        elif nb == det:
            found.append((None, list(path), dict(new)))
        path[-1] = (cell, s_in, s_out, True)
        _walk(net, cell, s_out, mich, det, new, seen, path, found, depth, budget)
        path.pop()


def _needs(net, path, mich):
    """Mirror states a route needs ('clear' or 'closed'), or None if it contradicts itself."""
    need = {}

    def put(name, state):
        return need.setdefault(name, state) == state

    if path and not put(net.mirror(path[0][0], path[0][1]), "clear"):
        return None
    for cell, _, s_out, bounce in path:
        if not put(net.mirror(cell, s_out), "closed" if bounce else "clear"):
            return None
        nb = (cell[0] + OFF[s_out][0], cell[1] + OFF[s_out][1])
        if not bounce and nb in net.cells and nb != mich and not put(net.mirror(nb, OPP[s_out]), "clear"):
            return None
    return need


def _cost(net, path, directional=0.0):
    return (len(path) + 0.25 * sum(step[3] for step in path)
            + directional * sum(net.cells[step[0]][0] == "D" for step in path))


def _entry(net, at):
    n = net.n
    if at[1] == 0:
        return (at[0], 1), "l"
    if at[1] == n + 1:
        return (at[0], n), "r"
    return ((1, at[1]), "t") if at[0] == 0 else ((n, at[1]), "b")


def layouts(net, keep=24):
    """Every (beamsplitter cell, input side) that gives a Michelson with a laser route to
    the input, two arms and a route from the dark port to the detector; cheapest first."""
    det = next(at for at, ch in net.bnd.items() if ch in "DH")
    found = []
    for mich, (kind, _) in net.cells.items():
        if kind != "B":
            continue
        arrivals = {s: [] for s in SIDES}
        for _, ip, at in net.lasers:
            cell, side = _entry(net, at)
            routes = []
            _walk(net, cell, side, mich, det, {}, frozenset(), [], routes)
            for s, path, modes in routes:
                need = None if s is None else _needs(net, path, mich)
                if need is not None:
                    arrivals[s].append((_cost(net, path, 0.75), path, modes, need, at, ip))
        for s_in in SIDES:
            a1, a2 = OPP[s_in], net.cell_out(mich, s_in, "R")
            s_out = OPP[a2]
            arms, fixed = [], {}
            for a in (a1, a2):
                end, space, at = net.face(mich, a)
                if at == det or (space, "length") not in net.idx:
                    break
                arms.append((net.mirror(mich, a), end, net.idx[(space, "length")]))
                fixed[end] = "closed"
            ins = sorted(arrivals[s_in], key=lambda r: r[0])[:keep]
            if len(arms) < 2 or not ins:
                continue
            nb = (mich[0] + OFF[s_out][0], mich[1] + OFF[s_out][1])
            outs = []
            if nb in net.cells:
                routes = []
                _walk(net, nb, OPP[s_out], mich, det, {}, frozenset(), [], routes)
                for s, path, modes in routes:
                    need = _needs(net, path, mich) if s is None else None
                    if need is not None:
                        outs.append((_cost(net, path), path, modes, need))
                outs = sorted(outs, key=lambda r: r[0])[:keep]
            elif nb == det:
                outs.append((0.0, [], {}, {}))
            best = None
            for ca, pa, ma, na, at, ip in ins:
                for cb, pb, mb, nb_need in outs:
                    if best is not None and ca + cb >= best[0]:
                        continue
                    need = {**fixed, f"m{at[0]}{at[1]}": "clear", f"m{det[0]}{det[1]}": "clear"}
                    ok = all(ma[c] == mb[c] for c in ma if c in mb)
                    for part in (na, nb_need):
                        for name, state in part.items():
                            ok = ok and need.setdefault(name, state) == state
                    if ok:
                        best = (ca + cb, {"cost": ca + cb, "mich": mich, "in": s_in, "out": s_out,
                                          "arms": arms, "laser": at, "power": ip, "det": det,
                                          "need": need, "modes": {**ma, **mb}})
            if best is not None:
                found.append(best[1])
    found.sort(key=lambda d: (d["cost"], d["mich"], d["in"]))
    return found


# ---- sampling helpers ------------------------------------------------------------------
class Law:
    def __init__(self, rejects, seed):
        self.net = net = Net(rejects)
        self.rng = np.random.default_rng([int(seed) & 0xFFFFFFFF, 0x4B31, net.dim])
        P = net.P
        self.prop = [p["property"] for p in P]
        self.by = {}
        for i, p in enumerate(P):
            self.by.setdefault(p["property"], []).append(i)
        self.lim = np.array([180.0 / float(p["chart_gamma"]) if p.get("chart_gamma") else np.nan
                             for p in P])
        self.margin = 1e-9 * (net.high - net.low)

    def setv(self, x, name, prop, value):
        i = self.net.idx.get((name, prop))
        if i is not None:
            x[i] = value

    def background(self, reflect="chart", lattice=False):
        """A random design: masses, lengths and powers uniform in the box, mirrors uniform
        in reflectivity or in chart radius, angles uniform or near the lattice where every
        cavity is resonant or anti-resonant, squeezing weak."""
        net, rng = self.net, self.rng
        x = np.empty(net.dim)
        for i, p in enumerate(net.P):
            lo, hi, u = net.low[i], net.high[i], rng.random()
            prop = p["property"]
            if not np.isnan(self.lim[i]):
                lim = self.lim[i]
                if lattice:
                    x[i] = (0.0 if rng.random() < 0.5 else lim) + rng.normal(0.0, 0.06 * lim)
                else:
                    x[i] = rng.uniform(-lim, lim)
            elif prop == "reflectivity" and "bhbs" in p["key"]:
                x[i] = 0.5 + 0.02 * (u - 0.5)
            elif prop == "reflectivity" and reflect == "chart":
                x[i] = lo + (hi - lo) * math.sin(0.5 * math.pi * u) ** 2
            elif prop == "db":
                x[i] = lo + (hi - lo) * 0.15 * u
            else:
                x[i] = lo + (hi - lo) * u
        return x

    def clean(self, x):
        """Put a design strictly inside the box and every polar angle inside its chart."""
        x = np.array(x, dtype=float)
        ang = ~np.isnan(self.lim)
        per = 2.0 * self.lim[ang]
        x[ang] = (x[ang] + self.lim[ang]) % per - self.lim[ang]
        x[ang] = np.clip(x[ang], -self.lim[ang] + 1e-6, self.lim[ang] - 1e-6)
        return np.clip(x, self.net.low + self.margin, self.net.high - self.margin)

    def cap(self, x, det_target, other_target):
        """Scale all laser powers together so the detector and the other power limits sit
        at or below the given fractions of their limits."""
        net = self.net
        ips = [ip for _, ip, _ in net.lasers]
        if not ips:
            return x
        if net.lo:
            dark = x.copy()
            dark[ips] = 0.0
            floor = float(net.ratios(self.clean(dark))[0][0])
            det_target = max(det_target, floor + 0.4 * (1.0 - floor))
        for _ in range(60):
            det, other = (float(v[0]) for v in net.ratios(self.clean(x)))
            s = min(det_target / max(det, 1e-300), other_target / max(other, 1e-300))
            if s >= 1.0:
                break
            x[ips] *= max(0.5 * s if net.lo else s, 1e-3)
        return x

    # ---- F1 ----------------------------------------------------------------------------
    def michelson(self, lay, nominal=False):
        """One Michelson start on a layout. `nominal` fixes the optical choices at mid
        values; the arm power it reaches grades the layout (stray paths lower it)."""
        net, rng, idx = self.net, self.rng, self.net.idx
        x = self.background(reflect="chart")
        heavy = lambda: 200.0 * (1.0 - rng.uniform(0.002, 0.2))
        clear = lambda: 10.0 ** rng.uniform(-5.0, -2.5)
        for _, ip, _ in net.lasers:
            x[ip] = 10.0 ** rng.uniform(-5.0, -3.5)
        for name, state in lay["need"].items():
            self.setv(x, name, "reflectivity", clear() if state == "clear" else 1.0 - 1e-9)
        for cell, mode in lay["modes"].items():
            name = f"center{cell[0]}{cell[1]}"
            self.setv(x, name, "reflectivity", 1e-9 if mode == "T" else 1.0 - 1e-9)
        mich = lay["mich"]
        bs = f"center{mich[0]}{mich[1]}"
        self.setv(x, bs, "reflectivity", 0.5)
        self.setv(x, bs, "tuning", 0.0)
        self.setv(x, bs + "sus", "mass", heavy())
        t_itm = None if rng.random() < 0.1 else 10.0 ** rng.uniform(-2.5, -0.6)
        t_prm = 10.0 ** rng.uniform(-1.7, -0.3) if rng.random() < 0.8 else None
        margin = rng.uniform(0.25, 0.8)
        target = rng.uniform(0.55, 0.75) if net.lo else 10.0 ** rng.uniform(-1.3, -0.3)
        if nominal:
            t_itm, t_prm, margin, target = 0.03, 0.1, 0.5, 0.65 if net.lo else 0.2
        length = 4000.0 * (1.0 - 10.0 ** rng.uniform(-4.0, -2.0))
        quarter = 90.0 - 1e-3
        for k, (itm, etm, il) in enumerate(lay["arms"]):
            x[il] = length
            self.setv(x, itm, "reflectivity", 1.0 - t_itm if t_itm else clear())
            self.setv(x, itm, "tuning", quarter * k)
            self.setv(x, etm, "reflectivity", 1.0 - 1e-9)
            self.setv(x, etm, "tuning", -quarter * k)
            self.setv(x, itm + "sus", "mass", heavy())
            self.setv(x, etm + "sus", "mass", heavy())
        prm, srm = net.mirror(mich, lay["in"]), net.mirror(mich, lay["out"])
        self.setv(x, prm + "sus", "mass", heavy())
        self.setv(x, srm + "sus", "mass", heavy())
        self.setv(x, srm, "reflectivity", 10.0 ** rng.uniform(-3.5, -1.0))
        self.setv(x, prm, "reflectivity", 1.0 - t_prm if t_prm else clear())
        end = idx[(lay["arms"][1][1], "tuning")]
        end_port = net.base[lay["arms"][0][1]] + 1
        x[lay["power"]] = 1.0
        if t_prm:  # choose the recycling-mirror tuning that builds the arm power up
            trial = np.repeat(x[None, :], 2, axis=0)
            trial[:, idx[(prm, "tuning")]] = (0.0, quarter)
            inn, _ = net.fields(self.clean(trial[0])[None, :])
            inn2, _ = net.fields(self.clean(trial[1])[None, :])
            x[idx[(prm, "tuning")]] = 0.0 if abs(inn[0, end_port]) >= abs(inn2[0, end_port]) else quarter
        _, other = net.ratios(self.clean(x))
        x[lay["power"]] = min(199.0, margin / max(float(other[0]), 1e-300))
        # dark-fringe offset: the smallest end-mirror detuning that puts the target power
        # on the detector (a carrier for direct readout; little is needed with homodyne)
        offsets = 10.0 ** np.linspace(-7.0, 0.7, 78)
        scan = np.repeat(x[None, :], offsets.size, axis=0)
        scan[:, end] += offsets * (1.0 if rng.random() < 0.5 else -1.0)
        det, _ = net.ratios(np.array([self.clean(row) for row in scan]))
        hit = np.flatnonzero(det >= target)
        k = int(hit[0]) if hit.size else int(np.argmax(det))
        if net.lo:  # the local oscillator is the carrier: any offset below the crossing
            k = int(rng.integers(0, max(1, k)))
        x = self.cap(scan[k].copy(), 0.9, 0.9)
        self.arm_power = float(abs(net.fields(self.clean(x))[0][0, end_port]) ** 2)
        return x

    # ---- F2 ----------------------------------------------------------------------------
    def random_feasible(self, k):
        x = self.background(reflect="chart" if k % 2 else "uniform", lattice=(k // 2) % 2 == 1)
        return self.cap(x, self.rng.uniform(0.3, 0.9), self.rng.uniform(0.3, 0.9))


def _fallback(rejects, n, seed):
    """Metadata-only law used if the topology cannot be modelled: best rejects, then box
    draws with low laser power."""
    P = rejects["parameters"]
    rng = np.random.default_rng([int(seed) & 0xFFFFFFFF, 0x4B32, len(P)])
    low = np.array([float(p["low"]) for p in P])
    high = np.array([float(p["high"]) for p in P])
    lim = np.array([180.0 / float(p["chart_gamma"]) if p.get("chart_gamma") else np.nan for p in P])
    ang = ~np.isnan(lim)
    rows = sorted(rejects.get("rejects", []), key=lambda r: (not r.get("feasible"), r.get("loss", 9e9)))
    out = [np.array(r["design"], dtype=float) for r in rows[: n // 3] if len(r["design"]) == len(P)]
    while len(out) < n:
        x = low + (high - low) * rng.random(len(P))
        x[ang] = rng.uniform(-lim[ang], lim[ang])
        for i, p in enumerate(P):
            if p["property"] == "power":
                x[i] = low[i] + (high[i] - low[i]) * 10.0 ** rng.uniform(-5.0, -2.0)
        out.append(x)
    X = np.array(out)
    X[:, ang] = np.clip((X[:, ang] + lim[ang]) % (2 * lim[ang]) - lim[ang], -lim[ang] + 1e-6, lim[ang] - 1e-6)
    m = 1e-9 * (high - low)
    return np.clip(X, low + m, high - m)


def _build(rejects, n, seed):
    law = Law(rejects, seed)
    net, rng = law.net, law.rng
    rows = [r for r in rejects.get("rejects", []) if len(r["design"]) == net.dim]
    rows.sort(key=lambda r: (not r.get("feasible"), r.get("loss", 9e9)))
    lays, grades = layouts(net)[:8], []
    for lay in lays:
        law.michelson(lay, nominal=True)
        grades.append(law.arm_power)
    lays = [lay for lay, g in zip(lays, grades) if g >= max(100.0, 0.2 * max(grades))][:5]
    n3 = min(len(rows), n // 4)
    n1 = (n * 5) // 8 if lays else 0
    n2 = n - n1 - n3
    out = []
    if lays:
        weight = np.array([0.6 ** k for k in range(len(lays))])
        counts = np.floor(n1 * weight / weight.sum()).astype(int)
        counts[0] += n1 - counts.sum()
        for lay, count in zip(lays, counts):
            out += [law.michelson(lay) for _ in range(int(count))]
    out += [law.random_feasible(k) for k in range(n2)]
    out += [np.array(r["design"], dtype=float) for r in rows[:n3]]
    X = np.array([law.clean(x) for x in out])
    det, other = net.ratios(X)
    for i in np.flatnonzero((np.maximum(det, other) > 0.999)[: n1 + n2]):
        X[i] = law.clean(law.cap(X[i].copy(), 0.9, 0.9))
    return X


def generate(rejects: dict, n: int, seed: int) -> list[list[float]]:
    n = int(n)
    try:
        X = _build(rejects, n, seed)
        if X.shape != (n, len(rejects["parameters"])) or not np.all(np.isfinite(X)):
            raise ValueError("bad design matrix")
    except Exception:
        X = _fallback(rejects, n, seed)
    # distinct rows: nudge any exact repeat along its first mass or length coordinate
    seen = set()
    for i in range(n):
        while X[i].tobytes() in seen:
            j = next((k for k, p in enumerate(rejects["parameters"]) if p["scale"] == "log"), 0)
            X[i, j] *= 1.0 + 1e-6 * (i + 1)
        seen.add(X[i].tobytes())
    return [[float(v) for v in row] for row in X]
