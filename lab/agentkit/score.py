"""`lab score`: a batch against BASE on the same cases, seeds and budget, in units of the measured same-code noise.

d = mean over topologies of (method - control), each topology averaging its seeds (HX4/HX5 paired score, bootstrap
95 % CI over topologies, 4,000 resamples). Noise: the HX5 null calibration (BASE run twice on the 12 screen topologies
at 1,200 s; per-topology same-code differences delta, sigma = SD(delta)) once at least 6 pairs exist, otherwise the GS1
placeholder (same-method spread about 0.1 per case). noise SE = sigma / sqrt(pairs per topology x topologies).
Verdict wording: "within noise" when the CI contains 0 or |d| < 2 noise SE; never a promotion rule by itself.
"""
import math

import numpy as np

from . import curves as CV
from . import paths as P
from . import runs as RU

NZ = P.NOISE
PLACEHOLDER = dict(sigma=NZ["placeholder_sigma"], n=None, null_mean=None, source=NZ["placeholder_source"])


def noise(at_s=None):
    """Same-code sigma at the null's budget, or at objective second at_s of the null's curves (horizon-matched).
    Pairs where either run has no value by at_s are left out and counted in `missing`."""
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


def control(stage, budget, exclude_batch=None, at_s=None):
    """{key: [values]} of BASE on this stage and budget: lab BASE batches, plus HX5's screen reference on the screen.
    With at_s, values are read from the same runs' curves at objective second at_s."""
    out = {}
    for b, rs in RU.batches().items():
        if b == exclude_batch or rs[0]["idea"] != "i000" or rs[0]["stage"] != stage or rs[0]["budget"] != budget:
            continue
        vals = CV.batch_values(rs) if at_s is None else CV.batch_values_at(rs, at_s)
        for k, v in vals.items():
            if v is not None:
                out.setdefault(k, []).append(v)
    src = ["lab BASE batches"] if out else []
    if stage == NZ["stage"] and budget == NZ["budget"]:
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


def score(batch, at_s=None):
    """Paired score at the budget, or at objective second at_s (< budget) of the same runs' curves. At a horizon,
    a run with no feasible full-fidelity value yet is reported (`none_by`) and its topology left out of d; the
    verdict says so. At the budget a missing value still voids the score."""
    rs = RU.batches().get(batch)
    if not rs:
        raise SystemExit(f"no batch {batch}")
    stage, budget = rs[0]["stage"], rs[0]["budget"]
    if at_s is not None and at_s >= budget:
        at_s = None
    cand = CV.batch_values(rs) if at_s is None else CV.batch_values_at(rs, at_s)
    ctl, src = control(stage, budget, exclude_batch=batch, at_s=at_s)
    none_by = None
    if at_s is not None:
        done = {r["key"] for r in rs if CV.curve(P.RAW / r["batch"], r["key"]) is not None}
        none_by = dict(method=sorted(k for k in done if cand.get(k) is None),
                       base=sorted(k for k in cand if k in done and not ctl.get(k)))
        cand = {k: v for k, v in cand.items() if k in done and v is not None}
    topo, missing, per = paired(cand, ctl)
    nz = noise(at_s)
    vals = list(topo.values())
    res = dict(batch=batch, idea=rs[0]["idea"], stage=stage, budget=budget, horizon_s=at_s or budget, control=src,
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


def text(r):
    n = r["noise"]
    hz = "" if r.get("horizon_s", r["budget"]) == r["budget"] else f" at {r['horizon_s']} s"
    lines = [f"{r['batch']} ({r['idea']}, {r['stage']}, {r['budget']} s{hz}): {r['n_runs']}/{r['n_planned']} runs with a value, "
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
