"""GS1-G readout (docs/research/2026-11-28-gs1-galvani-addendum.md; committed before any GS1-G run is scored).

Self-contained Galvani block: ctl, global40, anneal40 and rep2-long-4h on the ten Round 4 cases, one run each, same
cluster, same venv (Leonardo's package set, CUDA 12). Best feasible loss at 15/30/60/120/240 min; paired differences
per case with bootstrap 95 % CI (4000 resamples, seed 20261128, lab/gs1/readout.py's helpers) and wins/n. No pass/fail
cut; ~0.1 per case is the same-method noise floor. Never pooled with Leonardo. Separately and descriptively:
the CT1-lane Galvani runs (CT1 ctl/global, GS1 g40rep/g40c58 on c1/c6/c8/c9, old CUDA 13 venv), the Leonardo GS1
partials (whatever leo-* runs finished) and the official Round 4 leaders (H100, cross-hardware).

    .venv/bin/python lab/gs1/readout_galvani.py   # writes data/gs1-20261128/readout-galvani-g.txt/.json
"""
import importlib.util
import json
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("gs1_readout", Path(__file__).resolve().parent / "readout.py")
RO = importlib.util.module_from_spec(_spec)  # lab/gs1/readout.py (pre-registered helpers, unchanged)
_spec.loader.exec_module(RO)

DATA = RO.DATA
RAW = DATA / "raw/galvani-g-gs1g"
R4 = [f"r4-c{i}" for i in range(1, 11)]
ARMS = ("ctl", "global40", "anneal40", "rep2-long-4h")
PRIMARY = [("global40", "ctl"), ("anneal40", "global40"), ("anneal40", "ctl"), ("rep2-long-4h", "ctl")]
SECONDARY = [("rep2-long-4h", "global40"), ("anneal40", "rep2-long-4h")] + \
            [(a, b) for a in ARMS for b in RO.LEADERS]
CT1_LANE = [("gal-g-ctl", "ct1-ctl"), ("gal-g-global40", "ct1-global"), ("gal-g-global40", "g40rep"),
            ("gal-g-ctl", "h2h-ctl"), ("gal-g-global40", "leo-global40")]


def load():
    curves, runs, missing = {c: {} for c in R4}, {}, []
    for c in R4:
        for arm in ARMS:
            name = f"{arm}-{c}"
            if arm == "rep2-long-4h":
                cur = RO.hx1_curve(RAW, name)
                (curves[c].__setitem__(arm, cur) if cur else missing.append(f"{name} (absent)"))
                continue
            r, st = RO.s2_result(RAW / name / "result.json")
            if r is None:
                missing.append(f"{name} ({st})")
                continue
            curves[c][arm] = r["curve"]
            runs[(arm, c)] = dict(imputed=False, ct1=r.get("ct1", {}), host=r.get("host"), job=r.get("job_id"))
    leo, _, _ = RO.load_leonardo()
    for c in R4:
        for b in RO.LEADERS:
            if b in leo[c]:
                curves[c][b] = leo[c][b]
    return curves, runs, missing, leo


def cross(out, js, curves, leo):
    """CT1-lane Galvani runs (old venv) and Leonardo curves next to GS1-G on the same cases (descriptive)."""
    _, gcur = RO.load_galvani()
    mix = {c: {} for c in R4}
    for c in R4:
        mix[c].update({f"gal-g-{a}": curves[c][a] for a in ("ctl", "global40") if a in curves[c]})
        mix[c].update(gcur.get(c, {}))
        mix[c].update({k: leo[c][k] for k in ("h2h-ctl",) if k in leo[c]})
        if "global40" in leo[c]:
            mix[c]["leo-global40"] = leo[c]["global40"]
    RO.table(out, js, mix, R4, ("gal-g-ctl", "ct1-ctl", "h2h-ctl", "gal-g-global40", "ct1-global", "g40rep",
                                "g40c58", "leo-global40"), CT1_LANE, (14400,), "cross-venv-cluster (descriptive)")


def leo_partials(out):
    """Leonardo GS1 4-h runs that finished before the move (reported, never paired across clusters)."""
    out.append("-- Leonardo GS1 partials (4-h runs that finished; Leonardo only)")
    leo, _, missing = RO.load_leonardo()
    for c in R4:
        for a in RO.ARMS4:
            if a in leo[c]:
                v = [RO.at(leo[c][a], m) for m in RO.MARKS]
                ctl = RO.at(leo[c]["h2h-ctl"], 14400)
                out.append(f"   {a}-{c}: " + " ".join("." if x is None else f"{x:+.3f}" for x in v) +
                           f"   (h2h-ctl at 240 min {ctl:+.3f})")


def main():
    out, js = [], {}
    curves, runs, missing, leo = load()
    out.append(f"GS1-G readout (Galvani, venv-cu12); missing runs: {missing or 'none'}")
    RO.table(out, js, curves, R4, (*ARMS, *RO.LEADERS), PRIMARY + SECONDARY, RO.MARKS, "galvani-g-r4")
    cross(out, js, curves, leo)
    leo_partials(out)
    out.append("-- commits (objective clock; lineages = distinct locked best points seen, sampled)")
    for (arm, c), info in sorted(runs.items()):
        if arm != "ctl":
            out.append(RO.commit_line(arm, c, info))
    per = {f"{a}-{c}": RO.at(curves[c].get(a, []), 14400) for c in R4 for a in ARMS}
    js["final_240"] = per
    js["mean_240"] = {a: float(np.mean([v for k, v in per.items() if k.startswith(a + "-r4") and v is not None]))
                      for a in ARMS if any(v is not None for k, v in per.items() if k.startswith(a + "-r4"))}
    txt = "\n".join(out)
    (DATA / "readout-galvani-g.txt").write_text(txt + "\n")
    (DATA / "readout-galvani-g.json").write_text(json.dumps(js, indent=1, default=str))
    print(txt)


if __name__ == "__main__":
    main()
