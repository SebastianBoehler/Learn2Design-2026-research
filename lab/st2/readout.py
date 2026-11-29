"""ST2 check readout (docs/research/2026-11-29-st2-check.md). Pre-declared; reads raw/check/<case>.json.

    .venv/bin/python lab/st2/readout.py [RAW_DIR] > data/st2-20261129/readout-check.txt
"""
import json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
RAW = F2 / "data/st2-20261129/raw/check"
ARMS = ("positional", "struct", "loose")
K = 8
MW_ROUTE = 1.0
OFFSET = 1000.0


def orbit_key(t):
    sys.path.insert(0, str(F2))
    import s2ft_base as B
    return min(B.own_orbit(t))


def per_arm(r, arm):
    a = r["arms"][arm]
    c300 = np.array(a["curve"]["300"])
    deep = np.array(a["deep_curve"]["1500"])
    order = np.argsort(deep, kind="stable")
    rows = np.array(a["deep_rows"])[order[:K]]
    pw = a["power_deep"]
    routes = {tuple(i for i, p in enumerate(mw) if p > MW_ROUTE) for mw in pw["mw"][:K]}
    return dict(best300=float(c300.min()), best1500=float(deep[order[0]]), kth1500=float(deep[order[K - 1]]),
                feas300=int((c300 < OFFSET).sum()), neg300=int((c300 < 0).sum()),
                designs=len({orbit_key(r["donors"][int(j)]["topology"]) for j in rows}), routes=len(routes),
                c300=c300)


def boot(d, n=20000, seed=0):
    d = np.asarray(d, float)
    rng = np.random.default_rng(seed)
    m = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    raw = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW
    res = [json.loads(p.read_text()) for p in sorted(raw.glob("*.json")) if not p.name.startswith("smoke")]
    res = [r for r in res if r.get("schema") == "learn2design.st2-sweep.v1"]
    print(f"ST2 check readout: {len(res)} targets from {raw}")
    tab = {r["case"]: {a: per_arm(r, a) for a in ARMS} for r in res}
    hdr = ("best300", "best1500", "kth1500", "feas300", "neg300", "designs", "routes")
    print("\nper target (positional / struct / loose)")
    print("case       " + "  ".join(f"{h:>22}" for h in hdr))
    for c, t in tab.items():
        print(f"{c:10} " + "  ".join(" ".join(f"{t[a][h]:6.3f}" if isinstance(t[a][h], float) else f"{t[a][h]:6d}"
                                              for a in ARMS) for h in hdr))
    print("\nmeans over targets")
    for a in ARMS:
        print(f"{a:10} " + "  ".join(f"{h} {np.mean([t[a][h] for t in tab.values()]):.3f}" for h in hdr))
    out = dict(n=len(tab), contrasts={})
    print("\npaired contrasts (arm - positional; mean, bootstrap 95% CI, arm better = deeper / more)")
    for a in ("struct", "loose"):
        for h in hdr:
            d = [t[a][h] - t["positional"][h] for t in tab.values()]
            m, lo, hi = boot(d)
            better = sum(x < 0 for x in d) if h.startswith(("best", "kth")) else sum(x > 0 for x in d)
            out["contrasts"][f"{a}-{h}"] = dict(mean=m, lo=lo, hi=hi, better=better, n=len(d))
            print(f"{a:7} {h:9} {m:+8.3f} ({lo:+.3f}, {hi:+.3f})  better {better}/{len(d)}")
        share = [float(np.mean(t[a]["c300"] < t["positional"]["c300"])) for t in tab.values()]
        out["contrasts"][f"{a}-donorwise300"] = dict(median_share=float(np.median(share)), mean_share=float(np.mean(share)))
        print(f"{a:7} donor-wise share deeper at 300 steps: median {np.median(share):.2f}, mean {np.mean(share):.2f}")
    for a in ("struct", "loose"):
        b, k = out["contrasts"][f"{a}-best1500"], out["contrasts"][f"{a}-kth1500"]
        clear = b["hi"] < 0 and k["lo"] <= 0
        out[f"{a}_clearly_better"] = bool(clear)
        print(f"decision rule, {a}: best1500 CI below zero and 8th-best CI not above zero -> {clear}")
    (F2 / "data/st2-20261129/readout-check.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
