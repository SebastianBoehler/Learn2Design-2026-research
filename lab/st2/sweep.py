"""ST2 check (docs/research/2026-11-29-st2-check.md): structural against positional transplant starts on one target.

Run from fused2/ (imports s2ft_base, init_sweep, kl_sweep, pf_sweep, skeleton_moves). Donors: the --top deepest
lib-v5 entries outside the target's C4 orbit; every donor yields one start per arm:
  positional  s2ft_base.transplant (S2fT: value by grid key, whatever the component there)
  struct      structural.structural(strict=True): aligned donor, role-checked values, lock-at-bound fills
  loose       structural.structural(strict=False): aligned donor where the role matches, positional elsewhere
Each arm: --steps audition-style Adam steps on all rows (init_sweep.adam_run, S2fT's update); the --deep-top best rows
continue to --deep-steps. Carrier power per leg (pf_sweep's leg table) for the --power-top rows at both horizons.

    python sweep.py --topology-seed T --case r3-c1 --out runs/st2/r3-c1.json
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.getcwd())
sys.path.insert(0, str(HERE))
import s2ft_base as B  # noqa: E402
import structural as S  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from skeleton_moves import make_grad_eval  # noqa: E402

ARMS = ("positional", "struct", "loose")


def leg_powers(problem, table):
    """jit-vmapped carrier power (MW) at each leg's node for bounded rows X."""
    import jax, jax.numpy as jnp
    from differometor.simulate import simulate
    nodes = jnp.asarray([t[3] for t in table])

    def one(x):
        c = simulate(**{**problem._q_arrays, "optimized_parameters": x})[0]
        return jnp.abs(c.reshape(-1)[nodes]) ** 2 / 2e6
    f = jax.jit(jax.vmap(one))
    return lambda X: np.asarray(f(jnp.asarray(np.asarray(X, np.float64))), np.float64)


def starts(donors, keys, target, lb, ub):
    X = {a: [] for a in ARMS}
    info = []
    for e in donors:
        X["positional"].append(B.transplant(e["kv"], keys, lb, ub))
        pi, score, ident = S.align(target, e["topology"])
        xs, i_s = S.structural(e["kv"], e["topology"], keys, target, lb, ub, strict=True, pi=pi)
        xl, i_l = S.structural(e["kv"], e["topology"], keys, target, lb, ub, strict=False, pi=pi)
        X["struct"].append(xs)
        X["loose"].append(xl)
        info.append(dict(score=score, identity_score=ident, moved=i_s["moved"],
                         struct={k: i_s[k] for k in ("mapped", "positional", "role", "fill")},
                         loose={k: i_l[k] for k in ("mapped", "positional")},
                         frac_diff_struct=float(np.mean(xs != X["positional"][-1])),
                         frac_diff_loose=float(np.mean(xl != X["positional"][-1]))))
    return {a: np.array(v) for a, v in X.items()}, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topology-seed", type=int, required=True); ap.add_argument("--case", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--library", default="assets/lib-v5.json")
    ap.add_argument("--top", type=int, default=256); ap.add_argument("--steps", type=int, default=300)
    ap.add_argument("--deep-top", type=int, default=32); ap.add_argument("--deep-steps", type=int, default=1500)
    ap.add_argument("--power-top", type=int, default=16); ap.add_argument("--chunk", type=int, default=32)
    a = ap.parse_args()
    import jax
    jax.config.update("jax_enable_x64", True)
    import differometor_fast as dff
    from pf_sweep import leg_table
    obj = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9)
    target = str(obj.problem_spec["params"]["topology"])
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    lb, ub = bounds[0], bounds[1]
    grad_eval = make_grad_eval(obj._problem, bounds, a.chunk)
    table = leg_table(obj._problem)
    power = leg_powers(obj._problem, table)
    orbit = B.own_orbit(target)
    lib = [e for e in json.loads(Path(a.library).read_text())["entries"] if e["topology"] not in orbit]
    donors = sorted(lib, key=lambda e: e["loss"])[:a.top]
    t0 = time.time()
    X, sinfo = starts(donors, keys, target, lb, ub)
    files = [HERE / "sweep.py", HERE / "structural.py", Path("s2ft_base.py"), Path("kl_sweep.py"),
             Path("init_sweep.py"), Path("skeleton_moves.py"), Path("pf_sweep.py"), Path(a.library)]
    res = dict(schema="learn2design.st2-sweep.v1", case=a.case, topology_seed=a.topology_seed, target=target,
               args=vars(a), host=socket.gethostname(), job_id=os.environ.get("SLURM_JOB_ID"),
               devices=[str(d) for d in jax.devices()], start_s=round(time.time() - t0, 2),
               code_sha256={str(f): hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in files},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), legs=[[t[0], t[1]] for t in table],
               donors=[dict(topology=e["topology"], topology_seed=e.get("topology_seed"), loss=e["loss"],
                            hamming=B.hamming(e["topology"], target), **i) for e, i in zip(donors, sinfo)], arms={})
    for arm in ARMS:
        Z = B.bounded_to_z(X[arm], lb, ub)
        best, best_z, curve = adam_run(Z, grad_eval, a.steps, set(CHECKPOINTS))
        top = np.argsort(best, kind="stable")[:a.deep_top]
        dbest, dbest_z, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS),
                                          offset=a.steps)
        ptop = top[:a.power_top]
        pdeep = np.argsort(dbest, kind="stable")[:a.power_top]
        to_x = lambda z: lb + (ub - lb) * B.sigmoid(z)  # noqa: E731
        res["arms"][arm] = dict(
            curve={str(s): curve[s].tolist() for s in sorted(curve)},
            deep_rows=top.tolist(), deep_curve={str(s): dcurve[s].tolist() for s in sorted(dcurve)},
            power_short=dict(rows=ptop.tolist(), mw=power(to_x(best_z[ptop])).tolist()),
            power_deep=dict(rows=top[pdeep].tolist(), mw=power(to_x(dbest_z[pdeep])).tolist()),
            best_deep_x=to_x(dbest_z[pdeep[:4]]).tolist(), elapsed_s=round(time.time() - t0, 1))
        s = np.sort(dbest)
        print(f"{a.case} {target} {arm}: best@{a.steps} {np.min(best):.4f}, best@{a.deep_steps} {s[0]:.4f}, "
              f"8th {s[min(7, len(s) - 1)]:.4f}, {time.time() - t0:.0f}s", flush=True)
    res["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, "x") as fh:
        json.dump(res, fh)


if __name__ == "__main__":
    main()
