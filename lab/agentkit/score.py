"""`lab score`: a batch against BASE on the same cases, seeds and budget, in units of the measured same-code noise.

d = mean over topologies of (method - control), each topology averaging its seeds (HX4/HX5 paired score, bootstrap
95 % CI over topologies, 4,000 resamples). Noise: the HX5 null calibration (BASE run twice on the 12 screen topologies
at 1,200 s; per-topology same-code differences delta, sigma = SD(delta)) once at least 6 pairs exist, otherwise the GS1
placeholder (same-method spread about 0.1 per case). noise SE = sigma / sqrt(pairs per topology x topologies).
Verdict wording: "within noise" when the CI contains 0 or |d| < 2 noise SE; never a promotion rule by itself.

Clusters: a batch is scored only against BASE runs on its own cluster (Leonardo and Ferranti need their own BASE
batches; Ferranti's H100s evaluate faster, so horizon values shift). A batch spanning clusters must name one with
`cluster`. Off Galvani, sigma comes from two on-cluster BASE batches once they pair on enough topologies; until then
the Galvani null is transferred and labelled as such.
"""
import math

import numpy as np

from . import backends as BK
from . import curves as CV
from . import gate as G
from . import paths as P
from . import recording as REC
from . import runs as RU

NZ = P.NOISE
PLACEHOLDER = dict(sigma=NZ["placeholder_sigma"], n=None, null_mean=None, source=NZ["placeholder_source"])


def noise(at_s=None, cluster="galvani", stage=None, budget=None, record=False):
    """Same-code sigma at the null's budget, or at objective second at_s of the null's curves (horizon-matched).
    Pairs where either run has no value by at_s are left out and counted in `missing`. Off Galvani: two on-cluster
    BASE batches of this stage and budget, else the Galvani value marked as transferred."""
    if cluster != "galvani":
        return _cluster_noise(at_s, cluster, stage or NZ["stage"], budget or NZ["budget"], record)
    if at_s is None or at_s == NZ["budget"]:
        ref, null, h = CV.null_values(NZ["ref"]), CV.null_values(NZ["null"]), NZ["budget"]
    else:
        ref, null, h = CV.null_values_at(NZ["ref"], at_s), CV.null_values_at(NZ["null"], at_s), at_s
    d = [null[k] - ref[k] for k in ref if ref.get(k) is not None and null.get(k) is not None]
    miss = sum(1 for k in ref if ref.get(k) is None or null.get(k) is None)
    if len(d) < NZ["min_pairs"]:
        return dict(PLACEHOLDER, hx5_pairs=len(d), horizon_s=h, missing=miss)
    return dict(sigma=float(np.std(d, ddof=1)), n=len(d), null_mean=float(np.mean(d)), hx5_pairs=len(d),
                horizon_s=h, missing=miss,
                source=f"null: {NZ['null']} - {NZ['ref']}, {len(d)} topologies at {h} s "
                f"({NZ['null_dir'].relative_to(P.ROOT)})")


def _cluster_noise(at_s, cluster, stage, budget, record=False):
    per = [v for v in _base_batches(stage, budget, cluster, at_s, record=record).values() if any(x is not None for x in v.values())]
    gal = noise(at_s)
    if len(per) >= 2:
        a, b = per[0], per[1]
        topo = {}
        for k in a:
            if a.get(k) is not None and b.get(k) is not None:
                topo.setdefault(k.rsplit("-s", 1)[0], []).append(b[k] - a[k])
        d = [float(np.mean(x)) for x in topo.values()]
        if len(d) >= NZ["min_pairs"]:
            return dict(sigma=float(np.std(d, ddof=1)), n=len(d), null_mean=float(np.mean(d)), horizon_s=at_s or budget,
                        missing=len(a) - len(d), cluster=cluster,
                        source=f"{cluster} null: two lab BASE batches, {len(d)} topologies at {at_s or budget} s")
    if stage != NZ["stage"]:  # e.g. confirm: this cluster's own screen null at the matched horizon
        h = min(at_s or budget, NZ["budget"])
        own = _cluster_noise(h if h < NZ["budget"] else None, cluster, NZ["stage"], NZ["budget"], record)
        if not own.get("transferred"):
            return dict(own, transferred=True, horizon_s=at_s or budget,
                        source=f"TRANSFERRED from the {cluster} screen null at {h} s ({own['source']})")
    return dict(gal, cluster=cluster, transferred=True,
                source=f"TRANSFERRED from Galvani ({gal['source']}); no {cluster} null with >= {NZ['min_pairs']} "
                f"topologies yet")


def _base_batches(stage, budget, cluster, at_s=None, exclude_batch=None, record=False):
    """{batch: {key: value}} of lab BASE batches of this stage and budget, runs on `cluster` only, with the given
    recorder setting (lab/agentkit/recording.py)."""
    out = {}
    for b, rs in RU.batches().items():
        if b == exclude_batch or rs[0]["idea"] != "i000" or rs[0]["stage"] != stage or rs[0]["budget"] != budget:
            continue
        rs = [r for r in rs if r.get("job") and BK.of(r) == cluster and REC.of(r) == record]
        if rs:
            out[b] = CV.batch_values(rs) if at_s is None else CV.batch_values_at(rs, at_s)
    return out


def control(stage, budget, exclude_batch=None, at_s=None, cluster="galvani", record=False):
    """{key: [values]} of BASE on this stage, budget and cluster: lab BASE batches (their runs on this cluster only),
    plus HX5's Galvani screen reference on the Galvani screen. With at_s, values are read from the same runs' curves
    at objective second at_s."""
    out = {}
    for vals in _base_batches(stage, budget, cluster, at_s, exclude_batch, record).values():
        for k, v in vals.items():
            if v is not None:
                out.setdefault(k, []).append(v)
    src = [f"lab BASE batches on {cluster}" + (" (recorded)" if record else "")] if out else []
    if cluster == "galvani" and stage == NZ["stage"] and budget == NZ["budget"] and not record:  # HX5 ref: unrecorded
        vals = CV.null_values(NZ["ref"]) if at_s is None else CV.null_values_at(NZ["ref"], at_s)
        for k, v in vals.items():
            if v is not None:
                out.setdefault(k, []).append(v)
        src.append(f"{NZ['ref']} (same executed sources, seeds, budget and venv)")
    return out, src


def paired(cand, ctl):
    """cand {key: value}, ctl {key: [values]} -> per-topology mean differences."""
    per, missing = {}, []
    for k, v in cand.items():
        if not ctl.get(k):
            continue
        if v is None:
            missing.append(k)
            continue
        per.setdefault(k.rsplit("-s", 1)[0], []).append(v - float(np.mean(ctl[k])))
    return {t: float(np.mean(x)) for t, x in sorted(per.items())}, missing, per


def verdict(d, lo, hi, se):
    if d is None:
        return "no score (missing values)"
    ci0 = lo is None or (lo <= 0 <= hi)
    if ci0 or abs(d) < 2 * se:
        return "within noise"
    return "deeper than BASE beyond noise" if d < 0 else "shallower than BASE beyond noise"


def batch_rows(batch, cluster=None):
    """(cluster, rows) of a batch without withdrawn rows; refuses a batch spanning clusters unless one is named."""
    rs = RU.batches().get(batch)
    if not rs:
        raise SystemExit(f"no batch {batch}")
    gone = BK.withdrawn()
    rs = [r for r in rs if (r["batch"], r["key"]) not in gone]
    where = {(BK.of(r) if r.get("job") else BK.queued_cluster(r)) for r in rs}
    if cluster is None:
        if len(where) > 1:
            raise SystemExit(f"refused: {batch} spans clusters {sorted(where)}; pairs never cross clusters, pass "
                             "--cluster")
        cluster = where.pop() if where else "galvani"
    rs = [r for r in rs if (BK.of(r) if r.get("job") else BK.queued_cluster(r)) == cluster]
    if not rs:
        raise SystemExit(f"{batch} has no runs on {cluster}")
    return cluster, rs


def score(batch, at_s=None, cluster=None):
    """Paired score at the budget, or at objective second at_s (< budget) of the same runs' curves, against BASE on
    the batch's own cluster. At a horizon, a run with no feasible full-fidelity value yet is reported (`none_by`)
    and its topology left out of d; the verdict says so. At the budget a missing value still voids the score."""
    cluster, rs = batch_rows(batch, cluster)
    stage, budget = rs[0]["stage"], rs[0]["budget"]
    if at_s is not None and at_s >= budget:
        at_s = None
    cand = CV.batch_values(rs) if at_s is None else CV.batch_values_at(rs, at_s)
    record = REC.setting(rs)  # pairs share the recorder setting (its overhead is on the clock)
    ctl, src = control(stage, budget, exclude_batch=batch, at_s=at_s, cluster=cluster, record=record)
    if not ctl and control(stage, budget, exclude_batch=batch, at_s=at_s, cluster=cluster, record=not record)[0]:
        raise SystemExit(f"refused: {batch} has recorder={record} but BASE on {cluster} exists only with "
                         f"recorder={not record}; mixed pairs are not scored (queue a matching BASE batch)")
    none_by = None
    if at_s is not None:
        done = {r["key"] for r in rs if CV.curve(P.RAW / r["batch"], r["key"]) is not None}
        none_by = dict(method=sorted(k for k in done if cand.get(k) is None),
                       base=sorted(k for k in cand if k in done and not ctl.get(k)))
        cand = {k: v for k, v in cand.items() if k in done and v is not None}
    topo, missing, per = paired(cand, ctl)
    nz = noise(at_s, cluster, stage, budget, record)
    vals = list(topo.values())
    res = dict(batch=batch, idea=rs[0]["idea"], stage=stage, budget=budget, horizon_s=at_s or budget, control=src,
               cluster=cluster, record=record,
               noise=nz, n_topologies=len(vals), n_runs=sum(v is not None for v in cand.values()),
               n_planned=len(rs), missing=missing, per_topology=topo, none_by=none_by,
               no_control=[k for k in cand if not ctl.get(k)])
    if not vals or missing:
        res.update(d=None, ci=[None, None], z=None, se=None, verdict=verdict(None, None, None, 0))
        return res
    pairs = sum(len(x) for x in per.values())
    se = nz["sigma"] / math.sqrt(pairs)
    d = float(np.mean(vals))
    lo, hi = CV.HS.boot_ci(vals)
    res.update(d=d, ci=[lo, hi], se=se, z=d / se, deeper=sum(x < 0 for x in vals), verdict=verdict(d, lo, hi, se))
    return res


def score_horizons(batch, cluster=None):
    """The default `lab score`: the stage's primary horizon (screen 1,200 s, confirm 1,800 s, r4 4 h; gate.py) at the
    top level, every secondary horizon (the 300-s filter first among them) under `horizons`, and the gate without
    basins (the CLI adds a recorded or computed basins split)."""
    cluster, rs = batch_rows(batch, cluster)
    stage, budget = rs[0]["stage"], int(rs[0]["budget"])
    p = G.primary_s(stage, budget)
    r = score(batch, None if p >= budget else p, cluster)
    r["horizons"] = {str(h): score(batch, h, cluster) for h in G.also_s(stage, budget)}
    r["primary_s"] = p
    r["gate"] = G.decide(r, r["horizons"].get(str(G.FILTER_S)))
    return r


def short_line(r):
    if r["d"] is None:
        return f"  at {r['horizon_s']} s: no score ({r['verdict']})"
    ci = f"CI {r['ci'][0]:+.3f} to {r['ci'][1]:+.3f}" if r["ci"][0] is not None else "no CI"
    return (f"  at {r['horizon_s']} s: d = {r['d']:+.3f} ({ci}), noise SE {r['se']:.3f}, deeper on "
            f"{r['deeper']}/{r['n_topologies']}, {r['verdict']}")


def text_horizons(r):
    """Primary horizon in full, then the secondary horizons, then the gate and label."""
    lines = [text(r).replace(f"{r['batch']} (", f"{r['batch']} PRIMARY (", 1)]
    hz = r.get("horizons") or {}
    if hz:
        lines.append("  secondary horizons (the 300-s read is a cheap filter, not the judge):")
        lines += [short_line(x) for x in hz.values()]
    if r.get("gate"):
        lines += G.text(r["gate"])
    return "\n".join(lines)


def text(r):
    n = r["noise"]
    hz = "" if r.get("horizon_s", r["budget"]) == r["budget"] else f" at {r['horizon_s']} s"
    lines = [f"{r['batch']} ({r['idea']}, {r['stage']}, {r['budget']} s{hz}, {r.get('cluster', 'galvani')}): "
             f"{r['n_runs']}/{r['n_planned']} runs with a value, "
             f"{r['n_topologies']} topologies paired",
             f"  control: {'; '.join(r['control']) or 'none'}",
             f"  noise: sigma {n['sigma']:.3f} per topology pair ({n['source']})"]
    if r.get("none_by") and (r["none_by"]["method"] or r["none_by"]["base"]):
        lines.append(f"  no feasible full-fidelity value by {r['horizon_s']} s: method {r['none_by']['method'] or '-'}; "
                     f"BASE {r['none_by']['base'] or '-'} (left out of d)")
    if r["d"] is None:
        lines.append(f"  score: none - {r['verdict']}; missing {r['missing'] or '-'}; no control for {r['no_control'] or '-'}")
        return "\n".join(lines)
    ci = f"CI {r['ci'][0]:+.3f} to {r['ci'][1]:+.3f}" if r["ci"][0] is not None else "no CI (one topology)"
    lines.append(f"  d = {r['d']:+.3f} ({ci}), noise SE {r['se']:.3f}, d/SE {r['z']:+.1f}, deeper on "
                 f"{r['deeper']}/{r['n_topologies']}")
    lines.append(f"  verdict: {r['verdict'].upper()}")
    lines.append("  per topology: " + ", ".join(f"{k} {v:+.3f}" for k, v in r["per_topology"].items()))
    if r["no_control"]:
        lines.append(f"  not paired (no BASE value): {', '.join(r['no_control'])}")
    return "\n".join(lines)
