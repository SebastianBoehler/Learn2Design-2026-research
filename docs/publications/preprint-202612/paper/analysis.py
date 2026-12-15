"""Numbers for the December 2026 preprint, read from frozen run receipts.

This script writes the quasi-Newton comparisons in numbers.json.
Run from the repository root:  .venv/bin/python docs/publications/preprint-202612/paper/analysis.py

A run counts only if its result.json reports status "success" on a GPU (devices == ["cuda:0"]).
Reruns of runs that fell back to CPU are merged per case: the first valid result in the listed order wins.
"""
import csv
import glob
import json
import math
import os
import statistics as st

from paper_macros import tex_number, write_macros

RAW = ".journal/day-review-20261011/fused2/data/lab/raw"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers.json")

# Arm name -> batches in merge order. All Round 4 arms: Ferranti H100, official case seeds, 14,400 s.
ARMS = {
    "uniform-768-trim": ["b177-i075-r4-fer"],
    "uniform-768-branch": ["b211-i075-r4-fer"],
    "uniform-192-trim": ["b213-i075-r4-fer", "b219-i075-r4-fer"],
    "uniform-192-branch": ["b212-i075-r4-fer", "b215-i075-r4-fer"],
    "uniform-192-branch-repeat": ["b216-i075-r4-fer"],
    "uniform-192-halving": ["b173-i075-r4-fer"],
    "uniform-96-branch": ["b217-i075-r4-fer"],
    "boundary-768-trim": ["b204-i075-r4-fer"],
    "program-768-trim": ["b210-i075-r4-fer", "b214-i075-r4-fer"],
    "donor-48-halving": ["b158-i075-r4-fer"],
    "donor-192-halving": ["b163-i075-r4-fer"],
    "donor-192-halving-repeat": ["b169-i075-r4-fer"],
    "donor-192-branch": ["b218-i075-r4-fer"],
    # Harvest set 2 (h7): 52 unseen generated layouts, Galvani A100, optimizer seed 1.
    "h7-uniform-192-halving": ["b178-i075-harvest2"],
    "h7-donor-48-halving": ["b167-i075-harvest2"],
}
R4 = [f"r4-c{i}" for i in range(1, 11)]
PRIMARY = [f"r4-c{i}" for i in range(3, 11)]  # separate from c1/c2, but exposed to earlier tuning
DEVELOPMENT = ["r4-c1", "r4-c2"]  # donor-free start ideas were developed on these

# (label, arm a, arm b, case set): difference is a - b; negative means a is deeper.
CONTRASTS = [
    ("branch_vs_trim_192", "uniform-192-branch", "uniform-192-trim", "primary"),
    ("trim_192_vs_768", "uniform-192-trim", "uniform-768-trim", "primary"),
    ("branch_192_vs_trim_768", "uniform-192-branch", "uniform-768-trim", "primary"),
    ("branch_vs_trim_768", "uniform-768-branch", "uniform-768-trim", "primary"),
    ("branch_96_vs_192", "uniform-96-branch", "uniform-192-branch", "primary"),
    ("branch_192_repeat", "uniform-192-branch-repeat", "uniform-192-branch", "all"),
    ("branch_vs_halving_192", "uniform-192-branch", "uniform-192-halving", "primary"),
    ("trim_vs_halving_192", "uniform-192-trim", "uniform-192-halving", "primary"),
    ("donor_vs_uniform_192_halving", "donor-192-halving", "uniform-192-halving", "primary"),
    ("branch_vs_trim_192_no_c10", "uniform-192-branch", "uniform-192-trim", "no_c10"),
    ("branch_repeat_vs_trim_192_no_c10", "uniform-192-branch-repeat", "uniform-192-trim", "no_c10"),
    ("branch_repeat_vs_trim_192", "uniform-192-branch-repeat", "uniform-192-trim", "primary"),
    ("boundary_vs_uniform_768", "boundary-768-trim", "uniform-768-trim", "primary"),
    ("program_vs_uniform_768", "program-768-trim", "uniform-768-trim", "primary"),
    ("donor_192_repeat", "donor-192-halving-repeat", "donor-192-halving", "primary"),
    ("donor_192_vs_trim_768", "donor-192-halving", "uniform-768-trim", "primary"),
    ("library_branch_vs_random_branch", "donor-192-branch", "uniform-192-branch", "primary"),
    ("library_branch_vs_halving", "donor-192-branch", "donor-192-halving", "primary"),
    ("donor_branch_vs_donor_halving", "donor-192-branch", "donor-192-halving", "all"),
    ("donor_vs_branch_192", "donor-192-halving", "uniform-192-branch", "primary"),
    ("h7_donor_vs_uniform", "h7-donor-48-halving", "h7-uniform-192-halving", "h7"),
]


def valid(r):
    return r.get("status") == "success" and r.get("devices") == ["cuda:0"] and r.get("best") is not None


def case_of(key):
    """r4-c3-s1771295559 -> r4-c3; h7-c12-s1 -> h7-c12."""
    return "-".join(key.split("-")[:2])


def load_arm(batches):
    runs, excluded = {}, []
    for b in batches:
        for path in sorted(glob.glob(f"{RAW}/{b}/*/result.json")):
            key = path.split("/")[-2]
            case = case_of(key)
            r = json.load(open(path))
            if not valid(r):
                excluded.append(dict(batch=b, case=case, devices=r.get("devices"), status=r.get("status")))
                continue
            if case not in runs:
                runs[case] = dict(batch=b, key=key, r=r)
    return runs, excluded


def paired(a, b, cases):
    pairs = [(c, a[c]["r"]["best"], b[c]["r"]["best"]) for c in cases if c in a and c in b]
    d = [x - y for _, x, y in pairs]
    out = dict(n=len(d), cases=[c for c, _, _ in pairs], diffs=[round(x, 4) for x in d])
    if len(d) >= 2:
        out.update(mean=st.mean(d), se=st.stdev(d) / math.sqrt(len(d)), sd=st.stdev(d),
                   a_deeper=sum(x < 0 for x in d), mean_a=st.mean(x for _, x, _ in pairs),
                   mean_b=st.mean(y for _, _, y in pairs))
    return out


def arm_summary(runs, common):
    out = {}
    for name, cases in (("primary", PRIMARY), ("all", R4), ("common", common)):
        v = [runs[c]["r"]["best"] for c in cases if c in runs]
        out[name] = dict(n=len(v), mean=st.mean(v) if v else None,
                         se=st.stdev(v) / math.sqrt(len(v)) if len(v) > 1 else None)
    return out


def run_record(x):
    r = x["r"]
    cut = next((p["t"] for p in r["phase_log"] if p["phase"] == "halving"), None)
    rounds = sum(p["phase"] == "branch" for p in r["phase_log"])
    best_lane = min(r["lanes"], key=lambda l: l["best_loss"] if l["best_loss"] is not None else math.inf)
    fams = [p["families"] for p in r["phase_log"] if p["phase"] == "branch"]
    copies = [len(p.get("copies") or []) for p in r["phase_log"] if p["phase"] == "branch"]
    return dict(batch=x["batch"], key=x["key"], best=r["best"], evaluations=r["evaluations_total"],
                evals_per_second=r["evals_per_second"], setup_seconds=r["setup_seconds"],
                objective_seconds=r["objective_seconds_at_return"], timing=r["timing"],
                first_cut_seconds=cut, branch_rounds=rounds, branch_copies=copies, final_families=fams[-1] if fams else None,
                best_lane_is_copy=best_lane.get("family") is not None, lanes=r["config"].get("lanes"),
                starts=r["library"].get("kind") if isinstance(r["library"], dict) else None,
                allocation=r["config"].get("allocation"), optimizer_seed=r["optimizer_seed"],
                topology_seed=r["topology_seed"], sources_sha256=r["sources_sha256"],
                core=dict((k, r["core"].get(k)) for k in ("package", "dfbench_version", "jax_version")))


BUDGET = 14400  # seconds on the scored clock
CHECKPOINTS = (900, 1800, 3600, 7200, BUDGET)
TIME_ARMS = ("uniform-768-trim", "uniform-192-trim", "uniform-192-branch", "donor-192-halving")


def checkpoints(arms, runs):
    """Mean best-so-far feasible loss over the primary cases that every TIME_ARMS arm has, at fixed times."""
    cases = [c for c in PRIMARY if all(c in arms[a] for a in TIME_ARMS)]
    out = dict(cases=cases)
    for a in TIME_ARMS:
        vals = {}
        for t in CHECKPOINTS:
            v = []
            for c in cases:
                best = [y for x, y in arms[a][c]["r"]["curve"] if x <= t]
                v.append(min(best) if best else None)
            vals[str(t)] = st.mean(v) if None not in v else None
        out[a] = vals
    return out


def post_cut(arms, runs):
    """Late drop of 768-lane trimming: loss aligned on time since each run's cut, and how much 192-lane trimming
    still gained on the same layout after the same time since its own cut (a proxy for a longer clock)."""
    big, small = "uniform-768-trim", "uniform-192-trim"
    cases = [c for c in PRIMARY if c in arms[big] and c in arms[small]]
    best = lambda a, c, t: min([y for x, y in arms[a][c]["r"]["curve"] if x <= t] or [float("nan")])
    cut = lambda a, c: runs[a][c]["first_cut_seconds"]
    left = {c: BUDGET - cut(big, c) for c in cases}
    gain = [best(small, c, BUDGET) - best(small, c, cut(small, c) + left[c]) for c in cases]
    last10 = [best(big, c, BUDGET) - best(big, c, BUDGET - 600) for c in cases]
    return dict(cases=cases, left_min=min(left.values()), left_max=max(left.values()),
                big_30=st.mean(best(big, c, cut(big, c) + 1800) for c in cases),
                small_30=st.mean(best(small, c, cut(small, c) + 1800) for c in cases),
                proxy_gain=st.mean(gain), last10=last10, still_falling=sum(d < -0.02 for d in last10))


TABLE = [  # (arm, starts, lanes, allocation); None starts a new row group
    ("donor-48-halving", "library", 48, "halving"), ("donor-192-halving", "library", 192, "halving"),
    ("donor-192-halving-repeat", "library (repeat)", 192, "halving"),
    ("donor-192-branch", "library", 192, "branching"), None,
    ("uniform-96-branch", "random", 96, "branching"),
    ("uniform-192-halving", "random", 192, "halving"), ("uniform-192-trim", "random", 192, "trimming"),
    ("uniform-192-branch", "random", 192, "branching"),
    ("uniform-192-branch-repeat", "random (repeat)", 192, "branching"), None,
    ("uniform-768-trim", "random", 768, "trimming"), ("uniform-768-branch", "random", 768, "branching"),
]  # boundary-first and agent-program starts use 96 rejects per target from an earlier run: not in the table
REFERENCE_ARM = "uniform-192-branch"  # Table 1 difference column: arm minus this arm, paired over the common layouts


def write_table(out, path):
    rows, common = [], out["case_sets"]["common"]
    for row in TABLE:
        if row is None:
            if rows and rows[-1] != "\\midrule":
                rows.append("\\midrule")
            continue
        arm, starts, lanes, alloc = row
        p = out["summaries"][arm]["common"]
        if arm == REFERENCE_ARM:
            diff = "reference"
        else:
            d = paired(out["_arms"][arm], out["_arms"][REFERENCE_ARM], common)
            diff = f"{tex_number(d['mean'], True)} $\\pm$ {d['se']:.3f}"
        dag = "$^\\dagger$" if any((arm, c) in out["_ref_bad"] for c in common) else ""
        rows.append(f"{starts}{dag} & {lanes} & {alloc} & {tex_number(p['mean'])} & {diff} \\\\")
    if rows and rows[-1] == "\\midrule":
        rows.pop()
    head = ["% Generated by analysis.py; mean best feasible loss at 4 h (valid runs).", "\\begin{tabular}{lrlrr}",
            "\\toprule", "Starts & Lanes & Allocation & Mean loss & vs. random branching, 192\\\\", "\\midrule"]
    open(path, "w").write("\n".join(head + rows + ["\\bottomrule", "\\end{tabular}"]) + "\n")


def verify_pairs(arms, reported):
    with open(os.path.join(RAW, "../../official-round4/seeds.csv")) as f:
        seeds = {f"r4-c{r['run_number']}": (int(r["topology_seed"]), int(r["optimizer_seed"]))
                 for r in csv.DictReader(f)}
    for case in R4:
        for arm in reported:
            r = arms[arm][case]["r"]
            if (r["topology_seed"], r["optimizer_seed"]) != seeds[case]:
                raise ValueError(f"{case} {arm}: seeds differ from the official pair")
            if r["budget"] != BUDGET or r["config"]["nfreq"] != 50 or r["core"]["difo_version"] != "0.1.0":
                raise ValueError(f"{case} {arm}: clock, frequency grid or solver differs")
        for group in (("uniform-192-trim", "uniform-192-branch", "uniform-192-branch-repeat"),
                      ("donor-192-halving", "donor-192-branch")):
            if len({arms[a][case]["r"]["initial_y_sha256"] for a in group}) != 1:
                raise ValueError(f"{case}: starting coordinates differ for {group}")
        baseline = arms["uniform-192-branch"][case]["r"]
        for arm, field, value in (("uniform-96-branch", "lanes", 96), ("donor-192-branch", "starts", "donors")):
            r = arms[arm][case]["r"]
            expected = {**baseline["config"], "out": r["config"]["out"], field: value}
            if r["config"] != expected or r["sources_sha256"] != baseline["sources_sha256"]:
                raise ValueError(f"{case}: unmatched settings or source for {arm}")


def main():
    arms, excluded, records = {}, {}, {}
    for name, batches in ARMS.items():
        arms[name], excluded[name] = load_arm(batches)
        records[name] = {c: run_record(x) for c, x in sorted(arms[name].items())}
    h7 = sorted(set(arms["h7-donor-48-halving"]) & set(arms["h7-uniform-192-halving"]))
    reported = [row[0] for row in TABLE if row]
    verify_pairs(arms, reported)
    common = PRIMARY
    sets = dict(primary=PRIMARY, all=R4, h7=h7, development=DEVELOPMENT, common=common,
                no_c10=[c for c in PRIMARY if c != "r4-c10"])  # sensitivity: c10 carries a large share of the gain
    contrasts = {lab: dict(a=a, b=b, case_set=cs, **paired(arms[a], arms[b], sets[cs]))
                 for lab, a, b, cs in CONTRASTS}
    contrasts["branch_vs_trim_192_development"] = dict(
        a="uniform-192-branch", b="uniform-192-trim", case_set="development",
        **paired(arms["uniform-192-branch"], arms["uniform-192-trim"], DEVELOPMENT))
    # Sensitivity: drop layouts where either arm's best design is infeasible on the reference evaluator
    # (rescore-best.json from rescore_best.py).
    rp = os.path.join(os.path.dirname(OUT), "rescore-best.json")
    with open(rp) as f:
        ref = json.load(f)
    table = []
    for arm in reported:
        for case in R4:
            run = records[arm][case]
            key = f"{run['batch']}/{run['key']}"
            v = ref[key]
            if (arm, case, run["best"]) != (v["arm"], v["case"], v["saved"]):
                raise ValueError(f"{key}: stale reference score, rerun rescore_best.py")
            if case in common:
                table.append(v)
    ref_bad = {(v["arm"], v["case"]) for v in table if not v["feasible"]}
    for lab, a, b in (("trim_192_vs_768_ref", "uniform-192-trim", "uniform-768-trim"),
                      ("branch_192_vs_trim_768_ref", "uniform-192-branch", "uniform-768-trim"),
                      ("donor_vs_uniform_192_halving_ref", "donor-192-halving", "uniform-192-halving"),
                      ("donor_192_vs_trim_768_ref", "donor-192-halving", "uniform-768-trim")):
        cs = [c for c in PRIMARY if (a, c) not in ref_bad and (b, c) not in ref_bad]
        contrasts[lab] = dict(a=a, b=b, case_set=cs, **paired(arms[a], arms[b], cs))
    missing = {n: [c for c in R4 if c not in arms[n]] for n in ARMS if not n.startswith("h7")}
    out = dict(
        generated_by="docs/publications/preprint-202612/paper/analysis.py",
        rule="valid = status success and devices == ['cuda:0']; reruns merged per case in ARMS order",
        arms=ARMS, case_sets=sets, reported_arms=reported,
        summaries={n: arm_summary(arms[n], common) for n in ARMS if not n.startswith("h7")},
        contrasts=contrasts, excluded=excluded, missing_cases={k: v for k, v in missing.items() if v},
        runs=records, checkpoints=checkpoints(arms, records), post_cut=post_cut(arms, records))
    out["rescore"] = dict(n=len(ref), max_abs_diff=max(abs(v["saved"] - v["reference"]) for v in ref.values()),
                          infeasible=sorted(k for k, v in ref.items() if not v["feasible"]),
                          max_penalty=max(v["penalty"] for v in ref.values()))
    out["rescore_table"] = dict(n=len(table), feasible=sum(v["feasible"] for v in table),
                                max_abs_diff=max(abs(v["saved"] - v["reference"]) for v in table),
                                max_penalty=max(v["penalty"] for v in table),
                                bad_arms=sorted({v["arm"] for v in table if not v["feasible"]}))
    json.dump(out, open(OUT, "w"), indent=1, default=float)
    write_macros(out, os.path.join(os.path.dirname(OUT), "numbers.tex"))
    out["_arms"] = arms
    out["_ref_bad"] = ref_bad
    write_table(out, os.path.join(os.path.dirname(OUT), "table-arms.tex"))
    for lab, c in contrasts.items():
        if c.get("n", 0) >= 2:
            print(f"{lab:32s} n={c['n']:2d}  {c['mean']:+.3f} ± {c['se']:.3f}  a deeper {c['a_deeper']}/{c['n']}"
                  f"  (means {c['mean_a']:+.3f} vs {c['mean_b']:+.3f})")
        else:
            print(f"{lab:32s} n={c.get('n', 0)}  no data")
    for n, s in out["summaries"].items():
        p, a = s["primary"], s["all"]
        print(f"{n:28s} c3-c10 n={p['n']} {p['mean'] if p['mean'] is None else round(p['mean'], 3)}   "
              f"c1-c10 n={a['n']} {a['mean'] if a['mean'] is None else round(a['mean'], 3)}")
    print("excluded:", {k: [(e["batch"][:4], e["case"]) for e in v] for k, v in excluded.items() if v})


if __name__ == "__main__":
    main()
