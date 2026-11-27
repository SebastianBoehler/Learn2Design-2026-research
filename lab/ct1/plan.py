"""CT1 plan, fixed before launch: the relative margin from the calibration corpus, the Galvani run queue, and the
decision-equivalence rule.

A CT1 arm runs S2fTX's code path unchanged until its first commit check. When the matched ctl run's own log at 0.33
shows that the arm's rule would also fire there, the arm commits the same rows at the same point of the same
trajectory, so its outcome on that case IS ctl's outcome. Those (arm, case) pairs take ctl's curve; all others run.
Arms `never` and `global` diverge from step one. On Galvani the ctl runs come first in the queue, and the lane chain
(galvani/next.sh -> equiv.py) applies `same_at_033` to them before launching a thr03/thr05/rel run.

    python plan.py   -> data/ct1-20261127/plan.json (margin; preview of the rule on the Leonardo H2H ctl logs),
                        galvani-tasks.txt (queue order: ctl, global, never, then thr03, rel, thr05 as `cond`)
"""
import glob, json, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from policy import lead_from_log  # noqa: E402

F2 = HERE.parents[1] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/ct1-20261127"
H2H = F2 / "data/h2h-20261105/raw"
CALIB = "data/init1-20261030/e4-controls/**/result.json"
BUDGET = 14400
COMMON = f"--k-steps 32 --commit-rows 4 --eval-equivalent --budget {BUDGET} --library assets/lib-v4.json"
FLAGS = {
    "ctl": "--policy ctl",
    "global": "--policy global --global-frac 0.40 --threshold -0.3 --steered frozen/steered-r14.py",
    "never": "--policy never",
    "thr03": "--policy thr --threshold -0.3",
    "rel": "--policy rel --margin {margin}",
    "thr05": "--policy thr --threshold -0.5",
}
COND = ("thr03", "rel", "thr05")
# R4 c2 hangs in native code before warmup on Galvani (smokes 3172473 with 8 CPUs, 3172674 with 16 CPUs; on Leonardo it
# hung with 2 CPUs in Q4), so the Galvani screen runs the other nine cases.
GALVANI_EXCLUDE = ("2",)


def first_check(r):
    """(best merit, merits) of the 'commit check prog 0.330' line of an S2fTX/CT1 phase log; (None, None) if absent."""
    line = next((l for l in r.get("phase_log", []) if l.startswith("commit check prog 0.33")), None)
    if line is None:
        return None, None
    m = re.search(r"best \[(.*)\]", line)
    merits = [float(x) for x in m.group(1).split(",")] if m else []
    return (merits[0] if merits else None), merits


def same_at_033(arm, r, margin):
    """True when `arm` would commit at the 0.33 check of ctl run r exactly as ctl did."""
    if r.get("status") != "success":
        return False
    b0, merits = first_check(r)
    if not merits:
        return False
    if arm == "thr03":
        return b0 < -0.3
    if arm == "thr05":
        return b0 < -0.5
    if arm == "rel":
        return lead_from_log(merits) >= margin
    return False


def calibrate_margin():
    r4 = {int(l.split()[1]) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()}
    leads = []
    for f in sorted(glob.glob(str(F2 / CALIB), recursive=True)):
        r = json.loads(Path(f).read_text())
        if r["topology_seed"] in r4 or r.get("budget", 0) < 14000 or "lib-v4" not in r["library"]["path"]:
            continue
        _, merits = first_check(r)
        if merits:
            leads.append(lead_from_log(merits))
    return round(statistics.median(leads), 3), sorted(leads)


def main():
    margin, leads = calibrate_margin()
    cases = [l.split() for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
    preview = {}
    for arm in COND:
        preview[arm] = [f"r4-c{c}" for c, _, _ in cases
                        if not same_at_033(arm, json.loads((H2H / f"ctl-r4-c{c}/result.json").read_text()), margin)]
    run_cases = [(c, t, o) for c, t, o in cases if c not in GALVANI_EXCLUDE]
    lines = [f"{arm}-r4-c{c} {t} {o} {'cond' if arm in COND else 'run'} {COMMON} {FLAGS[arm].format(margin=margin)}"
             for arm in FLAGS for c, t, o in run_cases]
    DATA.mkdir(parents=True, exist_ok=True)
    plan = dict(cases=[f"r4-c{c}" for c, _, _ in run_cases], excluded=[f"r4-c{c}" for c in GALVANI_EXCLUDE], margin=margin, calibration=CALIB, calibration_leads=leads,
                leonardo_h2h_preview_runs=preview, queue_order=list(FLAGS), cond_arms=list(COND))
    (DATA / "plan.json").write_text(json.dumps(plan, indent=1))
    (DATA / "galvani-tasks.txt").write_text("\n".join(lines) + "\n")
    print(f"margin {margin} from {len(leads)} calibration runs; {len(lines)} queued lines")
    for arm, runs in preview.items():
        print(f"  preview on Leonardo H2H ctl: {arm} runs {runs}")


if __name__ == "__main__":
    main()
