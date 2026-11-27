"""Smoke check: CT1 with policy ctl logs exactly S2fTX's history on an evaluation budget (det_run.py's setup:
seed 1491006541, optimizer seed 3, k_steps 8, 2 commit rows, small library cap and rungs). Also runs thr/never on the
same budget and reports where each commits. Run with the frozen fused2 directory on PYTHONPATH.

    python det_check.py MAX_EVALS OUT.json [--with-variants] [--ref-twice]
(variants: about 4 min each more; --ref-twice compares S2fTX with itself, a control for platform nondeterminism)
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import differometor_fast as dff  # noqa: E402
from s2ftx import S2fTX  # noqa: E402
from algo import CT1  # noqa: E402


def run(cls, max_evals, **kw):
    o = dff.make_fast_objective(1491006541, jit_vmaps=True, max_time=None, max_evals=max_evals, verbose=0,
                                save_batched_params_history=True,
                                save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    alg = cls(k_steps=8, commit_rows_x=2, **kw)
    alg.library_cap, alg.rungs = 32, ((512, 4), (40, 4), (32, 4))
    alg.optimize(o, random_seed=3)
    hist = [None if l is None else np.atleast_1d(np.asarray(l, float)).tolist() for l in o.loss_history]
    log = [re.sub(r"\d+(\.\d+)?s\b", "<t>", m) for m in alg.phase_log if not m.startswith("ct1 ")]
    return dict(loss=hist, phase_log=log, best=alg.best_feasible, ct1=getattr(alg, "ct1", None))


def main():
    n, out = int(sys.argv[1]), sys.argv[2]
    ref = run(S2fTX, n)
    ctl = run(S2fTX, n) if "--ref-twice" in sys.argv else run(CT1, n, policy="ctl")
    res = dict(ctl_equal=(ref["loss"] == ctl["loss"] and ref["phase_log"] == ctl["phase_log"]),
               s2ftx_best=ref["best"], ctl_best=ctl["best"])
    variants = (("thr", dict(policy="thr", threshold=-5.0)), ("never", dict(policy="never")))
    for name, kw in variants if "--with-variants" in sys.argv else ():
        r = run(CT1, n, **kw)
        res[name] = dict(best=r["best"], commit=r["ct1"]["commit"], checks=len(r["ct1"]["checks"]))
    Path(out).write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items()}, default=float))
    if not res["ctl_equal"]:
        sys.exit("CT1 ctl differs from S2fTX")


if __name__ == "__main__":
    main()
