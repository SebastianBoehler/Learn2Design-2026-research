"""`lab gap`: our four-hour curves on the ten Round 4 cases against the leaders' official checkpoint means.

Leaders: fused2/data/official-round4/checkpoint_summary.csv (official H100 runs; intermediate checkpoints are
conservative upper bounds). Ours: GS1-G (Galvani A100, ctl / global40 / anneal40, one run per case) and every lab
batch on the r4 stage. Cross-hardware: Galvani A100-PCIE is slower than the official H100s, so the gap is a bound.
"""
import csv

import numpy as np

from . import curves as CV
from . import paths as P
from . import runs as RU

MARKS = (15, 30, 60, 120, 240)
LEADERS = tuple(P.GAP["leaders"])


def leaders(names=LEADERS):
    out = {}
    with open(P.OFFICIAL / "checkpoint_summary.csv") as fh:
        for r in csv.DictReader(fh):
            if r["participant_id"] in names:
                out.setdefault(r["participant_id"], {})[int(float(r["elapsed_minutes"]))] = float(
                    r["mean_best_feasible_loss"])
    return out


def ours():
    """{arm: {minute: mean over the cases with a value}} plus per-arm case counts."""
    arms = {}
    d = P.GAP["our_arms_dir"]
    for arm in P.GAP["our_arms"]:
        arms[f"{P.GAP['label']} {arm}"] = [CV.curve(d, f"{arm}-{c}") for c, _, _ in P.official_cases("r4")]
    for b, rs in RU.batches().items():
        if rs[0]["stage"] == "r4":
            arms[f"lab {b}"] = [CV.curve(P.RAW / b, r["key"]) for r in rs]
    out = {}
    for a, cs in arms.items():
        cs = [c for c in cs if c]
        if cs:
            out[a] = dict(n=len(cs), marks={m: _mean([CV.at(c, m * 60) for c in cs]) for m in MARKS})
    return out


def _mean(v):
    v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else None


def run():
    led, me = leaders(), ours()
    best = {m: min((v["marks"][m] for v in me.values() if v["marks"][m] is not None), default=None) for m in MARKS}
    top = {m: min((v[m] for v in led.values() if m in v), default=None) for m in MARKS}
    gap = {m: (best[m] - top[m]) if best[m] is not None and top[m] is not None else None for m in MARKS}
    return dict(leaders=led, ours=me, best_ours=best, best_leader=top, gap=gap,
                note="ours: Galvani A100, leaders: official H100; intermediate official checkpoints are upper bounds")


def text(r):
    hdr = "arm".ljust(28) + "".join(f"{m:>9}m" for m in MARKS)
    lines = [hdr]
    for name, v in r["leaders"].items():
        lines.append(f"{name:<28}" + "".join(f"{v.get(m, float('nan')):>+10.3f}" for m in MARKS))
    for name, v in r["ours"].items():
        lines.append(f"{name + ' (n=' + str(v['n']) + ')':<28}" +
                     "".join(f"{x:>+10.3f}" if x is not None else f"{'-':>10}" for x in v["marks"].values()))
    lines.append(f"{'gap best-ours - best-leader':<28}" +
                 "".join(f"{x:>+10.3f}" if x is not None else f"{'-':>10}" for x in r["gap"].values()))
    lines.append(r["note"])
    return "\n".join(lines)
