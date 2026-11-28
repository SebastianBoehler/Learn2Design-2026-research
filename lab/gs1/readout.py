"""GS1 readout (pre-registered with docs/research/2026-11-28-gs1-protocol.md). No pass/fail cut.

Best feasible loss at 15/30/60/120/240 min per (arm, case). Leonardo block: 4-h arms against the Leonardo H2H ctl curves
(matched control; same package 746892453742..., same node layout), 30-min arms against ctl30. Galvani block: the GS1
Galvani replicates against CT1's Galvani global and ctl on c1/c6/c8/c9. HX2 fresh set 2: Leonardo ctl30 on the four
topologies where HX2's Galvani ctl is missing (cross-cluster, labelled). Paired differences with bootstrap 95 % CI over
cases (4000 resamples, seed 20261128) and the number of cases where the first method is deeper.

    .venv/bin/python lab/gs1/readout.py      # writes data/gs1-20261128/readout.txt and readout.json
"""
import csv, importlib.util, json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ct1_readout", HERE.parent / "ct1/readout.py")
_ct1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ct1)
commit_line = _ct1.commit_line  # CT1's per-run commit summary, unchanged

F2 = HERE.parents[1] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gs1-20261128"
MARKS = (900, 1800, 3600, 7200, 14400)
LEADERS = ("seament", "asuka", "wzyfromhust")
ARMS4 = ("global40", "global40-c58", "rep2-long-4h", "global25", "global60", "anneal40")
PAIRS4 = [(a, "h2h-ctl") for a in ARMS4] + [(a, b) for a in ARMS4 for b in LEADERS] + [("h2h-ctl", b) for b in LEADERS] + [
    ("global40-c58", "global40"), ("global25", "global40"), ("global60", "global40"), ("rep2-long-4h", "global40"), ("anneal40", "global40"),
    ("rep2-long-30", "ctl30"), ("rep2-long-30", "rep2-long-4h"), ("ctl30", "h2h-ctl"), ("rep2-long-30", "asuka"),
    ("ctl30", "asuka")]
PAIRS_G = [("g40rep", "ct1-global"), ("g40c58", "ct1-global"), ("g40c58", "g40rep"), ("g40rep", "ct1-ctl"),
           ("g40c58", "ct1-ctl"), ("ct1-global", "ct1-ctl")]


def at(curve, s):
    v = [b for t, b, *_ in curve if t <= s and b is not None]
    return min(v) if v else None


def boot(d, n=4000):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(20261128).integers(0, len(d), (n, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def paired(curves, cases, a, b, m):
    d = []
    for c in cases:
        x, y = at(curves[c].get(a, []), m), at(curves[c].get(b, []), m)
        if x is not None and y is not None:
            d.append(x - y)
    if len(d) < 3:
        return None
    mu, lo, hi = boot(d)
    return dict(n=len(d), mean=mu, lo=lo, hi=hi, deeper=sum(x < 0 for x in d))


def hx1_curve(dst, name):
    """HX1 evaluator trace; a killed run keeps its partial trace (as lab/hx1/cluster.read_result)."""
    p, tr = dst / f"{name}.json", dst / f"{name}.trace.jsonl"
    if p.exists():
        return [tuple(x[:2]) for x in json.loads(p.read_text()).get("trace", [])]
    if tr.exists():
        return [tuple(json.loads(l)[:2]) for l in tr.read_text().splitlines() if l.strip()]
    return None


def s2_result(p):
    if not p.exists():
        return None, "absent"
    r = json.loads(p.read_text())
    return (r, "success") if r.get("status") == "success" else (None, r.get("status"))


def load_leonardo():
    cases = [f"r4-c{i}" for i in range(1, 11)] + ["tx-c5", "tx-c6", "tx-c8", "tx-c10"]
    curves, runs, missing = {c: {} for c in cases}, {}, []
    jobs = json.loads((DATA / "jobs.json").read_text())["jobs"] if (DATA / "jobs.json").exists() else []
    for j in jobs:
        if not j["batch"].startswith("leo-"):  # smokes and the anneal calibration are not scored
            continue
        dst = DATA / "raw" / j["batch"]
        for name in j["runs"]:
            arm = next((a for a in sorted(ARMS4 + ("ctl30",), key=len, reverse=True) if name.startswith(a + "-")))
            c = name[len(arm) + 1:]
            if arm == "rep2-long-4h":
                cur = hx1_curve(dst, name)
                (curves[c].__setitem__(arm, cur) if cur else missing.append(f"{name} (absent)"))
                continue
            r, st = s2_result(dst / name / "result.json")
            if r is None:
                missing.append(f"{name} ({st})")
                continue
            curves[c][arm] = r["curve"]
            runs[(arm, c)] = dict(imputed=False, ct1=r.get("ct1", {}), host=r.get("host"), job=r.get("job_id"))
    for i in range(1, 11):
        c = f"r4-c{i}"
        curves[c]["h2h-ctl"] = json.loads((F2 / f"data/h2h-20261105/raw/ctl-{c}/result.json").read_text())["curve"]
        for d in sorted((F2 / "data/hx1-20261126/raw").glob("r4-leo-b*")):
            cur = hx1_curve(d, f"{c}-rep2-long")
            if cur:
                curves[c]["rep2-long-30"] = cur
    with open(F2 / "data/official-round4/checkpoints.csv") as fh:
        for row in csv.DictReader(fh):
            c = f"r4-c{row['run_number']}"
            if row["participant_id"] in LEADERS and c in curves:
                curves[c].setdefault(row["participant_id"], []).append(
                    (60 * int(row["elapsed_minutes"]), float(row["best_feasible_loss"])))
    return curves, runs, missing


def load_galvani():
    cases = ["r4-c1", "r4-c6", "r4-c8", "r4-c9"]
    curves = {c: {} for c in cases}
    for c in cases:
        for arm, src in (("ct1-global", "global"), ("ct1-ctl", "ctl")):
            r, _ = s2_result(F2 / f"data/ct1-20261127/raw/screen/{src}-{c}/result.json")
            if r:
                curves[c][arm] = r["curve"]
        for arm in ("g40rep", "g40c58"):
            r, _ = s2_result(DATA / f"raw/galvani/{arm}-{c}/result.json")
            if r:
                curves[c][arm] = r["curve"]
    return cases, curves


def table(out, js, curves, cases, methods, pairs, marks, tag):
    for m in marks:
        out.append(f"-- {tag} at {m // 60} min")
        js.setdefault(tag, {})[m] = {}
        for k in methods:
            v = [at(curves[c].get(k, []), m) for c in cases]
            ok = [x for x in v if x is not None]
            out.append((f"   {k:13s} mean {np.mean(ok):+.3f} ({len(ok)}/{len(cases)})  " if ok else f"   {k:13s} none  ")
                       + " ".join("." if x is None else f"{x:+.2f}" for x in v))
            js[tag][m][k] = dict(mean=float(np.mean(ok)) if ok else None, n=len(ok), values=v)
        for a, b in pairs:
            p = paired(curves, cases, a, b, m)
            js[tag][m][f"{a} - {b}"] = p
            if p:
                out.append(f"   {a} - {b}: {p['mean']:+.3f} (CI {p['lo']:+.3f} to {p['hi']:+.3f}), "
                           f"{a} deeper {p['deeper']}/{p['n']}")


def hx2_block(out, curves):
    """Leonardo ctl30 on the four HX2 topologies without a Galvani ctl, next to HX2's Galvani arms (cross-cluster)."""
    raw = F2 / "data/hx2-20261127/raw"
    out.append("-- HX2 fresh set 2 at 15/30 min: Leonardo ctl30 vs HX2's Galvani arms (cross-cluster, descriptive)")
    for c in ("tx-c5", "tx-c6", "tx-c8", "tx-c10"):
        row = [f"ctl30(L) {at(curves[c].get('ctl30', []), 900)} / {at(curves[c].get('ctl30', []), 1800)}"]
        for arm in ("hx2-best", "long-r12", "steered-r14"):
            cur = next((hx1_curve(d, f"{c}-{arm}") for d in sorted(raw.glob("hx2-final-*"))
                        if hx1_curve(d, f"{c}-{arm}")), None) or []
            row.append(f"{arm}(G) {at(cur, 900)} / {at(cur, 1800)}")
        out.append(f"   {c}: " + "; ".join(row))


def main():
    out, js = [], {}
    curves, runs, missing = load_leonardo()
    r4 = [f"r4-c{i}" for i in range(1, 11)]
    out.append(f"GS1 readout; Leonardo missing runs: {missing or 'none'}")
    table(out, js, curves, r4, ("h2h-ctl", *ARMS4, "ctl30", "rep2-long-30", *LEADERS), PAIRS4, MARKS, "leonardo-r4")
    gcases, gcurves = load_galvani()
    table(out, js, gcurves, gcases, ("ct1-ctl", "ct1-global", "g40rep", "g40c58"), PAIRS_G, MARKS, "galvani-r4")
    hx2_block(out, curves)
    out.append("-- commits (objective clock; lineages = distinct locked best points seen, sampled)")
    for (arm, c), info in sorted(runs.items()):
        if arm != "ctl30":
            out.append(commit_line(arm, c, info))
    txt = "\n".join(out)
    (DATA / "readout.txt").write_text(txt + "\n")
    (DATA / "readout.json").write_text(json.dumps(js, indent=1, default=str))
    print(txt)


if __name__ == "__main__":
    main()
