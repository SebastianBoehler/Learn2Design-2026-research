"""Aggregate stage-0 design JSONs (lab.mechanism.resonance_stage0) into summary.json.

    ../../../.venv/bin/python -m lab.mechanism.resonance_stage0_summary DIR

Effect sizes with 95 % percentile bootstrap CIs over designs (10 000 resamples; draws are averaged within
a design first, so designs are the unit), and Wilson intervals for shares of draws.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

BOOT, RNG = 10_000, 2026102502


def boot_ci(v):
    v = np.asarray([a for a in v if np.isfinite(a)], float)
    if len(v) == 0:
        return dict(n=0)
    rng = np.random.default_rng(RNG)
    means = v[rng.integers(0, len(v), (BOOT, len(v)))].mean(axis=1)
    return dict(
        n=len(v),
        mean=float(v.mean()),
        median=float(np.median(v)),
        ci95=[float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))],
    )


def wilson(k, n, z=1.96):
    if n == 0:
        return dict(k=0, n=0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return dict(k=int(k), n=int(n), share=p, ci95=[max(0.0, float(c - h)), min(1.0, float(c + h))])


def state(c):
    if not c["found"]:
        return "no_peak"
    d = abs(c["delta"])
    return "resonant" if d < 0.1 else ("detuned" if d <= 3 else "off_peak")


def summarize(designs):
    out = dict(designs=[d["topology_seed"] for d in designs])
    ref = np.array([d["ref"]["loss"] for d in designs])
    out["ref_loss"] = boot_ci(ref)
    # recovery of the scramble damage on the objective value (loss + penalty), per condition
    tot = {k: np.array([[r["total"] for r in d["conditions"][k]] for d in designs]) for k in designs[0]["conditions"]}
    damage = tot["C0"].mean(1) - ref
    out["value_minus_ref"] = {k: boot_ci(v.mean(1) - ref) for k, v in tot.items()}
    out["share_of_damage_recovered"] = {k: boot_ci((tot["C0"].mean(1) - v.mean(1)) / damage) for k, v in tot.items()}
    out["feasible_share"] = {
        k: wilson(
            sum(r["feasible"] for d in designs for r in d["conditions"][k]),
            sum(len(d["conditions"][k]) for d in designs),
        )
        for k in tot
    }
    c3 = np.array([d["burst"]["C3"] for d in designs], float)
    ctl = np.array([d["burst"]["Ctl"] for d in designs], float)
    c3[~np.isfinite(c3)], ctl[~np.isfinite(ctl)] = np.nan, np.nan
    out["burst"] = dict(
        C3_minus_ref=boot_ci(np.nanmean(c3, 1) - ref),
        Ctl_minus_ref=boot_ci(np.nanmean(ctl, 1) - ref),
        C3_minus_Ctl=boot_ci(np.nanmean(c3 - ctl, 1)),
        C3_better_draws=wilson(int(np.nansum(c3 < ctl)), int(np.sum(np.isfinite(c3) & np.isfinite(ctl)))),
        deep_C3=wilson(int(np.nansum(c3 < 0)), c3.size),
        deep_Ctl=wilson(int(np.nansum(ctl < 0)), ctl.size),
        no_feasible=dict(C3=int(np.sum(np.isnan(c3))), Ctl=int(np.sum(np.isnan(ctl)))),
    )
    cav = [c for d in designs for c in d["cavities"]]
    found = [c for c in cav if c["found"]]
    out["checks"] = dict(
        linearity_max_rel_dev=float(max(max(d["linearity"].values()) for d in designs)),
        cavities_per_design=boot_ci([d["n_cavities"] for d in designs]),
        states={
            s: wilson(sum(state(c) == s for c in cav), len(cav)) for s in ("resonant", "detuned", "off_peak", "no_peak")
        },
        peak_vs_analytic_in_hw=boot_ci([abs(c["peak"] - c["analytic_res_offset"]) / c["hwhm_analytic"] for c in found]),
        hwhm_measured_over_analytic=boot_ci([c["hwhm"] / c["hwhm_analytic"] for c in found]),
        lock_failure_share=wilson(
            sum(sum(d["lock_failures"]) for d in designs), sum(sum(d["lock_steps"]) for d in designs)
        ),
    )
    rk = [d["rank"] for d in designs]
    out["enumeration"] = dict(
        r=[x["r"] for x in rk],
        true_rank=[x["true_rank"] for x in rk],
        n_canonical=[x["n_canonical"] for x in rk],
        true_rank_quantile=boot_ci([x["true_rank"] / x["n_canonical"] for x in rk]),
        best_is_detuned=wilson(sum(x["best_detuned"] for x in rk), len(rk)),
        burst_best_minus_ref=boot_ci(
            [min([b for b in x["burst_best"] if np.isfinite(b)], default=np.nan) - r for x, r in zip(rk, ref)]
        ),
        burst_best_minus_Ctl_draw0=boot_ci(
            [
                min([b for b in x["burst_best"] if np.isfinite(b)], default=np.nan) - d["burst"]["Ctl"][0]
                for x, d in zip(rk, designs)
            ]
        ),
        deep_any=wilson(sum(any(b < 0 for b in x["burst_best"]) for x in rk), len(rk)),
    )
    return out


def main():
    root = Path(sys.argv[1])
    designs = [json.loads(p.read_text()) for p in sorted(root.glob("design-*.json"))]
    designs = [d for d in designs if not d.get("skipped")]
    out = summarize(designs)
    (root / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
