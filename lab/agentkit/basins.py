"""`lab basins`: does an idea's depth gain come from polishing BASE's valley or from reaching another valley?

Each run of a batch is paired with BASE on the same case and seed and cluster (the controls `lab score` uses). For every
pair, d = method - control (at the budget, or at objective second `at_s` of the same curves), and the two endpoints
(result.json `best_bounded`, the only design a run saves, i.e. the budget endpoint) are put in the same basin or not:

* `share` (default when ST1 diagnostics exist): the overlap of the two designs' hard-side carrier-power shares per
  component (1 - total-variation distance of `hard_MW` normalised to 1) is at least 0.5, i.e. most of the power runs
  through the same components. Scale-free and threshold-free per component. Known answer (ST1, Round 4, 4 h starts):
  polish, relax-and-re-impose, hops and 2x-power arms, whose routing ST1 found unchanged, all overlap 0.70-0.99.
* `route`: same coarse power family (components at the hard limit, legs > 3 MW,
  series pairs) and the same set of legs above 1 MW (design.route_basins' rule). Brittle: on ST1 pure polish flips
  it on 3/10 cases (more components reach the limit; `top_legs` lists only 4 legs).
* `core`: same family and the same legs above 3 MW (sensitivity: the 1 MW cut splits designs whose fourth leg sits at
  the threshold).
* `unit`: RMS unit-space distance below design.MIN_U with cached bounds (review.py's fallback). Same-code BASE pairs
  at 1,200 s are 0.15-0.65 apart, so at 0.05 this calls almost every pair a valley change; read it with the null.

The split is additive: d = polish + valley, polish = mean over topologies of mean(d x same basin), valley likewise.
Shares, conditional means (pooled over pairs) and contributions get percentile bootstrap 95 % CIs over topologies.
Valley changes are split into moves to a deeper valley (d < 0 at the horizon) and to a shallower one. The same split
of BASE against its own same-seed rerun (the HX5 null) is the reference for how often valleys change by chance.
"""
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from . import backends as BK
from . import curves as CV
from . import design as D
from . import paths as P
from . import recording as REC
from . import runs as RU
from . import score as S

NZ = P.NOISE
CRITERIA = ("auto", "share", "route", "core", "unit")
SHARE_CUT = 0.5
NBOOT, SEED = 4000, 20261128


def endpoint(d, key):
    eps = D._read(Path(d) / key / "result.json", f"{Path(d).name}/{key}", key)
    return eps[0] if eps else None


def run_value(d, key, budget, at_s=None):
    return CV.value(d, key, budget)[0] if at_s is None else CV.curve_at(d, key, at_s)


def control_dirs(stage, budget, cluster, exclude_batch=None, record=False):
    """[(raw dir, keys or None)] of BASE with the same stage, budget, cluster and recorder setting."""
    out = []
    for b, rs in RU.batches().items():
        if b == exclude_batch or rs[0]["idea"] != "i000" or rs[0]["stage"] != stage or rs[0]["budget"] != budget:
            continue
        keys = {r["key"] for r in rs if r.get("job") and BK.of(r) == cluster and REC.of(r) == record}
        if keys:
            out.append((P.RAW / b, keys))
    if cluster == "galvani" and not record and stage == NZ["stage"] and budget == NZ["budget"]:
        out.append((NZ["null_dir"] / "raw" / NZ["ref"], None))
    return out


def make_pairs(cand_dir, keys, ctl_dirs, budget, at_s=None):
    """Pairs (method run, control run) with a value at the horizon and a saved endpoint on both sides."""
    out, skipped = [], []
    for k in keys:
        v, e = run_value(cand_dir, k, budget, at_s), endpoint(cand_dir, k)
        if v is None or e is None:
            skipped.append(k)
            continue
        for cd, ck in ctl_dirs:
            if ck is not None and k not in ck:
                continue
            cv, ce = run_value(cd, k, budget, at_s), endpoint(cd, k)
            if cv is not None and ce is not None:
                out.append(dict(key=k, topology=k.rsplit("-s", 1)[0], d=v - cv, method=e, control=ce))
    return out, skipped


def route_of(diag, core=False):
    """Basin key of an ST1 diagnostic row: (coarse family, legs above 1 MW, or 3 MW with core)."""
    cut = 3.0 if core else 1.0
    legs = tuple(sorted(g for g, mw in zip(diag.get("top_legs", []), diag.get("top_leg_MW", [])) if mw > cut))
    return (diag.get("n_hard_at_limit"), diag.get("legs_gt3MW"), diag.get("series3")), legs


def overlap(a, b):
    """Overlap of hard-side carrier-power shares per component (1 = same components in the same proportions)."""
    A, B = dict(a.get("hard_MW") or []), dict(b.get("hard_MW") or [])
    sa, sb = sum(A.values()), sum(B.values())
    if not sa or not sb:
        return None
    return float(sum(min(A.get(k, 0) / sa, B.get(k, 0) / sb) for k in set(A) | set(B)))


def _diag(e):
    p = P.DIAG / f"{D.diag_key(e)}.json"
    return json.loads(p.read_text()) if p.exists() else None


def classify(pairs, criterion="auto", compute=True):
    """Sets pair['same'] (True/False/None) and returns the criterion used. auto = route when every endpoint has an
    ST1 diagnostic (computed when `compute`, CPU, ~10 s per endpoint), else unit distance with cached bounds."""
    if criterion not in CRITERIA:
        raise SystemExit(f"criterion must be one of {CRITERIA}")
    eps = [p[s] for p in pairs for s in ("method", "control")]
    if criterion != "unit" and compute and eps:
        D.power(eps)
    have = all(_diag(e) for e in eps)
    if criterion == "auto":
        criterion = "share" if have and eps else "unit"
    for p in pairs:
        b = D.bounds(p["method"]["topology_seed"], compute=False)
        if b is not None:
            p["dist"] = float(np.sqrt(np.mean((D.unit(p["method"]["x"], b) - D.unit(p["control"]["x"], b)) ** 2)))
        if criterion == "unit":
            p["same"] = None if b is None else p["dist"] < D.MIN_U
        a, c = _diag(p["method"]), _diag(p["control"])
        if a and c:
            p["overlap"] = overlap(a, c)
            p["routes"] = [route_of(a, criterion == "core")[1], route_of(c, criterion == "core")[1]]
        if criterion == "share":
            p["same"] = None if p.get("overlap") is None else p["overlap"] >= SHARE_CUT
        elif criterion != "unit":
            p["same"] = None if a is None or c is None else \
                route_of(a, criterion == "core") == route_of(c, criterion == "core")
    return criterion


def _stats(topo):
    """topo: [[(d, same), ...] per topology] -> the additive split."""
    flat = [x for t in topo for x in t]
    d = np.array([x[0] for x in flat])
    s = np.array([x[1] for x in flat], bool)
    tm = lambda f: float(np.mean([np.mean([f(dd, ss) for dd, ss in t]) for t in topo]))  # noqa: E731
    out = dict(d=tm(lambda dd, ss: dd), share_same=tm(lambda dd, ss: float(ss)),
               polish=tm(lambda dd, ss: dd * ss), valley=tm(lambda dd, ss: dd * (not ss)),
               valley_deeper=tm(lambda dd, ss: dd * (not ss and dd < 0)),
               valley_shallower=tm(lambda dd, ss: dd * (not ss and dd >= 0)),
               mean_d_same=float(d[s].mean()) if s.any() else np.nan,
               mean_d_valley=float(d[~s].mean()) if (~s).any() else np.nan)
    out["polish_fraction"] = out["polish"] / out["d"] if out["d"] < 0 else np.nan
    return out


def split(pairs):
    """Additive polish/valley decomposition with bootstrap CIs over topologies (unclassified pairs left out)."""
    by = {}
    for p in pairs:
        if p.get("same") is not None:
            by.setdefault(p["topology"], []).append((p["d"], bool(p["same"])))
    if not by:
        return None
    topo = list(by.values())
    est = _stats(topo)
    rng = np.random.default_rng(SEED)
    boots = [_stats([topo[i] for i in rng.integers(0, len(topo), len(topo))]) for _ in range(NBOOT)] \
        if len(topo) > 1 else []
    ci = {}
    for k in est:
        xs = np.array([b[k] for b in boots], float)
        xs = xs[np.isfinite(xs)]
        ci[k] = [float(np.percentile(xs, 2.5)), float(np.percentile(xs, 97.5))] if len(xs) else [None, None]
    flat = [p for p in pairs if p.get("same") is not None]
    vc = [p for p in flat if not p["same"]]
    clean = lambda v: None if isinstance(v, float) and not np.isfinite(v) else v  # noqa: E731
    return dict({k: clean(v) for k, v in est.items()}, ci=ci, n_pairs=len(flat), n_topologies=len(topo),
                n_same=sum(p["same"] for p in flat), n_valley=len(vc), n_valley_deeper=sum(p["d"] < 0 for p in vc),
                n_valley_shallower=sum(p["d"] >= 0 for p in vc),
                unclassified=sorted(p["key"] for p in pairs if p.get("same") is None))


def null_reference(criterion="route", compute=True, at_s=None, cluster="galvani", stage=None, budget=None,
                   record=False):
    """The same split for BASE against BASE: how often valleys change by chance, on this cluster.
    Unrecorded Galvani: HX5's same-seed rerun vs its reference. Otherwise: the oldest pair of on-cluster lab BASE
    batches with comparable results at this stage, budget and recorder setting, later against earlier.
    None if the cluster has no such pair."""
    stage, budget = stage or NZ["stage"], int(budget or NZ["budget"])
    if cluster == "galvani" and not record:
        if stage != NZ["stage"] or budget != int(NZ["budget"]):
            return None
        ref, null = NZ["null_dir"] / "raw" / NZ["ref"], NZ["null_dir"] / "raw" / NZ["null"]
        if not ref.exists() or not null.exists():
            return None
        keys = sorted(x.name for x in null.iterdir() if x.is_dir())
        pairs, _ = make_pairs(null, keys, [(ref, None)], budget, at_s)
        source = "Galvani HX5 null: same-seed BASE rerun vs screen-ref"
    else:
        bs = []
        for b, rs in sorted(RU.batches().items()):
            if rs[0]["idea"] != "i000" or rs[0]["stage"] != stage or int(rs[0]["budget"]) != budget:
                continue
            keys = {r["key"] for r in rs if r.get("job") and BK.of(r) == cluster and REC.of(r) == record}
            if keys:
                bs.append((b, keys))
        for (b0, k0), (b1, k1) in combinations(bs, 2):
            pairs, _ = make_pairs(P.RAW / b1, sorted(k1 & k0), [(P.RAW / b0, k0)], budget, at_s)
            if pairs:
                break
        else:
            return None
        source = f"{cluster} null: BASE {b1} vs BASE {b0}"
    used = classify(pairs, criterion, compute)
    return dict(criterion=used, split=split(pairs), pairs=[_brief(p) for p in pairs], cluster=cluster, source=source)


def _brief(p):
    return {k: p.get(k) for k in ("key", "d", "same", "overlap", "dist", "routes")} | dict(method=p["method"]["label"],
                                                                                 control=p["control"]["label"])


def run(batch, at_s=None, cluster=None, criterion="auto", compute=True, null=True):
    cluster, rs = S.batch_rows(batch, cluster)
    stage, budget = rs[0]["stage"], rs[0]["budget"]
    recorded = REC.setting(rs)
    if at_s is not None and at_s >= budget:
        at_s = None
    pairs, skipped = make_pairs(P.RAW / batch, [r["key"] for r in rs],
                                control_dirs(stage, budget, cluster, batch, recorded), budget, at_s)
    used = classify(pairs, criterion, compute)
    ref = null_reference(used, compute, at_s, cluster, stage, budget, recorded) if null else None
    return dict(batch=batch, idea=rs[0]["idea"], stage=stage, budget=budget, horizon_s=at_s or budget,
                cluster=cluster, criterion=used, split=split(pairs), skipped=skipped,
                pairs=[_brief(p) for p in pairs], null=ref)


def record(r):
    """Compact split for the idea tree."""
    s = r["split"] or {}
    keep = ("d", "share_same", "polish", "valley", "valley_deeper", "valley_shallower", "polish_fraction",
            "mean_d_same", "mean_d_valley", "n_pairs", "n_same", "n_valley", "n_valley_deeper", "ci")
    nul = (r.get("null") or {}).get("split") or {}
    return dict({k: s.get(k) for k in keep}, criterion=r["criterion"], horizon_s=r["horizon_s"],
                null_share_same=nul.get("share_same"), null_n_pairs=nul.get("n_pairs"),
                null_valley=nul.get("valley"), null_valley_ci=(nul.get("ci") or {}).get("valley"))


def _ci(s, k):
    lo, hi = s["ci"][k]
    return f"[{lo:+.3f}, {hi:+.3f}]" if lo is not None else "[-]"


def text_split(s, label="split"):
    if not s:
        return [f"  {label}: no classified pairs"]
    f = lambda v: "-" if v is None else f"{v:+.3f}"  # noqa: E731
    out = [f"  {label}: {s['n_pairs']} pairs on {s['n_topologies']} topologies; d = {f(s['d'])} "
           f"= polish {f(s['polish'])} {_ci(s, 'polish')} + valley change {f(s['valley'])} {_ci(s, 'valley')}",
           f"    same basin (polish): {s['n_same']}/{s['n_pairs']} pairs, share {s['share_same']:.2f} "
           f"{_ci(s, 'share_same').replace('+', '')}, mean d within {f(s['mean_d_same'])} {_ci(s, 'mean_d_same')}",
           f"    other basin (valley change): {s['n_valley']}/{s['n_pairs']}, mean d within {f(s['mean_d_valley'])} "
           f"{_ci(s, 'mean_d_valley')}; to a deeper valley {s['n_valley_deeper']} (contributes "
           f"{f(s['valley_deeper'])}), to a shallower one {s['n_valley_shallower']} (contributes "
           f"{f(s['valley_shallower'])})"]
    if s["polish_fraction"] is not None and s["valley"] > 0:
        out.append(f"    the whole gain is polish: valley changes cost depth ({f(s['valley'])})")
    elif s["polish_fraction"] is not None and s["polish"] > 0:
        out.append(f"    the whole gain is valley change: polish costs depth ({f(s['polish'])})")
    elif s["polish_fraction"] is not None:
        lo, hi = s["ci"]["polish_fraction"]
        ci = f" (CI {lo:.0%} to {hi:.0%} over topology resamples with a gain)" if lo is not None else ""
        out.append(f"    polish carries {s['polish_fraction']:.0%} of the gain{ci}")
    if s["unclassified"]:
        out.append(f"    unclassified (no diagnostics/bounds): {', '.join(s['unclassified'])}")
    return out


def text(r, per_pair=True):
    hz = "" if r["horizon_s"] == r["budget"] else f", d at {r['horizon_s']} s (basins from the budget endpoints)"
    lines = [f"{r['batch']} ({r['idea']}, {r['stage']}, {r['budget']} s, {r['cluster']}{hz}): polish vs valley change, "
             f"basin criterion '{r['criterion']}'"]
    lines += text_split(r["split"])
    if r["skipped"]:
        lines.append(f"  no value or endpoint (not paired): {', '.join(r['skipped'])}")
    if r.get("null"):
        lines += text_split(r["null"]["split"], f"reference, BASE vs BASE ({r['null'].get('source', 'Galvani HX5 null')}, "
                                                f"{r['null']['criterion']})")
    elif r.get("cluster", "galvani") != "galvani":
        lines.append(f"  reference: no {r['cluster']} null (needs two on-cluster BASE batches of this stage and budget)")
    if per_pair:
        lines.append("  per pair: " + ", ".join(
            f"{p['key']} {'same' if p['same'] else 'other' if p['same'] is not None else '?'} {p['d']:+.3f}"
            + (f" (overlap {p['overlap']:.2f})" if p.get("overlap") is not None else "")
            + (f" (u {p['dist']:.2f})" if p.get("dist") is not None and p.get("overlap") is None else "")
            for p in r["pairs"]))
    return "\n".join(lines)
