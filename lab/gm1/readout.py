"""GM1 offline-check readout (fixed before any sweep result was read): model starts vs lib-v5 transplants at equal count.

Per target and arm, from gm_sweep results (raw-<tag>/<case>-<arm>.json): best merit at step 0, 300 and 1500, the 8th
best at 1500, and how many of the 64 continued starts end below 0 (feasible and deeper than the shot-noise zero).
Paired over targets, every model arm minus lib (bootstrap 95 % CI over targets, 20000 draws, seed 0) and wins.

    .venv/bin/python lab/gm1/readout.py TAG [--ref lib]
"""
import json, sys
from pathlib import Path

import numpy as np

F2 = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gm1-20261129"


def metrics(r):
    c, d = r["curve"], r["deep_curve"]
    deep = np.sort(np.asarray(d["1500"]))
    return dict(b0=min(c["0"]), b300=min(c["300"]), b1500=float(deep[0]), e8=float(deep[7]),
                below0=int((deep < 0).sum()), n=r["n"])


def boot(diff, seed=0, draws=20000):
    diff = np.asarray(diff, float)
    rng = np.random.default_rng(seed)
    m = diff[rng.integers(len(diff), size=(draws, len(diff)))].mean(1)
    return float(diff.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def main():
    tag = sys.argv[1]
    ref = sys.argv[sys.argv.index("--ref") + 1] if "--ref" in sys.argv else "lib"
    raw = DATA / f"raw-{tag}"
    res = {}
    for f in sorted(raw.glob("*.json")):
        r = json.loads(f.read_text())
        for arm, v in r["arms"].items():
            res.setdefault(arm, {})[f.name.rsplit("-", 1)[0]] = metrics(v)
    cases = sorted(set.intersection(*(set(v) for v in res.values())), key=lambda c: int(c.split("c")[-1]))
    lines = [f"GM1 offline check {tag}: {len(cases)} targets with every arm ({', '.join(sorted(res))})", ""]
    lines.append("case    " + "  ".join(f"{a:>22}" for a in sorted(res)) + "    (best@1500 / 8th / n<0 of 64)")
    for c in cases:
        lines.append(f"{c:7} " + "  ".join(f"{res[a][c]['b1500']:8.3f} {res[a][c]['e8']:7.3f} {res[a][c]['below0']:4d}"
                                           for a in sorted(res)))
    out = dict(tag=tag, ref=ref, cases=cases, per_case=res, contrasts={})
    lines += ["", "means: " + "; ".join(f"{a} b0 {np.mean([res[a][c]['b0'] for c in cases]):.3f} "
                                        f"b300 {np.mean([res[a][c]['b300'] for c in cases]):.3f} "
                                        f"b1500 {np.mean([res[a][c]['b1500'] for c in cases]):.3f} "
                                        f"e8 {np.mean([res[a][c]['e8'] for c in cases]):.3f} "
                                        f"n<0 {np.mean([res[a][c]['below0'] for c in cases]):.1f}" for a in sorted(res)), ""]
    for a in sorted(res):
        if a == ref:
            continue
        for m in ("b300", "b1500", "e8", "below0"):
            d = [res[a][c][m] - res[ref][c][m] for c in cases]
            mu, lo, hi = boot(d)
            wins = sum(x > 0 for x in d) if m == "below0" else sum(x < 0 for x in d)
            out["contrasts"][f"{a}-{ref}:{m}"] = dict(mean=mu, ci=[lo, hi], wins=wins, n=len(d))
            lines.append(f"{a} - {ref} {m:6}: {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), better on {wins}/{len(d)}")
    text = "\n".join(lines)
    (DATA / f"readout-{tag}.txt").write_text(text + "\n")
    (DATA / f"readout-{tag}.json").write_text(json.dumps(out, indent=1))
    print(text)


if __name__ == "__main__":
    main()
