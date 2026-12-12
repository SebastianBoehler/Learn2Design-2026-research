"""Mechanism metrics from lab/valley queries.jsonl(.gz) logs.

Usage (repo root):
  .venv/bin/python -m lab.valley_analysis.logs --out OUT.json RUN_DIR [RUN_DIR ...]

Each RUN_DIR holds result.json and queries.jsonl.gz. Works on the 1-h pilot (b150-b153) and on
the 4-h batches (b154+) once their raw is pulled. Per lane it rebuilds the trial sequence and reports,
by lane-query bin: acceptance (VALLEY) or improvement (Adam), radius quantiles, infeasible share,
running best feasible loss, and allocation facts (halving rank stability, finalist stalls).
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
from pathlib import Path

import numpy as np

BINS = (0, 50, 100, 200, 300, 500, 1000, 2000, 4000, 8000, 16000, 32000, 10 ** 9)


def rows(run):
    path = run / "queries.jsonl.gz"
    opener = gzip.open if path.exists() else open
    path = path if path.exists() else run / "queries.jsonl"
    with opener(path, "rt") as handle:
        for line in handle:
            yield json.loads(line)


def spearman(a, b):
    ra, rb = (np.argsort(np.argsort(v)) for v in (a, b))
    return float(np.corrcoef(ra, rb)[0, 1]) if len(a) > 2 else None


def q(values, p):
    return float(np.quantile(values, p)) if len(values) else None


def analyse(run):
    result = json.loads((run / "result.json").read_text())
    lanes = {}
    timing = dict(evaluator=0., optimizer=0., compilation=0., chart=0.)
    phases = {}
    for r in rows(run):
        if not r["scored"]:
            continue
        lane = lanes.setdefault(r["lane"], dict(n=[], loss=[], sens=[], pen=[], feas=[], acc=[], rho=[],
                                                 radius=[], phase=[], t=[]))
        lane["n"].append(r["lane_queries"]); lane["loss"].append(r["loss"] if r["loss"] is not None else math.inf)
        lane["sens"].append(r["sensitivity"] if r["sensitivity"] is not None else math.inf)
        lane["pen"].append(r["penalty"] if r["penalty"] is not None else math.inf)
        lane["feas"].append(bool(r["feasible"])); lane["acc"].append(r["accepted"])
        lane["rho"].append(r["rho"]); lane["radius"].append(r["radius"]); lane["phase"].append(r["phase"])
        lane["t"].append(r["objective_seconds"])
        phases[r["phase"]] = phases.get(r["phase"], 0) + 1
        timing["evaluator"] += r["evaluator_seconds"]; timing["optimizer"] += r["optimizer_seconds"]
        timing["compilation"] += r["compilation_seconds"]; timing["chart"] += r["chart_seconds"]

    valley = result["optimizer"] == "valley"
    per_bin = []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        acc, imp, infeas, radius, tiny, ab = [], [], [], [], [], []
        flips, pen_inf = [], []
        for lane in lanes.values():
            n = np.asarray(lane["n"]); trial = np.asarray([p == "trial" for p in lane["phase"]])
            loss = np.asarray(lane["loss"])
            m = (n > lo) & (n <= hi) & trial
            if not m.any():
                continue
            prev = np.concatenate([[math.inf], np.minimum.accumulate(np.where(trial, loss, math.inf))[:-1]])
            imp.append(float(np.mean(loss[m] < prev[m])))
            if valley:
                acc.append(float(np.mean([bool(a) for a in np.asarray(lane["acc"], dtype=object)[m]])))
                rad = np.asarray(lane["radius"])[m]
                radius.extend(rad.tolist()); tiny.append(float(np.mean(rad < 1e-6)))
            infeas.append(float(np.mean(~np.asarray(lane["feas"])[m])))
            fz = np.asarray(lane["feas"])[m]
            flips.append(float(np.mean(fz[1:] != fz[:-1])) if len(fz) > 1 else 0.)
            pz = np.asarray(lane["pen"])[m]
            pen_inf.extend(pz[(pz > 0) & np.isfinite(pz)].tolist())
            sens = np.where(np.asarray(lane["feas"]), np.asarray(lane["sens"]), math.inf)
            ab.append(float(np.min(sens[n <= hi])))
        if not imp:
            continue
        ab = [v for v in ab if np.isfinite(v)]
        per_bin.append(dict(lane_queries=[lo, hi], lanes=len(imp),
                            accepted_mean=float(np.mean(acc)) if acc else None,
                            improving_mean=float(np.mean(imp)),
                            infeasible_mean=float(np.mean(infeas)),
                            feasibility_flip_rate=float(np.mean(flips)),
                            penalty_when_infeasible_q50_90=[q(pen_inf, .5), q(pen_inf, .9)],
                            radius_q10_50_90=[q(radius, .1), q(radius, .5), q(radius, .9)] if radius else None,
                            radius_below_1e6_mean=float(np.mean(tiny)) if tiny else None,
                            lane_best_q10_50=[q(ab, .1), q(ab, .5)], lanes_below_0=int(sum(v < 0 for v in ab))))

    # Allocation: rank at each halving vs final best of every lane that was still running then.
    final_best = {k: float(np.min(np.where(np.asarray(v["feas"]), np.asarray(v["sens"]), math.inf)))
                  for k, v in lanes.items()}
    halvings = []
    for event in result["phase_log"]:
        if event["phase"] != "halving" or event.get("stage") == "probe":  # probe lanes have no scored rows
            continue
        rung = event["queries_per_lane"]; members = event["kept"] + event["cut"]
        at = []
        for k in members:
            lane = lanes[k]; n = np.asarray(lane["n"])
            sens = np.where(np.asarray(lane["feas"]), np.asarray(lane["sens"]), math.inf)
            at.append(float(np.min(sens[n <= rung])))
        fin = [final_best[k] for k in members]
        cut_best = min((final_best[k] for k in event["cut"]), default=None)
        kept_final = [final_best[k] for k in event["kept"]]
        k = len(event["kept"])
        halvings.append(dict(rung=rung, kept=k, cut=len(event["cut"]),
                             spearman_kept_rung_vs_final=spearman(np.nan_to_num(at[:k], posinf=99),
                                                                  np.nan_to_num(fin[:k], posinf=99)),
                             kept_final_gain_median=float(np.median(np.asarray(fin[:k]) - np.asarray(at[:k]))),
                             best_cut_lane_at_rung=min(at[len(event["kept"]):], default=None),
                             best_cut_lane_final=cut_best, best_kept_final=min(kept_final)))
    finalists = []
    for e in result["phase_log"]:
        if e["phase"] == "finalists" and e.get("stage") != "probe":
            for k in e["lanes"]:
                lane = lanes[k]; n = np.asarray(lane["n"]); rad = np.asarray(lane["radius"])
                sens = np.where(np.asarray(lane["feas"]), np.asarray(lane["sens"]), math.inf)
                run_best = np.minimum.accumulate(sens)
                last_gain = int(n[np.argmax(run_best == run_best[-1])])
                finalists.append(dict(lane=k, queries=int(n[-1]), best=float(run_best[-1]),
                                      query_of_last_improvement=last_gain,
                                      gain_last_half=float(run_best[len(n) // 2] - run_best[-1]),
                                      radius_final=float(rad[-1]) if valley else None))
    endpoints = result.get("lanes", [])
    return dict(run=str(run), optimizer=result["optimizer"], core=result["core"]["name"],
                status=result["status"], best=result["best"], queries=sum(len(v["n"]) for v in lanes.values()),
                objective_seconds=result["objective_seconds_at_return"], phases=phases,
                timing_seconds=timing, host_share=timing["optimizer"] / max(1e-9, timing["optimizer"] + timing["evaluator"]),
                per_bin=per_bin, halvings=halvings, finalists=finalists,
                lane_endpoint_states={s: sum(e["state"] == s for e in endpoints) for s in {e["state"] for e in endpoints}},
                lanes_feasible_below={str(c): int(sum(v < c for v in final_best.values())) for c in (0, -.5)})


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("runs", nargs="+", type=Path)
    a = p.parse_args(argv)
    out = [analyse(run) for run in a.runs]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1, default=float))
    for r in out:
        print(r["run"].split("raw/")[-1], r["optimizer"], r["core"], round(r["best"] or 9, 3), r["queries"],
              "host", round(r["host_share"], 2))


if __name__ == "__main__":
    main()
