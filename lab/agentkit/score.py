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


def noise():
    ref, null = CV.null_values(NZ["ref"]), CV.null_values(NZ["null"])
    d = [null[k] - ref[k] for k in ref if ref.get(k) is not None and null.get(k) is not None]
    if len(d) < NZ["min_pairs"]:
        return dict(PLACEHOLDER, hx5_pairs=len(d))
    return dict(sigma=float(np.std(d, ddof=1)), n=len(d), null_mean=float(np.mean(d)), hx5_pairs=len(d),
                source=f"null: {NZ['null']} - {NZ['ref']}, {len(d)} topologies at {NZ['budget']} s "
                f"({NZ['null_dir'].relative_to(P.ROOT)})")


def control(stage, budget, exclude_batch=None):
    """{key: [values]} of BASE on this stage and budget: lab BASE batches, plus HX5's screen reference on the screen."""
    out = {}
    for b, rs in RU.batches().items():
        if b == exclude_batch or rs[0]["idea"] != "i000" or rs[0]["stage"] != stage or rs[0]["budget"] != budget:
            continue
        for k, v in CV.batch_values(rs).items():
            if v is not None:
                out.setdefault(k, []).append(v)
    src = ["lab BASE batches"] if out else []
    if stage == NZ["stage"] and budget == NZ["budget"]:
        for k, v in CV.null_values(NZ["ref"]).items():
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


def score(batch):
    rs = RU.batches().get(batch)
    if not rs:
        raise SystemExit(f"no batch {batch}")
    stage, budget = rs[0]["stage"], rs[0]["budget"]
    cand = CV.batch_values(rs)
    ctl, src = control(stage, budget, exclude_batch=batch)
    topo, missing, per = paired(cand, ctl)
    nz = noise()
    vals = list(topo.values())
    res = dict(batch=batch, idea=rs[0]["idea"], stage=stage, budget=budget, control=src, noise=nz,
               n_topologies=len(vals), n_runs=sum(v is not None for v in cand.values()), n_planned=len(cand),
               missing=missing, per_topology=topo, no_control=[k for k in cand if not ctl.get(k)])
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
    lines = [f"{r['batch']} ({r['idea']}, {r['stage']}, {r['budget']} s): {r['n_runs']}/{r['n_planned']} runs with a value, "
             f"{r['n_topologies']} topologies paired",
             f"  control: {'; '.join(r['control']) or 'none'}",
             f"  noise: sigma {n['sigma']:.3f} per topology pair ({n['source']})"]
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
