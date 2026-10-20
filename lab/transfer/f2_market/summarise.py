"""Summarise F2 runs by the predeclared protocol (docs/research/2026-10-20-f2-market-protocol.md).

    python summarise.py 'runs/main/*/result.json' --out runs/main/summary.json

Per arm: runs, lock rate (out-of-sample skill >= 0.85 at the end), delay recovery, restricted mean evaluations to lock
(censored at the budget), median final skill, mean in/out-of-sample gap. Contrasts (donor, shuffled,
restarts minus cold; donor minus restarts; donor minus shuffled) are paired by instance: per-instance
means over optimizer seeds, 95 % bootstrap CI over instances (instances are the unit).
"""
import argparse
import glob
import json
from collections import defaultdict

import numpy as np

CONTRASTS = (("donor", "cold"), ("shuffled", "cold"), ("restarts", "cold"), ("donor", "restarts"),
             ("donor", "shuffled"))


def load(pattern):
    rows = []
    for p in sorted(glob.glob(pattern)):
        r = json.load(open(p))
        rows.append(dict(arm=r["arm"], instance=r["instance"], seed=r["seed"], budget=r["budget"],
                         lock=bool(r["lock"]), skill=r["best_test_skill"], gap=r["in_out_gap"],
                         rmst=min(r["evals_to_lock"] or r["budget"], r["budget"]), sec=r["wall"],
                         recovery=r["delay_recovery"],
                         sec_lock=r["sec_to_lock"], path=p))
    return rows


def per_instance(rows, arm, key):
    acc = defaultdict(list)
    for r in rows:
        if r["arm"] == arm:
            acc[r["instance"]].append(float(r[key]))
    return {k: float(np.mean(v)) for k, v in acc.items()}


def contrast(rows, a, b, key, n_boot=10000, seed=0):
    pa, pb = per_instance(rows, a, key), per_instance(rows, b, key)
    common = sorted(set(pa) & set(pb))
    if not common:
        return None
    d = np.array([pa[i] - pb[i] for i in common])
    rng = np.random.default_rng(seed)
    boots = d[rng.integers(0, len(d), (n_boot, len(d)))].mean(1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(a=a, b=b, key=key, n_instances=len(common), mean=float(d.mean()), ci95=[float(lo), float(hi)],
                wins=int((d > 0).sum()), losses=int((d < 0).sum()))


def summarise(rows):
    arms = sorted({r["arm"] for r in rows})
    table = {}
    for a in arms:
        rs = [r for r in rows if r["arm"] == a]
        table[a] = dict(runs=len(rs), instances=len({r["instance"] for r in rs}),
                        lock_rate=float(np.mean([r["lock"] for r in rs])),
                        rmst_evals=float(np.mean([r["rmst"] for r in rs])),
                        median_skill=float(np.median([r["skill"] for r in rs])),
                        mean_recovery=float(np.mean([r["recovery"] for r in rs])),
                        mean_gap=float(np.mean([r["gap"] for r in rs])),
                        mean_wall=float(np.mean([r["sec"] for r in rs])))
    out = dict(arms=table, contrasts=[])
    for a, b in CONTRASTS:
        for key in ("lock", "rmst", "skill", "recovery"):
            c = contrast(rows, a, b, key)
            if c:
                out["contrasts"].append(c)
    return out


def markdown(s):
    lines = ["| arm | runs | instances | lock rate | RMST evals | median skill | delay recovery | mean in-out gap |",
             "|---|---|---|---|---|---|---|---|"]
    for a, t in s["arms"].items():
        lines.append(f"| {a} | {t['runs']} | {t['instances']} | {t['lock_rate']:.3f} | {t['rmst_evals']:.0f} | "
                     f"{t['median_skill']:.3f} | {t['mean_recovery']:.3f} | {t['mean_gap']:+.4f} |")
    lines += ["", "| contrast | metric | n inst | mean diff | 95 % CI | wins/losses |", "|---|---|---|---|---|---|"]
    for c in s["contrasts"]:
        lines.append(f"| {c['a']} - {c['b']} | {c['key']} | {c['n_instances']} | {c['mean']:+.4f} | "
                     f"[{c['ci95'][0]:+.4f}, {c['ci95'][1]:+.4f}] | {c['wins']}/{c['losses']} |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    s = summarise(load(a.pattern))
    if a.out:
        json.dump(s, open(a.out, "w"), indent=1)
    print(markdown(s))


if __name__ == "__main__":
    main()
