"""Per-band summary and report table for tools/gravitune_bands.py (``gravitune_bands.py summary``).

Writes docs/research/data/2026-10-20-gravitune-bands-rescore.json and prints the Markdown table used in
docs/research/2026-10-20-gravitune-bands-rescore.md. GraviTune best on a band = min over re-scored feasible
full-grid runs and vacuum-corrected feasible simplified runs; ours = arm A cluster rows when present.
"""

from __future__ import annotations

import json
import re

import numpy as np

from gravitune_bands import FUSED2, OUTD, REPO, band_runs, bands

SUMMARY = REPO / "docs/research/data/2026-10-20-gravitune-bands-rescore.json"
# Ours: S2fTX 2 h with broadband donors (arm A), 10 R3 topologies, verified three ways on the band grids;
# broadband: deepest R3 design and the fresh-topology factory median. Cluster rows (t1A-/t2A-<band>-cN)
# in fused2/data/results/*.jsonl are added by summary() automatically when present.
OURS_FIXED = {
    "29_166": dict(median=-0.766, best=-0.848, n=10, source="T1 arm A"),
    "supernova": dict(median=-0.945, best=-0.989, n=10, source="T1 arm A"),
    "post_merger": dict(median=-0.954, best=-0.991, n=10, source="T1 arm A"),
    "broadband": dict(median=-0.49, best=-0.83, n=None, source="R3 best; factory median, fresh topologies"),
}


def _stats(v):
    v = sorted(v)  # best / top-10 median / median of the scored set
    return (
        dict(n=len(v), best=v[0], top10_median=float(np.median(v[:10])), median=float(np.median(v))) if v else dict(n=0)
    )


def ours_from_cluster():
    """Arm A (S2fTX + broadband donors, 2 h) rows t1A-/t2A-<band>-cN, best per topology, newest file wins."""
    per = {}
    for p in sorted((FUSED2 / "data/results").glob("*.jsonl")):
        for line in p.open():
            r = json.loads(line)
            m = re.match(r"t\d+A-(.+)-c(\d+)", r.get("task", ""))
            if m and r.get("status") == "success" and r.get("best") is not None:
                per.setdefault(m.group(1), {})[m.group(2)] = r["best"]
    return {b: dict(**_stats(list(d.values())), source="fused2/data/results arm A") for b, d in per.items()}


def _agree(rows):
    d = [abs(r["rescored"] - r["stored"]) for r in rows]
    return dict(median=float(np.median(d)), p90=float(np.percentile(d, 90)), max=float(max(d))) if d else None


def _band_summary(b, idx, rows, ours):
    ok = [r for r in rows if r.get("rescored") is not None and not r.get("error")]
    full = [r for r in ok if r["kind"] == "full"]
    simp = [r for r in ok if r["kind"] == "simplified"]
    allr, single = band_runs(idx, b), band_runs(idx, b, single=True)
    fe = [r for r in full if r["feasible"]]
    vac = [r for r in simp if r.get("vac") is not None and r.get("vac_feasible")]
    gt_best = min([r["rescored"] for r in fe] + [r["vac"] for r in vac], default=None)
    return dict(
        runs=dict(
            all=len(allr),
            single=len(single),
            joint=len(allr) - len(single),
            files_single=len({r["file"] for r in single}),
            files_all=len({r["file"] for r in allr}),
        ),
        stored_best=dict(
            all=allr[0]["band_stored"] if allr else None, single=single[0]["band_stored"] if single else None
        ),
        full=dict(
            all=_stats([r["rescored"] for r in fe]),
            single=_stats([r["rescored"] for r in fe if r["single"]]),
            n_scored=len(full),
            n_infeasible=len(full) - len(fe),
            agree=_agree(fe),
        ),
        simplified=dict(
            stock=_stats([r["rescored"] for r in simp if r["feasible"]]),
            vac=_stats([r["vac"] for r in vac]),
            vac_single=_stats([r["vac"] for r in vac if r["single"]]),
            n_scored=len(simp),
            n_changed_by_vac=sum(abs(r["vac"] - r["rescored"]) > 1e-6 for r in simp if r.get("vac") is not None),
            agree_stock=_agree([r for r in simp if r["feasible"]]),
        ),
        errors=sum(1 for r in rows if r.get("error")),
        gravitune_best=gt_best,
        ours=ours,
        ours_deeper=None
        if gt_best is None or not ours or ours.get("best") is None
        else dict(best=ours["best"] < gt_best, median=ours.get("median") is not None and ours["median"] < gt_best),
    )


def summary(a):
    idx = json.loads((OUTD / "index.json").read_text())
    cluster = ours_from_cluster()
    res = {}
    for b in bands():
        f = OUTD / f"{b}.jsonl"
        rows = [json.loads(line) for line in f.open()] if f.exists() else []
        res[b] = _band_summary(b, idx, rows, cluster.get(b) or OURS_FIXED.get(b))
    cov = dict(
        n_expected=idx["n_expected"],
        n_indexed=len(idx["files"]),
        missing=len(idx["missing"]),
        n_runs_3x3=len(idx["runs"]),
        commit=__import__("gravitune_fetch").COMMIT,
    )
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(
        json.dumps(
            dict(coverage=cov, method=__import__("gravitune_bands").__doc__.strip().splitlines()[0], bands=res),
            indent=1,
        )
    )
    print(json.dumps(cov))
    print(markdown(res))


def _f(x, fmt="{:+.3f}"):
    return "–" if x is None else fmt.format(x)


def markdown(res):
    """Report table: one row per band."""
    out = [
        "| band | GT runs all / single | GT stored best | GT full-grid best / top-10 / median (n) | max abs(re-score − stored) "
        "| GT simplified stock → vac best / median (n) | ours best / median (n) | ours deeper than GT best? |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for b, r in res.items():
        f, sv, ss, o = r["full"]["all"], r["simplified"]["vac"], r["simplified"]["stock"], r["ours"] or {}
        simp = (
            f"{_f(ss.get('best'))} → {_f(sv.get('best'))} / {_f(sv.get('median'))} ({r['simplified']['n_scored']})"
            if r["simplified"]["n_scored"]
            else "none"
        )
        deep = r["ours_deeper"]
        verdict = (
            "no data (ours)"
            if deep is None
            else ("yes (best and median)" if deep["median"] else "best only" if deep["best"] else "no")
        )
        out.append(
            f"| {b} | {r['runs']['all']} / {r['runs']['single']} | {_f(r['stored_best']['all'])} "
            f"| {_f(f.get('best'))} / {_f(f.get('top10_median'))} / {_f(f.get('median'))} ({f.get('n', 0)}) "
            f"| {_f((r['full']['agree'] or {}).get('max'), '{:.1e}')} | {simp} "
            f"| {_f(o.get('best'))} / {_f(o.get('median'))} ({o.get('n') or '–'}) | {verdict} |"
        )
    return "\n".join(out)
