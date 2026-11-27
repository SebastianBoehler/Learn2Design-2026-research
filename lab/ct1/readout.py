"""CT1 readout (pre-registered with docs/research/2026-11-27-ct1-protocol.md).

Best feasible loss at 15/30/60/120/240 min per (arm, case), all on Galvani A100s; arms decision-equivalent to the
Galvani ctl run of a case (queue imputed.txt, written by galvani/next.sh) take that ctl curve. Leonardo H2H ctl
(`h2h-ctl`) is a labelled reference only. Paired differences arm - ctl and arm - leader with bootstrap 95 % CI over cases (4000 resamples,
seed 20261127) and the number of cases where the arm is deeper. Commit time, threshold/lead at commit and distinct
locked lineages per run. No pass/fail cut.

    python readout.py [QUEUE]   (reads data/ct1-20261127/raw/<QUEUE>/{<run>/result.json, imputed.txt};
                                 writes readout-<QUEUE>.txt/.json; QUEUE defaults to screen)
"""
import csv, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
F2 = HERE.parents[1] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/ct1-20261127"
H2H = F2 / "data/h2h-20261105/raw"
MARKS = (900, 1800, 3600, 7200, 14400)
LEADERS = ("seament", "asuka", "wzyfromhust")
ARMS = ("thr03", "thr05", "rel", "never", "global")
REFS = ("h2h-ctl", *LEADERS)


def at(curve, s):
    v = [b for t, b in curve if t <= s and b is not None]
    return min(v) if v else None


def boot(d, n=4000):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(20261127).integers(0, len(d), (n, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def load(queue):
    plan = json.loads((DATA / "plan.json").read_text())
    raw = DATA / "raw" / queue
    cases = plan["cases"]
    imputed = set((raw / "imputed.txt").read_text().split()) if (raw / "imputed.txt").exists() else set()
    curves, runs, missing = {c: {} for c in cases}, {}, []
    for c in cases:
        curves[c]["h2h-ctl"] = json.loads((H2H / f"ctl-{c}/result.json").read_text())["curve"]
        for arm in ("ctl", *ARMS):
            name = f"{arm}-{c}"
            if name in imputed:
                continue
            p = raw / name / "result.json"
            r = json.loads(p.read_text()) if p.exists() else {}
            if r.get("status") != "success":
                missing.append(f"{name} ({r.get('status', 'absent')})")
                continue
            curves[c][arm] = r["curve"]
            runs[(arm, c)] = dict(imputed=False, ct1=r.get("ct1", {}), host=r.get("host"), job=r.get("job_id"),
                                  evals=r.get("evaluations_total"), last_t=r["curve"][-1][0] if r["curve"] else None)
        for arm in ARMS:
            if f"{arm}-{c}" in imputed and "ctl" in curves[c]:
                curves[c][arm] = curves[c]["ctl"]
                runs[(arm, c)] = dict(imputed=True)
    with open(F2 / "data/official-round4/checkpoints.csv") as fh:
        for row in csv.DictReader(fh):
            c = f"r4-c{row['run_number']}"
            if row["participant_id"] in LEADERS and c in curves:
                curves[c].setdefault(row["participant_id"], []).append(
                    (60 * int(row["elapsed_minutes"]), float(row["best_feasible_loss"])))
    return plan, cases, curves, runs, missing


def paired(curves, cases, a, b, m):
    d = [at(curves[c][a], m) - at(curves[c][b], m) for c in cases
         if a in curves[c] and b in curves[c] and at(curves[c][a], m) is not None and at(curves[c][b], m) is not None]
    if len(d) < 3:
        return None
    mu, lo, hi = boot(d)
    return dict(n=len(d), mean=mu, lo=lo, hi=hi, deeper=sum(x < 0 for x in d))


def commit_line(arm, c, info):
    if info.get("imputed"):
        return f"   {arm:6s} {c:7s} = Galvani ctl (its rule fires at ctl's own 0.33 check)"
    ct = info["ct1"]
    cm, gp = ct.get("commit"), ct.get("global_phase") or {}
    head = f"   {arm:6s} {c:7s} {info['host']} job {info['job']}"
    if cm:
        lv = "-" if cm["lead"] is None else f"{cm['lead']:.3f}"
        s = (f"{head} commit prog {cm['prog']:.3f} ({cm['t'] / 60:.0f} min) best {cm['best']:+.3f} lead {lv} "
             f"{'fallback' if cm['final'] else 'rule'}; lineages at commit {cm['archive']['lineages']}")
    else:
        s = f"{head} no commit; lineages by end {(ct.get('archive_final') or {}).get('lineages')}"
    if gp:
        s += (f"; racing best {gp.get('best')} handoff {gp.get('n_distinct')} distinct, "
              f"{gp.get('locked_lineages')} locked lineages, evals {gp.get('evals')} + lowfi {gp.get('lowfi_evals')}")
    return s


def main():
    queue = sys.argv[1] if len(sys.argv) > 1 else "screen"
    plan, cases, curves, runs, missing = load(queue)
    out, js = [f"CT1 readout; margin {plan['margin']}; missing runs: {missing or 'none'}"], dict(marks={})
    methods = ("ctl", *ARMS, *REFS)
    for m in MARKS:
        out.append(f"-- at {m // 60} min")
        js["marks"][m] = {}
        for k in methods:
            v = [at(curves[c].get(k, []), m) for c in cases]
            ok = [x for x in v if x is not None]
            out.append(f"   {k:12s} mean {np.mean(ok):+.3f} ({len(ok)}/{len(cases)})  " if ok else f"   {k:12s} none  ")
            out[-1] += " ".join("." if x is None else f"{x:+.2f}" for x in v)
            js["marks"][m][k] = dict(mean=float(np.mean(ok)) if ok else None, n=len(ok), values=v)
        for a in ("ctl", *ARMS):
            for b in ("ctl", *REFS):
                if a == b:
                    continue
                p = paired(curves, cases, a, b, m)
                js["marks"][m][f"{a}-{b}"] = p
                if p:
                    out.append(f"   {a} - {b}: {p['mean']:+.3f} (CI {p['lo']:+.3f} to {p['hi']:+.3f}), "
                               f"{a} deeper {p['deeper']}/{p['n']}")
    out.append("-- commits (time on the run's objective clock; lineages = distinct locked best points seen, sampled)")
    for arm in ("ctl", *ARMS):
        for c in cases:
            if (arm, c) in runs:
                out.append(commit_line(arm, c, runs[(arm, c)]))
    txt = "\n".join(out)
    (DATA / f"readout-{queue}.txt").write_text(txt + "\n")
    (DATA / f"readout-{queue}.json").write_text(json.dumps(js, indent=1, default=str))
    print(txt)
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())
