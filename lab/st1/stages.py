"""ST1 arm R->P: re-impose the power limit in stages, polishing to feasibility at each margin.

    python lab/st1/stages.py --from R_RESULT.json --margins 1.6,1.3,1.1,1.0 --stage-budget 720 --out DIR \
        -- <polish_runner flags without --designs/--budget/--out>

Stage i runs lab/st1/runner.py --margin m_i (scope all) in its own process (thresholds are traced into the kernel),
starting from the previous stage's best design. If a stage finds nothing feasible at its margin, the next stage starts
from the last stage that did (its design is then infeasible at the new margin; the penalty gradient pulls it back).
DIR/result.json is the last stage's result (best = best officially feasible loss when the last margin is 1.0) plus a
`stages` list (margin, status, best, start_best, wall); DIR/stage<i>-m<m>/ hold every stage's own result.json.
"""
import argparse, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cut = argv.index("--") if "--" in argv else len(argv)
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", required=True)
    ap.add_argument("--margins", required=True)
    ap.add_argument("--stage-budget", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv[:cut])
    extra = argv[cut + 1:]
    margins = [float(m) for m in a.margins.split(",")]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / "result.json").exists():
        sys.exit("result.json exists; refusing to overwrite")
    src, stages, last = Path(a.src), [], None
    if not json.loads(src.read_text()).get("best_bounded"):
        sys.exit(f"{src}: no best_bounded; R->P not started")
    for i, m in enumerate(margins):
        sdir = out / f"stage{i}-m{m:g}"
        cmd = [sys.executable, str(HERE / "runner.py"), "--margin", str(m), "--scope", "all", "--designs-from", str(src),
               "--", "--budget", str(a.stage_budget), "--out", str(sdir), *extra]
        t = time.monotonic()
        with open(out / f"stage{i}.log", "w") as fh:
            rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT)
        res = json.loads((sdir / "result.json").read_text()) if (sdir / "result.json").exists() else {}
        stages.append(dict(margin=m, rc=rc, status=res.get("status"), best=res.get("best"),
                           start_best=res.get("start_best"), wall=time.monotonic() - t, source=str(src)))
        if res.get("best_bounded"):
            src, last = sdir / "result.json", res
        print(json.dumps(stages[-1]), flush=True)
    final = dict(last or {}) if stages and stages[-1]["status"] == "success" else dict(
        status="failed", best=None, error="last stage found nothing feasible at its margin")
    final.update(task=out.name, optimizer="st1-stages", stages=stages, margins=margins, stage_budget=a.stage_budget,
                 r_source=a.src)
    with open(out / "result.json", "x") as fh:
        json.dump(final, fh)
    return 0 if final.get("status") == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
