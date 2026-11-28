"""HX3 evaluator: the HX1 evaluator (lab/hx1/evaluator.py, frozen) plus a keyed persistent compile cache, packing
metadata, low-fi first-call timing and an optional fixed-evaluation-budget clock.

    python evaluator.py --candidate c.py --topology-seed T --budget-s 600 --train train-v1.json --out r.json \
        [--cache-root DIR] [--eval-budget 100000 --ref-rate 180 --lowfi-cost '{"5":0.1,"10":0.2,"25":0.5}']
Wall mode (default) scores exactly as HX1: the clock starts before engine construction, compile counts.
`first_eval_s` is the wall time to the first full evaluation; `cache.state` says whether it was cold or warm.
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, threading, time, traceback
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HX1 = next(p for p in (HERE / "hx1", HERE.parent / "hx1") if (p / "context.py").exists())  # remote: copy in ./hx1
sys.path.insert(0, str(HX1))
sys.path.insert(0, str(HERE))


def _hx1_evaluator():
    import importlib.util
    spec = importlib.util.spec_from_file_location("evaluator_hx1", HX1 / "evaluator.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_E1 = _hx1_evaluator()
Tail, load_module, run_prepare = _E1.Tail, _E1.load_module, _E1.run_prepare
from sandbox import check  # noqa: E402
import blocks as BL  # noqa: E402
import budget as BG  # noqa: E402
import jaxcache  # noqa: E402

WATCHDOG_GRACE_S = 90.0
PACK_ENV = ("HX3_PACK_N", "HX3_PACK_SLOT", "HX3_MPS", "CUDA_VISIBLE_DEVICES", "XLA_PYTHON_CLIENT_MEM_FRACTION",
            "XLA_PYTHON_CLIENT_PREALLOCATE", "XLA_FLAGS", "SLURM_JOB_ID", "SLURM_STEP_ID", "SLURM_CPUS_PER_TASK")


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True); ap.add_argument("--topology-seed", type=int, required=True)
    ap.add_argument("--budget-s", type=float, default=600.0); ap.add_argument("--out", required=True)
    ap.add_argument("--train", required=True); ap.add_argument("--library", default="assets/lib-v4.json")
    ap.add_argument("--chunk", type=int, default=64); ap.add_argument("--require-gpu", action="store_true")
    ap.add_argument("--cache-root", default=os.environ.get("HX3_CACHE_ROOT", ""))
    ap.add_argument("--eval-budget", type=float, default=0.0, help="full-eval equivalents; 0 = wall-clock mode")
    ap.add_argument("--ref-rate", type=float, default=180.0, help="full evals/s that map equivalents to seconds")
    ap.add_argument("--lowfi-cost", default="", help='json {"5":c5,"10":c10,"25":c25}: per-row cost vs full')
    ap.add_argument("--opt-seed", type=int, default=None, help="re-runs: ctx.rng from (opt_seed, topology seed)")
    ap.add_argument("--wall-cap-s", type=float, default=0.0, help="budget mode: wall stop (default 3x + 600 s)")
    return ap.parse_args(argv)


def main():
    a = parse_args()
    t_proc = time.time()
    code = Path(a.candidate).read_text()
    lowfi_cost = {int(k): float(v) for k, v in json.loads(a.lowfi_cost).items()} if a.lowfi_cost else BG.LOWFI_COST
    res = dict(schema="learn2design.hx3.eval.v1", candidate=a.candidate, topology_seed=a.topology_seed,
               budget_s=a.budget_s, opt_seed=a.opt_seed, candidate_sha256=hashlib.sha256(code.encode()).hexdigest(),
               host=socket.gethostname(), job_id=os.environ.get("SLURM_JOB_ID"),
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), pack={k: os.environ.get(k) for k in PACK_ENV},
               clock_mode="evals" if a.eval_budget > 0 else "wall", eval_budget=a.eval_budget or None,
               ref_rate=a.ref_rate if a.eval_budget > 0 else None, lowfi_cost={str(k): v for k, v in lowfi_cost.items()})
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
    code_paths = [Path(dff.__file__).parent, *(Path(m.__file__) for m in (B, sys.modules["kl_sweep"],
                                                                          sys.modules["skeleton_moves"]))]
    cache = jaxcache.enable(a.cache_root, code_paths, jax.devices()[0].device_kind,
                            extra=dict(chunk=a.chunk, x64=True))
    res["import_s"] = round(time.time() - t_proc, 1)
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
        res.update(status="error", error="prepare/import: " + err, stdout_tail=tail.tail, cache=jaxcache.finish(cache))
        Path(a.out).write_text(json.dumps(res))
        return
    # Wall clock starts here (as HX1): engine construction and compile count.
    t0 = time.time()
    if a.eval_budget > 0:
        clock = BG.EvalBudgetClock(t0, a.eval_budget, a.ref_rate, trace_path)
        res["time_patched"] = BG.virtualise_time(mod, clock)
    else:
        clock = BG.WallClock(t0, a.budget_s, trace_path)
    obj = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9)
    problem, bounds = obj._problem, np.asarray(obj.bounds, dtype=np.float64)
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    target = problem.topology_string
    library = [e for e in B.load_library(a.library) if e["topology"] not in B.own_orbit(target)]
    ge = make_grad_eval(problem, bounds, a.chunk)
    lowfi_build_s = {}

    def lowfi(nfreq):
        tb = time.time()
        o = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9, allow_unverified=True,
                                    problem_kwargs=dict(n_frequencies=nfreq))
        g = make_grad_eval(o._problem, np.asarray(o.bounds, dtype=np.float64), a.chunk)
        lowfi_build_s[str(nfreq)] = round(time.time() - tb, 2)
        return g

    ctx = BG.Context3(ge, a.chunk, clock, keys, [kind(k) for k in keys], [role(k, target) for k in keys],
                      bounds[0], bounds[1], target, library, B.transplant, a.topology_seed, lowfi, state,
                      lowfi_cost=lowfi_cost)
    if a.opt_seed is not None:  # as lab/hx2/evaluator.py
        ctx.rng = np.random.default_rng([a.opt_seed, a.topology_seed])
    ctx.blocks = BL.Blocks(ctx)  # brief V3's stages; unused by other candidates
    res.update(target=target, dim=len(keys), library_n=len(library), setup_s=round(clock.wall(), 1))
    lb, ub = bounds

    def finish(status, err):
        res.update(status=status, error=err, elapsed_s=round(clock.elapsed(), 1), wall_s=round(clock.wall(), 1),
                   first_eval_s=clock.first_eval_wall_s, first_lowfi_s=clock.first_lowfi_s, lowfi_build_s=lowfi_build_s,
                   evals=clock.evals, lowfi_evals=ctx.lowfi_evals, lowfi_by_nfreq=ctx.lowfi_by_nfreq,
                   equiv=round(clock.equiv, 1), best=None if not np.isfinite(clock.best) else clock.best,
                   best_at=clock.marks(), trace=clock.trace, wall_trace=getattr(clock, "wall_trace", None),
                   stdout_head=tail.head, stdout_tail=tail.tail, keys=keys, cache=jaxcache.finish(cache),
                   best_x=None if clock.best_z is None else (lb + (ub - lb) * B.sigmoid(clock.best_z)).tolist(),
                   finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                   code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                                ("s2ft_base.py", "skeleton_moves.py", "kl_sweep.py", a.library)}
                   | {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in
                      (Path(__file__), HERE / "budget.py", HERE / "jaxcache.py", HERE / "blocks.py",
                       Path(sys.modules["context"].__file__), Path(sys.modules["sandbox"].__file__))})
        Path(a.out).write_text(json.dumps(res))
        log.flush()
        print(f"{target}: {status} best {res['best']} at {res['best_at']} evals {clock.evals}", file=sys.stderr)
        os._exit(0)  # do not wait for stray candidate threads

    wall_cap = a.budget_s if a.eval_budget <= 0 else (a.wall_cap_s or 3 * clock.budget + 600)

    def watchdog():  # a candidate that stops evaluating cannot hold the GPU past the budget
        time.sleep(max(0.0, wall_cap + WATCHDOG_GRACE_S - clock.wall()))
        finish("overrun", f"search(ctx) still running {WATCHDOG_GRACE_S:.0f} s after the wall cap; stopped")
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


BudgetExhausted = BG.BudgetExhausted

if __name__ == "__main__":
    main()
