"""GX1 readout (docs/research/2026-11-29-gx1-protocol.md; committed with the protocol, before any scored run).

Primary: C58 - BASE, PE - BASE, SPLIT - BASE, paired per Round 4 case on the mean of the two draws per arm, at
60/120/240 min (best feasible loss so far on the Objective clock), bootstrap 95 % CI over cases (4000 resamples,
seed 20261129), wins/n (first arm deeper). A case enters a contrast only with both draws of both arms. No pass/fail
cut. Also: seed-to-seed spread per arm (|draw 1 - draw 2| per case), per-draw contrasts (descriptive), SPLIT's
winning half, PE's hand-over overlap with the merit pick, commit points.

    .venv/bin/python lab/gx1/gx1_readout.py           # writes data/gx1-20261129/readout.txt/.json
    .venv/bin/python lab/gx1/gx1_readout.py cal       # PE lambda calibration on R3 dev (cal-readout.txt/.json)
"""
import json
import sys
from pathlib import Path

import numpy as np

F2 = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gx1-20261129"
GS1G = F2 / "data/gs1-20261128/raw/galvani-g-gs1g"
R4 = [f"r4-c{i}" for i in range(1, 11)]
ARMS = ("base", "c58", "pe", "split")
PAIRS = [("c58", "base"), ("pe", "base"), ("split", "base")]
MARKS = (3600, 7200, 14400)
CAL_CASES = ("r3-c1", "r3-c2", "r3-c3", "r3-c4")
CAL_LAMBDAS = (0.01, 0.03, 0.1)


def at(curve, s):
    v = [b for t, b, *_ in curve if t <= s and b is not None]
    return min(v) if v else None


def boot(d, n=4000, seed=20261129):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(seed).integers(0, len(d), (n, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def result(p):
    if not p.exists():
        return None, "absent"
    r = json.loads(p.read_text())
    return (r, "success") if r.get("status") == "success" and r.get("curve") else (None, r.get("status"))


def run_path(arm, draw, case, raw):
    if arm == "base" and draw == 1:
        return GS1G / f"global40-{case}" / "result.json"
    return raw / f"{arm}-d{draw}-{case}" / "result.json"


def load(raw):
    runs, missing = {}, []
    for c in R4:
        for arm in ARMS:
            for d in (1, 2):
                r, st = result(run_path(arm, d, c, raw))
                (runs.__setitem__((arm, d, c), r) if r else missing.append(f"{arm}-d{d}-{c} ({st})"))
    return runs, missing


def arm_mean(runs, arm, case, m):
    v = [at(runs[(arm, d, case)]["curve"], m) if (arm, d, case) in runs else None for d in (1, 2)]
    return None if any(x is None for x in v) else float(np.mean(v))


def contrast(diffs):
    if len(diffs) < 3:
        return dict(n=len(diffs), mean=None)
    mean, lo, hi = boot(diffs)
    return dict(n=len(diffs), mean=mean, lo=lo, hi=hi, wins=int(np.sum(np.asarray(diffs) < 0)))


def fmt(c):
    if c.get("mean") is None:
        return f"n={c['n']} (too few)"
    return f"{c['mean']:+.3f} ({c['lo']:+.3f}, {c['hi']:+.3f}) {c['wins']}/{c['n']}"


def split_info(r):
    halves = (r.get("ct1") or {}).get("gx1", {}).get("halves", [])
    if len(halves) < 2:
        return None
    t_b = halves[1]["t0"]
    a = at([p for p in r["curve"] if p[0] < t_b], 1e9)
    b = min([p[1] for p in r["curve"] if p[0] >= t_b] or [np.inf])
    return dict(t_b=t_b, best_a=a, best_b=None if not np.isfinite(b) else float(b),
                winner="B" if a is None or b < a else "A")


def main():
    raw = DATA / "raw/r4"
    runs, missing = load(raw)
    out, js = ["GX1 readout: best feasible loss so far, Galvani A100, ten R4 cases, two draws per arm"], {}
    out.append(f"runs loaded {len(runs)}/80; missing: {', '.join(missing) or 'none'}")
    out.append("-- per arm and case: mean of the two draws at 240 min (draw 1 / draw 2)")
    for c in R4:
        cells = []
        for arm in ARMS:
            v = [at(runs[(arm, d, c)]["curve"], 14400) if (arm, d, c) in runs else None for d in (1, 2)]
            cells.append(f"{arm} " + "/".join("." if x is None else f"{x:+.3f}" for x in v))
        out.append(f"   {c:6s} " + "   ".join(cells))
    js["means"] = {arm: {str(m): [arm_mean(runs, arm, c, m) for c in R4] for m in MARKS} for arm in ARMS}
    for arm in ARMS:
        col = [x for x in js["means"][arm]["14400"] if x is not None]
        out.append(f"   mean {arm}: {np.mean(col):+.3f} over {len(col)} cases" if col else f"   mean {arm}: -")
    out.append("-- primary contrasts (mean of two draws, paired per case): 60 / 120 / 240 min")
    js["primary"] = {}
    for a, b in PAIRS:
        row = {}
        for m in MARKS:
            d = [x - y for x, y in ((arm_mean(runs, a, c, m), arm_mean(runs, b, c, m)) for c in R4)
                 if x is not None and y is not None]
            row[str(m)] = contrast(d)
        js["primary"][f"{a}-{b}"] = row
        out.append(f"   {a} - {b}: " + " | ".join(fmt(row[str(m)]) for m in MARKS))
    out.append("-- seed-to-seed spread at 240 min: |draw 1 - draw 2| per case (mean, max, case of max)")
    js["spread"] = {}
    for arm in ARMS:
        s = {c: abs(at(runs[(arm, 1, c)]["curve"], 14400) - at(runs[(arm, 2, c)]["curve"], 14400))
             for c in R4 if (arm, 1, c) in runs and (arm, 2, c) in runs}
        if s:
            k = max(s, key=s.get)
            js["spread"][arm] = s
            out.append(f"   {arm}: mean {np.mean(list(s.values())):.3f}, max {s[k]:.3f} ({k}), n={len(s)}")
    out.append("-- per-draw contrasts at 240 min (descriptive)")
    for a, b in PAIRS:
        cells = []
        for d in (1, 2):
            diffs = [at(runs[(a, d, c)]["curve"], 14400) - at(runs[(b, d, c)]["curve"], 14400)
                     for c in R4 if (a, d, c) in runs and (b, d, c) in runs]
            cells.append(f"draw {d}: {fmt(contrast(diffs))}")
        out.append(f"   {a} - {b}: " + " | ".join(cells))
    out.append("-- SPLIT: best of half A / half B, winning half")
    js["split"] = {}
    for c in R4:
        for d in (1, 2):
            if ("split", d, c) in runs and (info := split_info(runs[("split", d, c)])):
                js["split"][f"d{d}-{c}"] = info
                a, b = info["best_a"], info["best_b"]
                out.append(f"   d{d} {c}: B opens {info['t_b']:.0f}s; A {a if a is None else round(a, 3)} "
                           f"B {b if b is None else round(b, 3)} -> {info['winner']}")
    out.append("-- PE: hand-over pick overlap with the merit pick (of 16), commit rows changed")
    for c in R4:
        for d in (1, 2):
            g = (runs.get(("pe", d, c)) or {}).get("ct1", {}).get("gx1", {})
            if g:
                ov = [h["overlap"] for h in g.get("handover", [])]
                ch = sum(k["rows_pe"] != k["rows_merit"] for k in g.get("checks", []))
                out.append(f"   d{d} {c}: overlap {ov}, commit rows changed at {ch} check(s)")
    out.append("-- commit point (objective s) per arm: draw 1 / draw 2")
    for c in R4:
        cells = []
        for arm in ARMS:
            cm = [((runs.get((arm, d, c)) or {}).get("ct1") or {}).get("commit") for d in (1, 2)]
            cells.append(f"{arm} " + "/".join("." if x is None else f"{x['t']:.0f}" for x in cm))
        out.append(f"   {c:6s} " + "   ".join(cells))
    (DATA / "readout.txt").write_text("\n".join(out) + "\n")
    (DATA / "readout.json").write_text(json.dumps(js, indent=1, default=float))
    print("\n".join(out))


def cal():
    raw = DATA / "raw/cal"
    out, js = ["GX1 PE lambda calibration: R3 dev c1-c4, one draw (draw 1), 4 h, Galvani"], {}
    for lam in CAL_LAMBDAS:
        v = {}
        for c in CAL_CASES:
            r, st = result(raw / f"pecal{lam:g}-d1-{c}" / "result.json")
            v[c] = at(r["curve"], 14400) if r else None
        ok = [x for x in v.values() if x is not None]
        js[str(lam)] = dict(cases=v, mean=float(np.mean(ok)) if len(ok) == len(CAL_CASES) else None)
        out.append(f"   lambda {lam:g}: " + " ".join("." if x is None else f"{x:+.3f}" for x in v.values()) +
                   f"   mean {js[str(lam)]['mean']}")
    done = {k: x["mean"] for k, x in js.items() if x["mean"] is not None}
    if len(done) == len(CAL_LAMBDAS):
        js["chosen"] = float(min(done, key=done.get))
        out.append(f"   chosen lambda (deepest mean at 240 min): {js['chosen']:g}")
    (DATA / "cal-readout.txt").write_text("\n".join(out) + "\n")
    (DATA / "cal-readout.json").write_text(json.dumps(js, indent=1))
    print("\n".join(out))


if __name__ == "__main__":
    cal() if sys.argv[1:] == ["cal"] else main()
