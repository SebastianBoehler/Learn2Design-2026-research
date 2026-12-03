"""Recompute leader summaries and show a measured 20-min gate counterexample."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import statistics
import sys

import numpy as np
from scipy import stats

DATA = Path(".journal/day-review-20261011/fused2/data")
OFFICIAL = DATA / "official-round4"
RAW = DATA / "gs1-20261128/raw/galvani-g-gs1g"
NAMES = ["seament", "asuka", "wzyfromhust"]


def load_csv(filename):
    with (OFFICIAL / filename).open(newline="") as stream:
        return list(csv.DictReader(stream))


def raw_hashes():
    manifest = json.loads((OFFICIAL / "manifest.json").read_text())
    result = {}
    for name in ("runs.csv", "checkpoints.csv", "leaderboard.csv", "seeds.csv"):
        digest = hashlib.sha256((OFFICIAL / name).read_bytes()).hexdigest()
        result[name] = dict(sha256=digest, in_manifest=digest in json.dumps(manifest))
    return result


def leaders():
    runs = load_csv("runs.csv")
    checkpoints = load_csv("checkpoints.csv")
    out = {}
    for name in NAMES:
        rows = [r for r in runs if r["participant_id"] == name]
        time = {int(r["elapsed_minutes"]) for r in checkpoints if r["participant_id"] == name}
        loss = [float(r["score_loss"]) for r in rows]
        out[name] = {
            "mean": statistics.mean(loss), "range": [min(loss), max(loss)],
            "sem": statistics.stdev(loss) / np.sqrt(len(loss)),
            "fallbacks": sum(r["used_random_search_fallback"] == "True" for r in rows),
            "checkpoint_means": {
                minute: statistics.mean(float(r["best_feasible_loss"]) for r in checkpoints
                                        if r["participant_id"] == name and
                                        int(r["elapsed_minutes"]) == minute)
                for minute in sorted(time)
            },
            "checkpoint_15_record_counts": [
                int(r["feasible_improvement_records_considered"]) for r in checkpoints
                if r["participant_id"] == name and int(r["elapsed_minutes"]) == 15
            ],
            "eval_count": [int(r["evaluation_count"]) for r in rows],
            "history_count": [int(r["feasibility_observation_count"]) for r in rows],
            "counter_ratio": [int(r["evaluation_count"]) / int(r["feasibility_observation_count"])
                              for r in rows],
        }
    return out


def gs_gate():
    times = (1200, 3600, 7200, 14400)
    per = {}
    for policy in ("ctl", "global40", "anneal40"):
        for i in range(1, 11):
            r = json.loads((RAW / f"{policy}-r4-c{i}/result.json").read_text())
            assert r["status"] == "success" and r["budget"] == 14400.0
            c = r["curve"]
            assert all(a[0] <= b[0] and a[1] >= b[1] for a, b in itertools.pairwise(c))
            assert abs(float(r["best"]) - c[-1][1]) < 1e-8
            item = per.setdefault(policy, {})
            item[f"c{i}"] = dict(
                first_full_s=c[0][0], id=[r["topology_seed"], r["optimizer_seed"]],
                scores={str(t): min((v for s, v in c if s <= t), default=None) for t in times},
            )
    rng = np.random.default_rng(42)
    out = {}
    for policy, cases in per.items():
        firsts = [x["first_full_s"] for x in cases.values()]
        d = {t: [] for t in times}
        for case, r in cases.items():
            ref = per["ctl"][case]
            assert r["id"] == ref["id"]
            for t in times:
                a, b = r["scores"][str(t)], ref["scores"][str(t)]
                if a is not None and b is not None:
                    d[t].append(a-b)
        out[policy] = {"first_full_s_range": [min(firsts), max(firsts)],
                       "score_pairs": {t: len(v) for t, v in d.items()},
                       "case_rows": cases}
        for t, v in d.items():
            if v:
                a = np.array(v)
                boot = rng.choice(a, size=(10000, a.size)).mean(axis=1)
                out[policy][t] = {"mean": float(a.mean()),
                                  "paired_ci": np.quantile(boot, [0.025, 0.975]).tolist(),
                                  "deeper": int(np.sum(a < 0))}
    return out


def small_panel():
    examples = {
        "cap_aware_amended": [-0.005652, 0.0, 0.026846],
        "learned_vs_audition": [-0.035062, 0.002779, 0.005458],
        "identical_slate_diverse_vs_audition": [-0.050788, 0.003183, 0.020877],
    }
    out = {}
    for name, effect in examples.items():
        n = len(effect)
        mean, sem = np.mean(effect), stats.sem(effect)
        out[name] = {"inputs_rounded": effect, "mean": mean, "sd": np.std(effect, ddof=1),
                     "illustrative_t_ci_95": stats.t.interval(.95, n-1, loc=mean, scale=sem)}
    # Sensitivity only, not a measured null or a new decision threshold.
    for sigma in (0.03, 0.074, 0.12):
        n = 3
        cutoff = -0.03
        row = out[f"assumed_paired_sigma_{sigma}"] = {
            "mean_sigma": sigma / np.sqrt(n),
            "t_95_ci_half_width_if_sample_sd_equals_sigma": stats.t.ppf(.975, n-1) * sigma / np.sqrt(n),
        }
        for effect in (0, -0.03, -0.06, -0.10):
            p = stats.norm.cdf((cutoff - effect) / sigma)
            row[f"at_least_2_of_3_exceed_0.03_if_effect_{effect}"] = 3 * p**2 - 2 * p**3
    return out


if __name__ == "__main__":
    print(json.dumps({"official_hashes": raw_hashes(), "leaders": leaders(),
                      "gs1_gate_counterexample": gs_gate(), "small_panel": small_panel()}, indent=2))
