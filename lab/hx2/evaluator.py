"""HX2 evaluator: HX1's evaluation (same Context, Clock, sandbox, budget, watchdog, scoring) plus fingerprint logging
and an optional optimizer seed for re-runs.

    python evaluator.py --candidate c.py --topology-seed T --budget-s 900 --train train-v1.json --out r.json \
        [--opt-seed S]
Adds to HX1's record: lb/ub, the device kind, survivors (library indices nearest to feasible rows evaluated in the last
quarter of the budget, non-tuning coordinates), final_donor (nearest library index to the best design), opt_seed.
Logging copies rows only after 75 % of the budget and keeps at most RESERVOIR rows, so it does not slow the search
measurably; the score is the same harness clock as HX1's.
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, threading, time, traceback
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "hx1"))  # local checkout; on the cluster the hx1 files sit next to this one
from context import BudgetExhausted, Clock, Context  # noqa: E402
from sandbox import check  # noqa: E402

PREP_CAP_S, WATCHDOG_GRACE_S, TAIL_FRAC, RESERVOIR = 600.0, 90.0, 0.75, 2048


class TailClock(Clock):
    """HX1's clock; additionally keeps a uniform reservoir of feasible rows seen after TAIL_FRAC of the budget."""

    def __init__(self, *a, seed=0, **k):
        super().__init__(*a, **k)
        self.rows, self.seen_tail, self.rr = [], 0, np.random.default_rng([seed, 7])

    def see(self, merits, z):
        super().see(merits, z)
        if self.elapsed() < TAIL_FRAC * self.budget:
            return
        for i in np.flatnonzero(np.asarray(merits) < 1000.0):
            self.seen_tail += 1
            if len(self.rows) < RESERVOIR:
                self.rows.append(np.array(z[i], dtype=np.float32))
            else:
                j = self.rr.integers(0, self.seen_tail)
                if j < RESERVOIR:
                    self.rows[j] = np.array(z[i], dtype=np.float32)


def nearest(U, D):
    """Index of the nearest row of D (donors) for each row of U, squared Euclidean, chunked."""
    out = []
    dn = (D * D).sum(1)
    for i in range(0, len(U), 256):
        u = U[i:i + 256]
        out.append(np.argmin(dn[None, :] - 2 * u @ D.T, axis=1))
    return np.concatenate(out) if out else np.zeros(0, int)


def load_module(path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("candidate", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_prepare(mod, train):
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
    from evaluator_tail import Tail  # HX1's stdout sink (same class, own module to avoid importing hx1's main)
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True); ap.add_argument("--topology-seed", type=int, required=True)
    ap.add_argument("--budget-s", type=float, default=900.0); ap.add_argument("--out", required=True)
    ap.add_argument("--train", required=True); ap.add_argument("--library", default="assets/lib-v4.json")
    ap.add_argument("--chunk", type=int, default=64); ap.add_argument("--require-gpu", action="store_true")
    ap.add_argument("--opt-seed", type=int, default=None)
    a = ap.parse_args()
    code = Path(a.candidate).read_text()
    res = dict(schema="learn2design.hx2.eval.v1", candidate=a.candidate, topology_seed=a.topology_seed,
               opt_seed=a.opt_seed, budget_s=a.budget_s, candidate_sha256=hashlib.sha256(code.encode()).hexdigest(),
               host=socket.gethostname(), job_id=os.environ.get("SLURM_JOB_ID"),
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat())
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
    res["device_kind"] = getattr(jax.devices()[0], "device_kind", None)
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
                state, prep_s, err = run_prepare(mod, train)
    except BaseException:  # noqa: BLE001
        err = traceback.format_exc()[-2500:]
    res["prepare_s"] = round(prep_s, 1)
    if err:
        res.update(status="error", error="prepare/import: " + err, stdout_tail=tail.tail)
        Path(a.out).write_text(json.dumps(res))
        return
    t0 = time.time()  # scored clock: engine construction and compile count, as in HX1
    obj = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9)
    problem, bounds = obj._problem, np.asarray(obj.bounds, dtype=np.float64)
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    target = problem.topology_string
    orbit = B.own_orbit(target)
    full = B.load_library(a.library)
    lib_idx = [i for i, e in enumerate(full) if e["topology"] not in orbit]
    library = [full[i] for i in lib_idx]
    ge = make_grad_eval(problem, bounds, a.chunk)

    def lowfi(nfreq):
        o = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9, allow_unverified=True,
                                    problem_kwargs=dict(n_frequencies=nfreq))
        return make_grad_eval(o._problem, np.asarray(o.bounds, dtype=np.float64), a.chunk)

    clock = TailClock(t0, a.budget_s, a.out.replace(".json", ".trace.jsonl"), seed=a.topology_seed)
    ctx = Context(ge, a.chunk, clock, keys, [kind(k) for k in keys], [role(k, target) for k in keys],
                  bounds[0], bounds[1], target, library, B.transplant, a.topology_seed, lowfi, state)
    if a.opt_seed is not None:
        ctx.rng = np.random.default_rng([a.opt_seed, a.topology_seed])
    res.update(target=target, dim=len(keys), library_n=len(library), setup_s=round(clock.elapsed(), 1))
    lb, ub = bounds
    done = threading.Lock()

    def survivors():
        """Library indices nearest to the tail rows and to the best design (unit box, non-tuning coordinates)."""
        try:
            keep = ~ctx.tuning_mask
            D = (ctx.transplant_all() - lb) / (ub - lb)
            D = D[:, keep]
            out = {}
            if clock.rows:
                U = (ctx.to_x(np.asarray(clock.rows, float)) - lb) / (ub - lb)
                ids, cnt = np.unique(nearest(U[:, keep], D), return_counts=True)
                out["survivors"] = [int(lib_idx[i]) for i in ids]
                out["survivor_counts"] = [int(c) for c in cnt]
            if clock.best_z is not None:
                u = (ctx.to_x(clock.best_z[None]) - lb) / (ub - lb)
                out["final_donor"] = int(lib_idx[int(nearest(u[:, keep], D)[0])])
            out.update(tail_rows=len(clock.rows), tail_seen=clock.seen_tail)
            return out
        except Exception:  # noqa: BLE001
            return dict(survivor_error=traceback.format_exc()[-800:])

    def finish(status, err):
        if not done.acquire(blocking=False):
            return
        res.update(status=status, error=err, elapsed_s=round(clock.elapsed(), 1), first_eval_s=clock.first_eval_s,
                   evals=clock.evals, lowfi_evals=ctx.lowfi_evals,
                   best=None if not np.isfinite(clock.best) else clock.best, best_at=clock.marks(), trace=clock.trace,
                   stdout_head=tail.head, stdout_tail=tail.tail, keys=keys, lb=lb.tolist(), ub=ub.tolist(),
                   best_x=None if clock.best_z is None else (lb + (ub - lb) * B.sigmoid(clock.best_z)).tolist(),
                   finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
                   code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                                ("s2ft_base.py", "skeleton_moves.py", "kl_sweep.py", a.library)}
                   | {f: hashlib.sha256(Path(HERE, f).read_bytes()).hexdigest() for f in
                      ("evaluator.py", "evaluator_tail.py", "context.py", "sandbox.py") if Path(HERE, f).exists()})
        res.update(survivors())  # after the clock: does not touch the score
        Path(a.out).write_text(json.dumps(res))
        log.flush()
        print(f"{target}: {status} best {res['best']} at {res['best_at']} evals {clock.evals}", file=sys.stderr)
        os._exit(0)

    def watchdog():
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
