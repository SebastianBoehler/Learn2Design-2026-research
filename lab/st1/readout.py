"""ST1 readout (pre-registered in docs/research/2026-11-28-st1-protocol.md).

    .venv/bin/python lab/st1/readout.py finals      # raw/<run>/result.json -> finals.jsonl (input to diagnose.py)
    .venv/bin/python lab/st1/diagnose.py data/st1-20261128/finals.jsonl > data/st1-20261128/diag-finals.jsonl
    .venv/bin/python lab/st1/readout.py report      # readout.txt / readout.json

Per arm: paired change of `best` against the start (starts.jsonl), bootstrap 95 % CI over cases (10,000 resamples,
seed 0), n and cases deeper; equal-compute contrasts R->P - P3, H - P1, R - P2, Rh - P2; diagnostics by arm.
R and Rh `best` is feasible at 2x the limits, not officially feasible.
"""
import json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / ".journal/day-review-20261011/fused2/data/st1-20261128"
ARMS = ("p1", "p2", "p3", "r2-1", "r2-2", "r2h-1", "r2h-2", "rp", "h")
LABEL = {"p1": "P 50 min", "p2": "P 100 min", "p3": "P 150 min", "r2-1": "R x2 all 50 min", "r2-2": "R x2 all 100 min",
         "r2h-1": "Rh x2 hard 50 min", "r2h-2": "Rh x2 hard 100 min", "rp": "R->P (148 min)", "h": "H hop 50 min"}
CONTRASTS = (("rp", "p3"), ("h", "p1"), ("r2-2", "p2"), ("r2h-2", "p2"), ("p3", "p1"))


def boot(d, n=10000, seed=0):
    d = np.asarray(d, float)
    if len(d) < 2:
        return float(d.mean()) if len(d) else None, None, None
    m = np.random.default_rng(seed).choice(d, (n, len(d))).mean(1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def starts():
    return {r["case"].replace("r4-", ""): r for r in
            (json.loads(l) for l in (DATA / "starts.jsonl").read_text().splitlines() if l.strip())}


def results():
    out = {}
    for c in starts():
        for a in ARMS:
            f = DATA / "raw" / f"{a}-{c}" / "result.json"
            if f.exists():
                out[(a, c)] = json.loads(f.read_text())
    return out


def finals():
    st, rs = starts(), results()
    with open(DATA / "finals.jsonl", "w") as fh:
        for c, s in st.items():
            fh.write(json.dumps(dict(label="start", case=c, topology_seed=s["topology_seed"], best=s["best"],
                                     best_bounded=s["best_bounded"])) + "\n")
        for (a, c), r in sorted(rs.items()):
            if r.get("best_bounded"):
                fh.write(json.dumps(dict(label=a, case=c, topology_seed=r["topology_seed"], best=r.get("best"),
                                         best_bounded=r["best_bounded"])) + "\n")
    print(sum(1 for _ in open(DATA / "finals.jsonl")), "designs")


def fmt(m, lo, hi):
    return "n/a" if m is None else (f"{m:+.3f}" if lo is None else f"{m:+.3f} ({lo:+.3f} to {hi:+.3f})")


def report():
    st, rs = starts(), results()
    lines, js = [], dict(arms={}, contrasts={}, diagnostics={})
    lines.append(f"starts: n {len(st)}, mean {np.mean([s['best'] for s in st.values()]):+.4f}")
    lines.append("\n== change of best against the start (paired over cases) ==")
    for a in ARMS:
        cs = [c for c in st if (a, c) in rs and rs[(a, c)].get("best") is not None]
        d = [rs[(a, c)]["best"] - st[c]["best"] for c in cs]
        sb = [rs[(a, c)].get("start_best") for c in cs]
        m = boot(d)
        fail = sorted(c for c in st if (a, c) in rs and rs[(a, c)].get("best") is None)
        js["arms"][a] = dict(n=len(d), mean=m[0], ci=m[1:], deeper=sum(x < -1e-6 for x in d),
                             per_case={c: rs[(a, c)]["best"] for c in cs}, failed=fail,
                             start_best_minus_start=[None if b is None else b - st[c]["best"] for b, c in zip(sb, cs)])
        mean_best = np.mean([rs[(a, c)]["best"] for c in cs]) if cs else float("nan")
        lines.append(f"  {LABEL[a]:<20} n {len(d):2d}  mean best {mean_best:+.4f}  delta {fmt(*m)}  "
                     f"deeper {js['arms'][a]['deeper']}/{len(d)}" + (f"  no result: {fail}" if fail else ""))
    lines.append("\n== equal-compute contrasts (paired over cases with both) ==")
    for a, b in CONTRASTS:
        cs = [c for c in st if all((k, c) in rs and rs[(k, c)].get("best") is not None for k in (a, b))]
        d = [rs[(a, c)]["best"] - rs[(b, c)]["best"] for c in cs]
        m = boot(d)
        js["contrasts"][f"{a}-{b}"] = dict(n=len(d), mean=m[0], ci=m[1:], a_deeper=sum(x < -1e-6 for x in d))
        lines.append(f"  {LABEL[a]} - {LABEL[b]}: n {len(d)}  {fmt(*m)}  first deeper {js['contrasts'][f'{a}-{b}']['a_deeper']}/{len(d)}")
    diag = DATA / "diag-finals.jsonl"
    if diag.exists():
        lines.append("\n== diagnostics at the OFFICIAL limits (CPU reference simulator) ==")
        rows = [json.loads(l) for l in diag.read_text().splitlines() if l.startswith("{")]
        for lab in ("start",) + ARMS:
            g = [r for r in rows if r["label"] == lab and "loss" in r]
            if not g:
                continue
            over = [sum(v > 3.5 for _, v in r["hard_MW"]) for r in g]
            s = dict(n=len(g), feasible=sum(r["feasible"] for r in g), at_limit=np.mean([r["n_hard_at_limit"] for r in g]),
                     gt1=np.mean([r["n_gt_1MW"] for r in g]), over_3p5=np.mean(over),
                     max_MW=np.mean([r["max_hard_MW"] for r in g]), soft_at=np.mean([r["n_soft_at_limit"] for r in g]),
                     lock=np.mean([r["lock_frac"] for r in g]), legs3=np.mean([r["legs_gt3MW"] for r in g]),
                     series=np.mean([r["series3"] > 0 for r in g]), sens=np.mean([r["sensitivity_loss"] for r in g]))
            js["diagnostics"][lab] = s
            lines.append(f"  {LABEL.get(lab, lab):<20} n {s['n']:2d} feas {s['feasible']:2d}  at 3.5 MW {s['at_limit']:.1f}  "
                         f">3.5 MW {s['over_3p5']:.1f}  >1 MW {s['gt1']:.1f}  max {s['max_MW']:.2f} MW  soft@lim "
                         f"{s['soft_at']:.1f}  lock {s['lock']:.2f}  legs>3MW {s['legs3']:.1f}  series {s['series']:.2f}  "
                         f"sens {s['sens']:+.3f}")
    txt = "\n".join(lines)
    print(txt)
    (DATA / "readout.txt").write_text(txt + "\n")
    (DATA / "readout.json").write_text(json.dumps(js, indent=1, default=float))


if __name__ == "__main__":
    {"finals": finals, "report": report}[sys.argv[1]]()
