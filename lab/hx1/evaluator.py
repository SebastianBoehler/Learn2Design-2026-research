"""Evaluate one HX1 candidate on one topology: build the fast engine, run prepare(train) (optional, capped, before
the clock) and search(ctx) under the wall-clock budget, write the harness's own score.

    python evaluator.py --candidate cand.py --topology-seed T --budget-s 900 --train train-v1.json --out r.json
Runs next to the frozen fused2 modules (PYTHONPATH=differometor-fast/src:fused2). Compile counts in the budget.
"""
import argparse, datetime as dt, hashlib, io, json, os, socket, sys, threading, time, traceback
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from context import BudgetExhausted, Clock, Context  # noqa: E402
from sandbox import check  # noqa: E402

PREP_CAP_S = 600.0
WATCHDOG_GRACE_S = 90.0


class Tail(io.TextIOBase):
    """stdout sink keeping the first and last few kB (feedback for the worker), also mirrored to the log."""

    def __init__(self, log):
        self.head, self.tail, self.log = "", "", log

    def write(self, s):
        if len(self.head) < 2000:
            self.head += s[:2000 - len(self.head)]
        self.tail = (self.tail + s)[-3000:]
        self.log.write(s)
        return len(s)


def load_module(path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("candidate", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_prepare(mod, train, out):
    """prepare(train) in a thread with a cap; returns (state, seconds, error)."""
    box = {}

    def go():
        try:
            box["state"] = mod.prepare(train)
        except BaseException:  # noqa: BLE001
            box["error"] = traceback.format_exc()[-2500:]
    t0 = time.time()
    th = threading.Thread(target=go, daemon=True)
    th.start()
    th.join(PREP_CAP_S)
    if th.is_alive():
        return None, time.time() - t0, f"prepare exceeded {PREP_CAP_S:.0f} s"
    return box.get("state"), time.time() - t0, box.get("error")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True); ap.add_argument("--topology-seed", type=int, required=True)
    ap.add_argument("--budget-s", type=float, default=900.0); ap.add_argument("--out", required=True)
    ap.add_argument("--train", required=True); ap.add_argument("--library", default="assets/lib-v4.json")
    ap.add_argument("--chunk", type=int, default=64); ap.add_argument("--require-gpu", action="store_true")
    a = ap.parse_args()
    code = Path(a.candidate).read_text()
    res = dict(schema="learn2design.hx1.eval.v1", candidate=a.candidate, topology_seed=a.topology_seed,
               budget_s=a.budget_s, candidate_sha256=hashlib.sha256(code.encode()).hexdigest(),
               host=socket.gethostname(), job_id=os.environ.get("SLURM_JOB_ID"),
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    trace_path = a.out.replace(".json", ".trace.jsonl")
    log = open(a.out.replace(".json", ".stdout.txt"), "w")
    tail = Tail(log)
    reason = check(code)
    if reason:
        res.update(status="rejected", error=reason)
        Path(a.out).write_text(json.dumps(res))
        return
    import jax
    jax.config.update("jax_enable_x64", True)
    res["devices"] = [str(d) for d in jax.devices()]
    if a.require_gpu and jax.devices()[0].platform != "gpu":
        res.update(status="error", error=f"no GPU: {res['devices']}")
        Path(a.out).write_text(json.dumps(res))
        return
    import differometor_fast as dff
    import s2ft_base as B
    from kl_sweep import role
    from skeleton_moves import kind, make_grad_eval
    train = json.loads(Path(a.train).read_text())["entries"]
    mod, state, prep_s, err = None, None, 0.0, None
    try:
        with redirect_stdout(tail):
            mod = load_module(a.candidate)
            if hasattr(mod, "prepare"):
                state, prep_s, err = run_prepare(mod, train, tail)
    except BaseException:  # noqa: BLE001
        err = traceback.format_exc()[-2500:]
    res["prepare_s"] = round(prep_s, 1)
    if err:
        res.update(status="error", error="prepare/import: " + err, stdout_tail=tail.tail)
        Path(a.out).write_text(json.dumps(res))
        return
    # The scored clock starts here: engine construction and compile count, as on the official clock.
    t0 = time.time()
    obj = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9)
    problem, bounds = obj._problem, np.asarray(obj.bounds, dtype=np.float64)
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    target = problem.topology_string
    orbit = B.own_orbit(target)
    library = [e for e in B.load_library(a.library) if e["topology"] not in orbit]
    ge = make_grad_eval(problem, bounds, a.chunk)

    def lowfi(nfreq):
        o = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9, allow_unverified=True,
                                    problem_kwargs=dict(n_frequencies=nfreq))
        return make_grad_eval(o._problem, np.asarray(o.bounds, dtype=np.float64), a.chunk)

    clock = Clock(t0, a.budget_s, trace_path)
    ctx = Context(ge, a.chunk, clock, keys, [kind(k) for k in keys], [role(k, target) for k in keys],
                  bounds[0], bounds[1], target, library, B.transplant, a.topology_seed, lowfi, state)
    res.update(target=target, dim=len(keys), library_n=len(library), setup_s=round(clock.elapsed(), 1))
    lb, ub = bounds

    def finish(status, err):
        res.update(status=status, error=err, elapsed_s=round(clock.elapsed(), 1), first_eval_s=clock.first_eval_s,
                   evals=clock.evals, lowfi_evals=ctx.lowfi_evals,
                   best=None if not np.isfinite(clock.best) else clock.best, best_at=clock.marks(), trace=clock.trace,
                   stdout_head=tail.head, stdout_tail=tail.tail, keys=keys,
                   best_x=None if clock.best_z is None else (lb + (ub - lb) * B.sigmoid(clock.best_z)).tolist(),
                   finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                   code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                                ("s2ft_base.py", "skeleton_moves.py", "kl_sweep.py", a.library)}
                   | {f: hashlib.sha256(Path(HERE, f).read_bytes()).hexdigest() for f in
                      ("evaluator.py", "context.py", "sandbox.py")})
        Path(a.out).write_text(json.dumps(res))
        log.flush()
        print(f"{target}: {status} best {res['best']} at {res['best_at']} evals {clock.evals}", file=sys.stderr)
        os._exit(0)  # do not wait for stray candidate threads

    def watchdog():  # a candidate that stops evaluating cannot hold the GPU past the budget
        time.sleep(max(0.0, a.budget_s + WATCHDOG_GRACE_S - clock.elapsed()))
        finish("overrun", f"search(ctx) still running {WATCHDOG_GRACE_S:.0f} s after the budget; stopped")
    threading.Thread(target=watchdog, daemon=True).start()
    status, err = "ok", None
    try:
        with redirect_stdout(tail):
            mod.search(ctx)
        status = "returned_early" if not clock.out() else "ok"
    except BudgetExhausted:
        status = "ok"
    except BaseException:  # noqa: BLE001
        status, err = "error", traceback.format_exc()[-2500:]
    finish(status, err)


if __name__ == "__main__":
    main()
