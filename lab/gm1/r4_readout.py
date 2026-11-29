"""GM1 Round 4 readout (pre-registered in docs/research/2026-11-29-gm1-protocol.md, unchanged after the commit).

Per case and arm: the mean over optimizer seeds 1 and 2 of the best loss at 900 and 1800 s (hx3 evaluator best_at;
a missing mark is a failed run and is reported, never imputed). Paired over the ten cases: aug - ctl, swap - ctl and
aug - swap, bootstrap 95 % CI (20000 draws, seed 0) and the number of cases where the first arm is deeper. Also the
seed-to-seed spread per arm (mean |s1 - s2|), the noise floor for these differences.

    .venv/bin/python lab/gm1/r4_readout.py
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2/data/gm1-20261129"
ARMS, SEEDS, MARKS = ("ctl", "aug", "swap"), (1, 2), ("900", "1800")
PAIRS = (("aug", "ctl"), ("swap", "ctl"), ("aug", "swap"))


def boot(d, draws=20000, seed=0):
    d = np.asarray(d, float)
    m = d[np.random.default_rng(seed).integers(len(d), size=(draws, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def main():
    runs = defaultdict(dict)
    for f in sorted((DATA / "r4-raw").glob("r4-c*-s*/*.json")):
        r = json.loads(f.read_text())
        if r.get("schema") != "learn2design.hx3.eval.v1":
            continue
        case, arm, s = f.stem.rsplit("-", 2)
        runs[(case, arm)][int(s[1:])] = r
    cases = sorted({c for c, _ in runs}, key=lambda c: int(c.split("c")[-1]))
    lines, out = [], dict(per_case={}, contrasts={}, missing=[], spread={})
    val = {}
    for c in cases:
        for a in ARMS:
            for m in MARKS:
                xs = [runs[(c, a)].get(s, {}).get("best_at", {}).get(m) for s in SEEDS]
                if any(x is None for x in xs):
                    out["missing"].append(f"{c} {a} {m}: {xs}")
                val[(c, a, m)] = xs
    full = [c for c in cases if all(None not in val[(c, a, "1800")] for a in ARMS)]
    lines.append(f"GM1 R4 rep2-long 1800 s, Leonardo: {len(full)} complete cases of {len(cases)}; missing {out['missing']}")
    lines.append("case    " + "  ".join(f"{a:>16}" for a in ARMS) + "   (mean of seeds 1,2 at 1800 s; seeds in brackets)")
    for c in full:
        lines.append(f"{c:7} " + "  ".join(f"{np.mean(val[(c, a, '1800')]):7.3f} ({val[(c, a, '1800')][0]:+.2f},"
                                           f"{val[(c, a, '1800')][1]:+.2f})" for a in ARMS))
        out["per_case"][c] = {a: val[(c, a, "1800")] for a in ARMS}
    lines.append("means at 1800 s: " + ", ".join(f"{a} {np.mean([np.mean(val[(c, a, '1800')]) for c in full]):.3f}" for a in ARMS))
    for a in ARMS:
        out["spread"][a] = float(np.mean([abs(val[(c, a, "1800")][0] - val[(c, a, "1800")][1]) for c in full]))
    lines.append("seed spread |s1-s2| at 1800 s: " + ", ".join(f"{a} {v:.3f}" for a, v in out["spread"].items()))
    for m in MARKS:
        ok = [c for c in full if all(None not in val[(c, a, m)] for a in ARMS)]
        for x, y in PAIRS:
            d = [np.mean(val[(c, x, m)]) - np.mean(val[(c, y, m)]) for c in ok]
            mu, lo, hi = boot(d)
            w = sum(v < 0 for v in d)
            out["contrasts"][f"{x}-{y}@{m}"] = dict(mean=mu, ci=[lo, hi], deeper=w, n=len(d))
            lines.append(f"{x} - {y} at {m:>4} s: {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), {x} deeper on {w}/{len(d)}")
    text = "\n".join(lines)
    (DATA / "r4-readout.txt").write_text(text + "\n")
    (DATA / "r4-readout.json").write_text(json.dumps(out, indent=1))
    print(text)


if __name__ == "__main__":
    main()
