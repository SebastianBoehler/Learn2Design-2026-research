"""PB1 runner (docs/research/2026-11-30-pb1-protocol.md): explore with relaxed power limits, then re-impose them.

A lab `runner` method. The lab job passes the CT1/S2fTX flags (--topology-seed --optimizer-seed --out --budget
--k-steps --commit-rows --eval-equivalent --library ...) plus the PB1 flags below; the job's cwd is the engine's
fused2 tree with differometor-fast on PYTHONPATH.

  explore  fused_runner.py (S2fTX, unchanged) for explore_frac x budget with every power limit (hard, soft, detector)
           scaled by --explore-margin K; start pool: lib-v5 transplants (--sampler library), or an empty library
           with the resonant (PF1/H2H) or uniform zero-shot sampler and --natives natives. Dumps its top 8 designs.
  stages   polish_runner.py (unchanged) at each margin in --stage-margins, stage_frac x budget each; stage 1 starts
           from the explore's top designs, later stages from the previous stage's best. A stage that finds nothing
           feasible at its margin passes its own input on. The last margin must be 1.0 (official limits).

result.json (fused_runner schema): best / best_bounded / curve count only evaluations feasible at the OFFICIAL limits
(explore if K == 1, stages at margin 1.0) on one objective clock (stage i starts at explore_s + i * stage_s); `pb1`
holds every phase's result, the relaxed best and its design. Each phase runs in its own process because the
thresholds are traced into the kernel.
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

THRESHOLDS = ("HARD_SIDE_POWER_THRESHOLD", "SOFT_SIDE_POWER_THRESHOLD", "DETECTOR_POWER_THRESHOLD")


def parse(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--topology-seed", type=int, required=True)
    ap.add_argument("--optimizer-seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--budget", type=float, required=True)
    ap.add_argument("--k-steps", type=int, default=32)
    ap.add_argument("--commit-rows", type=int, default=4)
    ap.add_argument("--eval-equivalent", action="store_true")
    ap.add_argument("--library", default="assets/lib-v5.json")
    ap.add_argument("--arm", default="")
    ap.add_argument("--explore-margin", type=float, default=1.0)
    ap.add_argument("--sampler", default="library", choices=["library", "resonant", "uniform"])
    ap.add_argument("--natives", type=int, default=200)
    ap.add_argument("--explore-frac", type=float, default=0.5833)
    ap.add_argument("--stage-margins", default="1_1_1")
    ap.add_argument("--stage-frac", type=float, default=0.0833)
    a = ap.parse_args(argv)
    a.margins = [float(m) for m in a.stage_margins.replace("_", ",").replace(":", ",").split(",")]  # '_': --export splits ','; submit.sh refuses ':' 
    if not a.margins or a.margins[-1] != 1.0:
        ap.error("--stage-margins must end at 1.0")
    if not all(0 < m <= 100 for m in [a.explore_margin, *a.margins]):
        ap.error("margins must be in (0, 100]")
    if a.explore_frac + len(a.margins) * a.stage_frac > 0.95:
        ap.error("explore + stages must leave start-up room inside the budget")
    return a


def explore_cmd(a, out):
    lib = a.library if a.sampler == "library" else "assets/lib-empty.json"
    cmd = [sys.executable, os.path.join(fused2_dir(), "fused_runner.py"), "--topology-seed", str(a.topology_seed), "--optimizer-seed",
           str(a.optimizer_seed), "--out", str(out), "--budget", str(round(a.explore_frac * a.budget)),
           "--k-steps", str(a.k_steps), "--commit-rows", str(a.commit_rows), "--library", lib, "--dump-top", "8"]
    if a.eval_equivalent:
        cmd.append("--eval-equivalent")
    if a.explore_margin != 1.0:
        cmd += ["--power-margin", repr(a.explore_margin)]
    if a.sampler != "library":
        cmd += ["--start-sampler", a.sampler, "--natives", str(a.natives)]
    return cmd


def fused2_dir():
    return os.path.dirname(importlib.util.find_spec("fused_runner").origin)


def stage_cmd(a, margin, designs, out):
    return [sys.executable, os.path.abspath(__file__), "--child-margin", repr(margin), "--", "--topology-seed",
            str(a.topology_seed), "--optimizer-seed", str(a.optimizer_seed), "--designs", str(designs), "--budget",
            str(round(a.stage_frac * a.budget)), "--out", str(out), "--k-steps", str(a.k_steps)]


def child(argv):
    """Stage process: scale dfbench's thresholds, then run polish_runner unchanged."""
    margin = float(argv[argv.index("--child-margin") + 1])
    rest = argv[argv.index("--") + 1:]
    import dfbench.problems.base_problem as bp
    for name in THRESHOLDS:
        setattr(bp, name, getattr(bp, name) * margin)
    import polish_runner
    orig = polish_runner.finish

    def finish(res, *args, **kw):
        res["power_margin"] = dict(factor=margin, **{n: getattr(bp, n) for n in THRESHOLDS})
        return orig(res, *args, **kw)

    polish_runner.finish = finish
    sys.argv = ["polish_runner.py", *rest]
    polish_runner.main()


def designs_rows(result_dir, topology_seed):
    """Explore's top designs (top_designs.json) or a phase's best, as polish_runner JSONL rows."""
    rows = []
    top = Path(result_dir) / "top_designs.json"
    if top.exists():
        rows = [dict(topology_seed=topology_seed, best=d["loss"], best_bounded=d["x"])
                for d in json.loads(top.read_text()).get("designs", [])]
    if not rows:
        r = read(result_dir)
        if r.get("best_bounded"):
            rows = [dict(topology_seed=topology_seed, best=r.get("best"), best_bounded=r["best_bounded"])]
    return rows


def read(d):
    p = Path(d) / "result.json"
    try:
        return json.loads(p.read_text()) if p.exists() else {}
    except ValueError:
        return {}


def run_phase(cmd, log, cwd=None):
    t = time.monotonic()
    with open(log, "w") as fh:
        rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=cwd)
    return rc, time.monotonic() - t


def combine(a, phases, out):
    """Official best and curve over the official-limit phases, on the run's objective clock."""
    best, curve, src = None, [], None
    for ph in phases:
        if ph["margin"] != 1.0 or ph["status"] != "success":
            continue
        for t, v in ph["curve"]:
            if best is None or v < best:
                best, src = v, ph["name"]
                curve.append([ph["offset"] + float(t), v])
    return best, (read(out / src).get("best_bounded") if src else None), curve, src


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--child-margin" in argv:
        return child(argv)
    a = parse(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / "result.json").exists():
        sys.exit("result.json exists; refusing to overwrite")
    res = dict(schema="learn2design.ferranti-result.v1", task=out.name, topology_seed=a.topology_seed,
               optimizer_seed=a.optimizer_seed, budget=a.budget, optimizer="pb1", job_id=os.environ.get("SLURM_JOB_ID"),
               cluster=os.environ.get("SLURM_CLUSTER_NAME"),
               fused2=fused2_dir())
    phases, explore_s, stage_s = [], round(a.explore_frac * a.budget), round(a.stage_frac * a.budget)
    rc, wall = run_phase(explore_cmd(a, out / "explore"), out / "explore.log", cwd=fused2_dir())
    r = read(out / "explore")
    phases.append(dict(name="explore", margin=a.explore_margin, rc=rc, wall=wall, offset=0.0, status=r.get("status"),
                       best=r.get("best"), curve=r.get("curve") or [], evals=r.get("evaluations_total")))
    rows, src = designs_rows(out / "explore", a.topology_seed), "explore"
    for i, m in enumerate(a.margins):
        name = f"stage{i}-m{m:g}"
        if not rows:
            phases.append(dict(name=name, margin=m, rc=None, status="skipped", best=None, curve=[], offset=None))
            continue
        dpath = out / f"{name}-in.jsonl"
        dpath.write_text("".join(json.dumps(x) + "\n" for x in rows))
        rc, wall = run_phase(stage_cmd(a, m, dpath, out / name), out / f"{name}.log", cwd=fused2_dir())
        s = read(out / name)
        phases.append(dict(name=name, margin=m, rc=rc, wall=wall, offset=float(explore_s + i * stage_s),
                           status=s.get("status"), best=s.get("best"), start_best=s.get("start_best"),
                           curve=s.get("curve") or [], evals=s.get("evaluations_total"), input=src))
        if s.get("best_bounded"):
            rows, src = [dict(topology_seed=a.topology_seed, best=s["best"], best_bounded=s["best_bounded"])], name
    best, bx, curve, from_phase = combine(a, phases, out)
    relaxed = read(out / "explore")
    res.update(status="success" if best is not None else "failed", best=best, best_bounded=bx, curve=curve,
               eval_count=sum(int(p.get("evals") or 0) for p in phases),
               evaluations_total=sum(int(p.get("evals") or 0) for p in phases),
               pb1=dict(arm=a.arm, explore_margin=a.explore_margin, sampler=a.sampler, natives=a.natives,
                        explore_s=explore_s, stage_s=stage_s, margins=a.margins, best_from=from_phase,
                        relaxed_best=relaxed.get("best"), relaxed_best_bounded=relaxed.get("best_bounded"),
                        phases=[{k: v for k, v in p.items() if k != "curve"} for p in phases]))
    if best is None:
        res["error"] = "no phase at official limits returned a feasible design"
    with open(out / "result.json", "x") as fh:
        json.dump(res, fh)
    print(json.dumps({k: res[k] for k in ("status", "best", "evaluations_total")}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
