"""Recorder on/off smoke: the same S2fTX run (fused2/fused_runner.py) twice, eval-budgeted so it is deterministic, once
plain and once with lab/atlas/recorder.py installed. Compares best, endpoint and the whole best-so-far curve's losses
bit for bit (times are wall-clock and differ), and reports the recorder's cost and bytes.

    .venv/bin/python -m lab.atlas.smoke OUTDIR [--topology-seed T] [--max-evals N] [--dff PATH_TO_differometor_fast_SRC]
On the cluster the venv has differometor_fast; locally pass --dff pointing at a dir that imports as differometor_fast.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
# Both arms run through the same driver: a short audition (S2fTX's rungs are "overridable for short tests") so an
# eval budget reaches the fused loop; only the "on" arm installs the recorder.
DRIVER = ("import sys; sys.path[:0]=[{f2!r},{root!r}]; import s2ft_base; s2ft_base.AUDITION_RUNGS={rungs!r}; "
          "from lab.atlas import recorder; {install}"
          "import fused_runner; sys.argv=['fused_runner.py']+{argv!r}; fused_runner.main()")


def run(out, argv, record, env, py, rungs=((32, 4),), every=4):
    a = list(argv) + ["--out", str(out)]
    inst = f"recorder.install({str(out)!r}, every={every}); " if record else ""
    cmd = [py, "-c", DRIVER.format(f2=str(F2), root=str(ROOT), rungs=tuple(rungs), install=inst, argv=a)]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=F2, env=env, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"run failed ({'on' if record else 'off'}): {p.stderr[-2000:]}")
    return json.loads((Path(out) / "result.json").read_text()), time.time() - t0


def compare(a, b):
    ca, cb = [c[1] for c in a["curve"]], [c[1] for c in b["curve"]]
    return dict(best_equal=a["best"] == b["best"], best=[a["best"], b["best"]],
                endpoint_equal=a["best_bounded"] == b["best_bounded"], curve_losses_equal=ca == cb,
                curve_points=[len(ca), len(cb)], evals=[a["evaluations_total"], b["evaluations_total"]],
                log_calls=[a["log_call_count"], b["log_call_count"]])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--topology-seed", type=int, default=650941223)
    ap.add_argument("--optimizer-seed", type=int, default=1)
    ap.add_argument("--max-evals", type=int, default=6000)
    ap.add_argument("--dff", help="dir on PYTHONPATH that provides differometor_fast")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--extra", default="--commit-start 0.1", help="extra fused_runner flags")
    ap.add_argument("--repeat-off", action="store_true", help="also a second plain arm (determinism of the harness)")
    a = ap.parse_args(argv)
    env = dict(os.environ)
    if a.dff:
        env["PYTHONPATH"] = os.pathsep.join([a.dff, env.get("PYTHONPATH", "")])
    base = ["--topology-seed", str(a.topology_seed), "--optimizer-seed", str(a.optimizer_seed), "--budget", "1000000",
            "--max-evals", str(a.max_evals), "--k-steps", "32", "--commit-rows", "4"] + a.extra.split()
    out = Path(a.outdir)
    arms = [("off", False), ("on", True)] + ([("off2", False)] if a.repeat_off else [])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(len(arms)) as ex:
        got = list(ex.map(lambda t: run(out / t[0], base, t[1], env, a.python), arms))
    res = {t: dict(wall=w, result=r) for (t, _), (r, w) in zip(arms, got)}
    cmp_on = compare(res["off"]["result"], res["on"]["result"])
    cmp_off = compare(res["off"]["result"], res["off2"]["result"]) if "off2" in res else None
    meta = json.loads((out / "on.rec" / "meta.json").read_text())
    rep = dict(on_vs_off=cmp_on, off_vs_off=cmp_off, recorder=meta,
               fused=[v["result"]["s2ftx"] for v in res.values()],
               objective_seconds={k: v["result"]["objective_seconds_at_return"] for k, v in res.items()},
               wall={k: v["wall"] for k, v in res.items()})
    (out / "smoke.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))
    return rep


if __name__ == "__main__":
    main()
