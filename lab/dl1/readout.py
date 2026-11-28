"""DL1 readout (pre-registered in docs/research/2026-11-28-dl1-protocol.md). No pass/fail cut.

Best feasible loss at 300/600/900/1200/1800 s on the harness clock, v5 (lib-v5, data/dl1-20261128/raw/r4-b*) against
the reused v4 control (lib-v4, data/hx1-20261126/raw/r4-leo-b5..b7), paired per Round 4 case: mean difference with a
bootstrap 95 % CI over cases (4000 resamples, seed 20261128) and the number of cases where v5 is deeper. Descriptive:
library size after orbit exclusion, probe timing from the run log, and whether the final design lies closer to a
lib-v5 addition's transplant than to any lib-v4 transplant (normalised box coordinates, tunings mod 360).

    .venv/bin/python lab/dl1/readout.py      # writes data/dl1-20261128/readout.txt and readout.json
"""
import json, re, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
sys.path.insert(0, str(F2))
DATA = F2 / "data/dl1-20261128"
CTL = F2 / "data/hx1-20261126/raw"
MARKS = (300, 600, 900, 1200, 1800)
CASES = [f"r4-c{i}" for i in range(1, 11)]


def boot(d, n=4000):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(20261128).integers(0, len(d), (n, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def load(root, pattern):
    out = {}
    for p in sorted(root.glob(pattern)):
        r = json.loads(p.read_text())
        out[p.name.split("-rep2-long")[0]] = (p, r)
    return out


def at(r, s):
    v = [b for t, b, *_ in r.get("trace", []) if t <= s and b is not None]
    return min(v) if v else None


def probe_log(p):
    txt = Path(str(p).replace(".json", ".stdout.txt"))
    txt = txt.read_text() if txt.exists() else ""
    m = re.search(r"probe done\s+(\S+)\s+t\s+(\S+)", txt)
    return dict(probe_best=float(m.group(1)), probe_t=float(m.group(2))) if m else {}


def nearest_origin(r, n4, lib):
    """'v5-add' when the final design is closer to a lib-v5 addition's transplant than to any lib-v4 one."""
    from symmetry import turn_topology
    keys, x = r["keys"], np.asarray(r["best_x"], float)
    orbit, cur = set(), r["target"]
    for _ in range(4):
        orbit.add(cur)
        cur = turn_topology(cur)
    tun = np.array([k.endswith("'tuning'") for k in keys])
    rows, tag = [], []
    for i, e in enumerate(lib):
        if e["topology"] in orbit:
            continue
        rows.append([e["kv"].get(k, np.nan) for k in keys])
        tag.append(i >= n4)
    X = np.asarray(rows, float)
    scale = np.nanmax(np.abs(np.vstack([X, x[None]])), 0) + 1e-12
    D = np.where(tun, ((X - x + 180) % 360 - 180) / 360, (X - x) / scale)
    d = np.sqrt(np.nanmean(D ** 2, 1))
    j = int(np.nanargmin(d))
    return dict(nearest="v5-add" if tag[j] else "v4", nearest_d=round(float(d[j]), 4))


def block(label, v4, v5, lib, n4):
    out, js = [f"-- {label}: v4 {len(v4)}/10 runs, v5 {len(v5)}/10 runs"], dict(cases={}, contrasts={})
    for c in CASES:
        row = {}
        for arm, d in (("v4", v4), ("v5", v5)):
            if c in d:
                p, r = d[c]
                row[arm] = dict(status=r.get("status"), best=r.get("best"), library_n=r.get("library_n"),
                                marks={s: at(r, s) for s in MARKS}, evals=r.get("evals"), **probe_log(p))
                if arm == "v5" and r.get("best_x"):
                    row[arm].update(nearest_origin(r, n4, lib))
        js["cases"][c] = row
    out.append(f"{'case':7s} {'v4':>8s} {'v5':>8s} {'v5-v4':>7s}  libn v4/v5   probe_t v4/v5   v5 nearest, status")
    for c in CASES:
        a, b = js["cases"][c].get("v4", {}), js["cases"][c].get("v5", {})
        fa, fb = a.get("marks", {}).get(1800), b.get("marks", {}).get(1800)
        dd = f"{fb - fa:+.3f}" if fa is not None and fb is not None else "   ."
        out.append(f"{c:7s} {fa if fa is None else round(fa, 3)!s:>8s} {fb if fb is None else round(fb, 3)!s:>8s} {dd:>7s}  "
                   f"{a.get('library_n')}/{b.get('library_n')}   {a.get('probe_t')}/{b.get('probe_t')}   "
                   f"{b.get('nearest', '.')} {b.get('nearest_d', '')} {a.get('status', 'absent')}/{b.get('status', 'absent')}")
    for s in MARKS:
        both = [c for c in CASES if "v4" in js["cases"][c] and "v5" in js["cases"][c]
                and None not in (js["cases"][c]["v4"]["marks"][s], js["cases"][c]["v5"]["marks"][s])]
        d = [js["cases"][c]["v5"]["marks"][s] - js["cases"][c]["v4"]["marks"][s] for c in both]
        if len(d) < 3:
            out.append(f"at {s:4d} s: {len(d)} pairs, no contrast")
            continue
        mu, lo, hi = boot(d)
        m4 = float(np.mean([js["cases"][c]["v4"]["marks"][s] for c in both]))
        js["contrasts"][s] = dict(n=len(d), mean=mu, lo=lo, hi=hi, v5_deeper=sum(x < 0 for x in d), v4_mean=m4,
                                  v5_mean=m4 + mu)
        out.append(f"at {s:4d} s: v4 {m4:+.3f}  v5 {m4 + mu:+.3f}  v5 - v4 {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), "
                   f"v5 deeper {sum(x < 0 for x in d)}/{len(d)}")
    return out, js


def main():
    lib = json.loads((F2 / "data/assets/lib-v5.json").read_text())["entries"]
    n4 = len(json.loads((F2 / "data/assets/lib-v4.json").read_text())["entries"])
    leo = block("Leonardo (primary): v4 = reused HX1 follow-up r4-leo-b5..b7, v5 = DL1 r4-b*",
                load(CTL, "r4-leo-b[567]/r4-c*-rep2-long.json"), load(DATA / "raw", "r4-b*/r4-c*-rep2-long-v5.json"), lib, n4)
    gr = DATA / "raw-galvani/r4"
    gal = block("Galvani (second replicate, both arms new)",
                {k[:-3]: v for k, v in load(gr, "r4-c*-v4-rep2-long.json").items()},
                {k[:-3]: v for k, v in load(gr, "r4-c*-v5-rep2-long.json").items()}, lib, n4)
    out = ["DL1 readout (docs/research/2026-11-28-dl1-protocol.md); clusters never pooled"] + leo[0] + gal[0]
    (DATA / "readout.txt").write_text("\n".join(out) + "\n")
    (DATA / "readout.json").write_text(json.dumps(dict(leonardo=leo[1], galvani=gal[1]), indent=1, default=str))
    print("\n".join(out))


if __name__ == "__main__":
    main()
