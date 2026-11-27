"""HX2 Step 2 readout: does the development score predict the fresh score, and which measures (a-d) predict the
development-to-fresh gap? Effect sizes with bootstrap 95 % intervals over candidates; no cutoffs.

    .venv/bin/python lab/hx2/calibrate.py readout
"""
import json, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measures as M  # noqa: E402
import sites as S  # noqa: E402
from bounds import with_bounds  # noqa: E402
from calibrate import FRESH, SEL, results  # noqa: E402
from offline import DEV, hx1_candidates, features  # noqa: E402

PREDICTORS = [  # (key, measure group, description)
    ("dev", "-", "development score itself (regression to the mean)"),
    ("rerun_shift", "a", "re-run minus first development score (top 5 per arm)"),
    ("dev_gain_worst", "b", "worst-case gain over the library control"),
    ("top_share", "b", "share of the gain carried by the best case"),
    ("case_spread", "b", "|c2 - c4| development difference"),
    ("nn_design", "c", "distance to the nearest other candidate's final design (dev)"),
    ("late_gain", "c", "best-so-far at half budget minus final (dev curve)"),
    ("first_feasible", "c", "first feasible record as a fraction of the budget (dev)"),
    ("fresh_survivors", "c", "surviving donors per fresh case"),
    ("fresh_donor_overlap", "c", "mean Jaccard overlap of surviving donors with other candidates (fresh)"),
    ("cluster_size", "c", "candidates in its near-duplicate behaviour cluster (dev, re-run envelope)"),
    ("ast_sim_max", "d", "max normalised-AST similarity to another candidate"),
    ("emb_sim_max", "d", "max code-embedding cosine to another candidate"),
    ("n_constants", "d", "numeric constants in the code"),
    ("lib_race", "d", "library-race scaffold (0/1)"),
    ("lowfi", "d", "uses coarse frequency grids (0/1)"),
]


def residual(y, x):
    y, x = np.asarray(y, float), np.asarray(x, float)
    ok = np.isfinite(x) & np.isfinite(y)
    b = np.polyfit(x[ok], y[ok], 1)
    return y - np.polyval(b, x)


def main():
    sel = json.loads(SEL.read_text())
    res = results()
    cands = hx1_candidates()
    emb_p = S.DATA / "offline-embeddings.npy"
    feats, fps = features(cands, np.load(emb_p) if emb_p.exists() else None)
    rows = {}
    for c in cands:
        n = c["name"]
        fr = {case: res.get(f"{case}-{n}", {}) for case, _ in FRESH}
        fv = [(r.get("best_at") or {}).get("900") for r in fr.values()]
        f = feats[n]
        row = dict(arm=c["arm"], dev=c["score"], fresh=None if None in fv else float(np.mean(fv)), fresh_cases=fv,
                   **{k: f.get(k) for k in ("dev_gain_worst", "top_share", "case_spread", "nn_design", "late_gain",
                                             "first_feasible", "ast_sim_max", "emb_sim_max", "n_constants")},
                   lib_race=float(f["scaffold"]["lib_race"]), lowfi=float(f["scaffold"]["eval_z_lowfi"]))
        sv = [r.get("survivors") for r in fr.values() if r.get("survivors") is not None]
        row["fresh_survivors"] = float(np.mean([len(s) for s in sv])) if sv else None
        row["_surv"] = {case: r.get("survivors") for case, r in fr.items()}
        if n in sel["rerun"]:
            rr = {case: res.get(f"{case}-{n}-rr", {}) for case in DEV}
            rv = [(r.get("best_at") or {}).get("900") for r in rr.values()]
            row["rerun"] = None if None in rv else float(np.mean(rv))
            row["rerun_shift"] = None if row["rerun"] is None else row["rerun"] - c["score"]
            row["_rr_fp"] = {case: M.fingerprint(with_bounds(r, DEV[case])) for case, r in rr.items()
                             if r.get("best_x")}
        rows[n] = row
    # re-run envelope on development fingerprints (design and curve; the HX1 runs have no survivors)
    pairs = [(fps[n][case], r["_rr_fp"][case]) for n, r in rows.items() if "_rr_fp" in r for case in r["_rr_fp"]]
    env = {}
    for a, b in pairs:
        for k, d in M.behaviour_distance(a, b).items():
            if d is not None:
                env[k] = max(env.get(k, 0.0), d)
    groups = M.clusters(list(rows), lambda a, b: M.mean_components(fps[a], fps[b]), env)
    for g in groups:
        for n in g:
            rows[n]["cluster_size"] = float(len(g))
    for n, r in rows.items():
        ov = [1 - M.jaccard_distance(r["_surv"][case], rows[o]["_surv"][case]) for o in rows if o != n
              for case, _ in FRESH if r["_surv"].get(case) and rows[o]["_surv"].get(case)]
        r["fresh_donor_overlap"] = float(np.mean(ov)) if ov else None
    ok = [n for n, r in rows.items() if r["fresh"] is not None and r["dev"] is not None]
    dev = np.array([rows[n]["dev"] for n in ok])
    fresh = np.array([rows[n]["fresh"] for n in ok])
    gap = fresh - dev
    rgap = residual(gap, dev)
    lines = [f"HX2 Step 2: {len(ok)}/{len(rows)} HX1 candidates feasible on all five fresh topologies "
             f"(fx-c1..c5, 15 min, Galvani); development scores from HX1 (Leonardo).",
             f"re-run envelope from {len(pairs)} development re-run pairs: " +
             ", ".join(f"{k} {v:.3f}" for k, v in env.items()),
             f"behaviour clusters: {len(groups)} (largest {len(groups[0])}): " +
             "; ".join(",".join(g) for g in groups if len(g) > 1)]
    for meth in ("pearson", "spearman"):
        c = M.boot_corr(dev, fresh, method=meth)
        lines.append(f"dev vs fresh {meth}: r {c['r']:+.2f} (CI {c['lo']:+.2f} to {c['hi']:+.2f}), n {c['n']}")
    for arm in ("long", "steered"):
        idx = [i for i, n in enumerate(ok) if rows[n]["arm"] == arm]
        c = M.boot_corr(dev[idx], fresh[idx], method="spearman")
        lines.append(f"  {arm}: spearman {c['r']:+.2f} (CI {c['lo']:+.2f} to {c['hi']:+.2f}), n {c['n']}, "
                     f"mean gap {gap[idx].mean():+.3f}")
    rr = [n for n in ok if rows[n].get("rerun") is not None]
    if len(rr) >= 4:
        conf = np.array([(rows[n]["dev"] + rows[n]["rerun"]) / 2 for n in rr])
        fr = np.array([rows[n]["fresh"] for n in rr])
        a, b = M.boot_corr(np.array([rows[n]["dev"] for n in rr]), fr, method="spearman"), \
            M.boot_corr(conf, fr, method="spearman")
        lines.append(f"top-5-per-arm: dev vs fresh spearman {a['r']:+.2f} (CI {a['lo']:+.2f} to {a['hi']:+.2f}); "
                     f"confirmed (dev+re-run)/2 vs fresh {b['r']:+.2f} (CI {b['lo']:+.2f} to {b['hi']:+.2f}); "
                     f"mean re-run shift {np.mean([rows[n]['rerun_shift'] for n in rr]):+.3f}")
    lines.append("predictor | group | spearman with gap (CI) | with gap residual after dev (CI) | n")
    table = []
    for key, grp, desc in PREDICTORS:
        x = np.array([M.nan(rows[n].get(key)) for n in ok], float)
        if np.isfinite(x).sum() < 4 or np.nanstd(x) == 0:
            continue
        g1, g2 = M.boot_corr(x, gap, method="spearman"), M.boot_corr(x, rgap, method="spearman")
        table.append(dict(key=key, group=grp, desc=desc, gap=g1, resid=g2))
        lines.append(f"  {key:20s} {grp} | {g1['r']:+.2f} ({g1['lo']:+.2f} to {g1['hi']:+.2f}) | "
                     f"{g2['r']:+.2f} ({g2['lo']:+.2f} to {g2['hi']:+.2f}) | {g1['n']}  ({desc})")
    lines.append("per candidate: name arm dev fresh gap re-run cluster")
    for n in sorted(ok, key=lambda n: rows[n]["dev"]):
        r = rows[n]
        lines.append(f"  {n:11s} {r['arm']:7s} {r['dev']:+.3f} {r['fresh']:+.3f} {r['fresh'] - r['dev']:+.3f} "
                     f"{'' if r.get('rerun') is None else format(r['rerun'], '+.3f')} {int(r['cluster_size'])}")
    out = {n: {k: v for k, v in r.items() if not k.startswith("_")} for n, r in rows.items()}
    (S.DATA / "step2-readout.json").write_text(json.dumps(dict(rows=out, envelope=env, groups=groups, table=table),
                                                          indent=1, default=float))
    (S.DATA / "step2-readout.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
