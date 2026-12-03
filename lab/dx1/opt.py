"""DX1 existence search (docs/research/2026-11-30-dx1-protocol.md): batched private Adam on one Round 4 topology.

    PYTHONPATH=<differometor-fast>/src python lab/dx1/opt.py --topology-seed S --out DIR --budget SEC \
        [--chart box|sig] [--power pen|proj] [--rows 128] [--round-steps 4000] [--keep 0.25] [--start uniform|bimodal|xuniform|snap]
        [--designs donors.jsonl --donor-rows N --donor-noise 0.02] [--lr 0.02 --lr-end 0.0005] [--seed 0]

Every row is an Adam chain on the fast core's official objective (sensitivity loss + squashed-ReLU penalty) in the
chosen chart. --power proj rescales every optimised laser after each step by min(1, (1 - 1e-9) / r), r = the largest
hard/soft-side power over its limit at the step's evaluation. This is a heuristic, not an exact projection: r is
measured before the Adam step and applied to the state after it, so the new state can still exceed a limit (local
check: 3.430 MW -> 3.773 MW), and detector power is left to the penalty. Incumbents are gated by is_feasible. Rounds: after
--round-steps steps the best --keep fraction of rows (by best feasible loss) continue with their Adam state and the
others restart fresh. Output: DIR/best.jsonl (top distinct feasible designs, rewritten), DIR/rounds.jsonl (every
row's endpoint per round), DIR/curve.jsonl, DIR/result.json (fused_runner-like: best, best_bounded, curve).
Feasibility here is the fast core's; reported designs are re-checked on the reference simulator (verify.py).
"""
import argparse, json, os, pickle, signal, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from charts import Chart, KIND_IDS, POWER_DECADES, prop_of  # noqa: E402
from starts import snap  # noqa: E402

HARD, SOFT = 3.5e6, 2e3
STOP = []  # set by SIGTERM (timeout / preemption): checkpoint and exit without result.json
B1, B2, EPS, GCLIP = 0.9, 0.99, 1e-8, 1.0


def parse(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--topology-seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--budget", type=float, required=True)
    ap.add_argument("--chart", default="box", choices=["box", "sig", "lbox"])
    ap.add_argument("--power", default="proj", choices=["pen", "proj"])
    ap.add_argument("--rows", type=int, default=128)
    ap.add_argument("--k-steps", type=int, default=50)
    ap.add_argument("--round-steps", type=int, default=4000)
    ap.add_argument("--keep", type=float, default=0.25)
    ap.add_argument("--start", default="uniform", choices=["uniform", "bimodal", "xuniform", "snap", "center"])
    ap.add_argument("--designs", default=None)
    ap.add_argument("--donor-rows", type=int, default=0)
    ap.add_argument("--donor-noise", type=float, default=0.02)
    ap.add_argument("--lr", type=float, default=0.02)
    ap.add_argument("--lr-end", type=float, default=0.0005)
    ap.add_argument("--anneal", type=int, default=None, help="steps for lr -> lr-end (default round-steps)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--top", type=int, default=16)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--fix", default="", help="pin properties, e.g. mass=200,length=4000 (value set, gradient masked)")
    ap.add_argument("--ckpt-every", type=float, default=300.0, help="seconds between restart checkpoints")
    a = ap.parse_args(argv)
    a.anneal = a.anneal or a.round_steps
    return a


def build_step(f, chart, laser_idx, power_mode, free=None):
    import jax, jax.numpy as jnp
    lb, ub = jnp.asarray(chart.lb), jnp.asarray(chart.ub)
    is_las = jnp.zeros(len(chart.lb), bool).at[jnp.asarray(laser_idx, int)].set(True) if len(laser_idx) else None

    def value(y):
        loss, aux = f(chart.to_x(y, jnp))
        return loss, aux

    vg = jax.vmap(jax.value_and_grad(value, has_aux=True))

    def rescale(y, s):
        if is_las is None:
            return y
        if chart.name != "sig":
            yl = jnp.clip(y + (jnp.log10(s) / POWER_DECADES)[:, None], 0.0, 1.0)
        else:
            u = s[:, None] / (1.0 + jnp.exp(-y))
            u = jnp.clip(u, 1e-15, 1 - 1e-15)
            yl = jnp.log(u) - jnp.log1p(-u)
        return jnp.where(is_las[None, :], yl, y)

    def body(c, _):
        y, m, v, t, lr, best, best_y = c
        (loss, aux), g = vg(y)
        sens = aux["sensitivity_loss"]
        feas = aux["is_feasible"].astype(bool) & jnp.isfinite(sens)
        better = feas & (sens < best)
        best = jnp.where(better, sens, best)
        best_y = jnp.where(better[:, None], y, best_y)
        g = jnp.where(jnp.isfinite(g), g, 0.0)
        if free is not None:
            g = g * free[None, :]
        n = jnp.sqrt(jnp.sum(g * g, 1, keepdims=True))
        g = g * jnp.minimum(1.0, GCLIP / (n + 1e-12))
        t = t + 1
        m = B1 * m + (1 - B1) * g
        v = B2 * v + (1 - B2) * g * g
        bc1, bc2 = 1 - B1 ** t, 1 - B2 ** t
        y2 = y - lr[:, None] * (m / bc1[:, None]) / (jnp.sqrt(v / bc2[:, None]) + EPS)
        y2 = chart.project(y2, jnp)
        if power_mode == "proj":
            ph = aux["power_values"]["hard"].reshape(y.shape[0], -1)
            ps = aux["power_values"]["soft"].reshape(y.shape[0], -1)
            r = jnp.maximum(jnp.max(ph, 1) / HARD, jnp.max(ps, 1) / SOFT)
            s = jnp.where(jnp.isfinite(r) & (r > 0), jnp.minimum(1.0, (1.0 - 1e-9) / r), 1.0)
            y2 = rescale(y2, s)
        ok = jnp.all(jnp.isfinite(y2), 1) & jnp.isfinite(loss)
        y2 = jnp.where(ok[:, None], y2, y)
        return (y2, m, v, t, lr, best, best_y), (jnp.where(feas, sens, jnp.inf), ok)

    @jax.jit
    def run(c, k_dummy):
        c, (sens, ok) = jax.lax.scan(body, c, None, length=k_dummy.shape[0])
        return c, jnp.min(sens, 0), jnp.all(ok, 0)

    return run


def sampler(a, chart, pairs, rng):
    if a.start == "snap":
        return lambda k: chart.from_x(snap(pairs, chart.lb, chart.ub, rng, k))
    return lambda k: chart.sample(rng, k, a.start)


def load_donors(path, seed, chart, rows, noise, rng):
    xs = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if int(r.get("topology_seed", -1)) == seed and r.get("best_bounded"):
                xs.append(np.asarray(r["best_bounded"], np.float64))
    if not xs:
        return np.zeros((0, len(chart.lb)))
    y = np.stack([chart.from_x(xs[i % len(xs)]) for i in range(rows)])
    y[len(xs):] += noise * rng.standard_normal(y[len(xs):].shape)
    return chart.project(y)


def distinct_top(archive, k, tol=0.02):
    out = []
    for loss, x, meta in sorted(archive, key=lambda r: r[0]):
        if all(np.sqrt(np.mean(((x - o[1]) / np.maximum(np.abs(o[1]), 1.0)) ** 2)) > tol for o in out):
            out.append((loss, x, meta))
        if len(out) >= k:
            break
    return out


def main(argv=None):
    a = parse(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / "result.json").exists():
        sys.exit("result.json exists; refusing to overwrite")
    t_start = time.monotonic()
    import jax
    jax.config.update("jax_enable_x64", True)
    import jax.numpy as jnp
    import differometor_fast as dff
    prob = dff.make_fast_problem(a.topology_seed)
    pairs, (lb, ub) = prob.optimization_pairs, np.asarray(prob.bounds)
    chart = Chart(a.chart, pairs, lb, ub)
    laser_idx = [i for i, p in enumerate(pairs) if str(p[-1]) == "power"]
    fixed = {k: float(v) for k, v in (kv.split("=") for kv in a.fix.split(",") if kv)}
    props = np.array([prop_of(p) for p in pairs])
    fmask = np.isin(props, list(fixed))
    free = jnp.asarray((~fmask).astype(float)) if fmask.any() else None
    run = build_step(prob.objective_function_aux, chart, laser_idx, a.power, free)
    rng = np.random.default_rng([a.seed, a.topology_seed])
    R, n = a.rows, len(lb)
    draw0 = sampler(a, chart, pairs, rng)

    def draw(k):
        y = draw0(k)
        if fmask.any():
            x = chart.to_x(y)
            for prop, v in fixed.items():
                x[:, props == prop] = v
            y = chart.from_x(x)
        return y

    y = draw(R)
    if a.designs and a.donor_rows:
        d = load_donors(a.designs, a.topology_seed, chart, a.donor_rows, a.donor_noise, rng)
        y[:len(d)] = d
    z = np.zeros((R, n))
    state = [y, z.copy(), z.copy(), np.zeros(R), np.full(R, a.lr), np.full(R, np.inf), y.copy()]
    age, origin = np.zeros(R, int), np.array(["donor" if i < (a.donor_rows if a.designs else 0) else a.start
                                              for i in range(R)])
    archive, curve, steps, rnd, gbest = [], [], 0, 0, np.inf
    kd = np.zeros(a.k_steps)
    meta = dict(schema="dx1.v1", topology_seed=a.topology_seed, topology=prob.topology_string, config=vars(a),
                n_params=n, lasers=len(laser_idx), devices=[str(d) for d in jax.devices()],
                job_id=os.environ.get("SLURM_JOB_ID"), fast_version=getattr(dff, "__version__", "?"))
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    ck = out / "ckpt.pkl"
    done_wall = 0.0
    if ck.exists():  # resume after preemption / time limit: budget counts wall already spent
        d = pickle.loads(ck.read_bytes())
        state, age, origin, archive, curve = d["state"], d["age"], d["origin"], d["archive"], d["curve"]
        steps, rnd, gbest, done_wall = d["steps"], d["rnd"], d["gbest"], d["wall"]
        rng.bit_generator.state = d["rng"]
        meta["resumed"] = meta.get("resumed", []) + [dict(job=os.environ.get("SLURM_JOB_ID"), wall=done_wall)]
        print(f"resumed at step {steps}, wall {done_wall:.0f}s, best {gbest}", flush=True)
    rounds_fh = open(out / "rounds.jsonl", "a")
    curve_fh = open(out / "curve.jsonl", "a")
    t0, last_ck = time.monotonic() - done_wall, time.monotonic()
    signal.signal(signal.SIGTERM, lambda *_: STOP.append(1))
    while time.monotonic() - t0 < a.budget and (a.max_steps is None or steps < a.max_steps):
        frac = np.minimum(age / a.anneal, 1.0)
        state[4] = a.lr * (a.lr_end / a.lr) ** frac
        c, kmin, ok = run(tuple(jnp.asarray(s) for s in state), kd)
        state = [np.array(s) for s in c]
        steps += a.k_steps
        age += a.k_steps
        bad = ~np.asarray(ok)
        if bad.any():  # non-finite rows restart fresh
            state[0][bad] = draw(int(bad.sum()))
            for j in (1, 2):
                state[j][bad] = 0.0
            state[3][bad], age[bad], origin[bad] = 0, 0, a.start
        best, best_y = state[5], state[6]
        i = int(np.argmin(best))
        wall = time.monotonic() - t0
        if best[i] < gbest - 1e-9:
            gbest = float(best[i])
            curve.append([wall, gbest])
            curve_fh.write(json.dumps(dict(wall=wall, step=steps, best=gbest, row=i, origin=str(origin[i]))) + "\n")
            curve_fh.flush()
        for j in np.where(np.isfinite(best))[0]:
            archive.append((float(best[j]), chart.to_x(best_y[j]), dict(row=int(j), step=steps, origin=str(origin[j]))))
        archive = distinct_top(archive, 4 * a.top)
        if steps % (20 * a.k_steps) == 0 or wall >= a.budget:
            dump(out, a, archive, meta)
        if STOP or time.monotonic() - last_ck >= a.ckpt_every:
            save_ckpt(ck, dict(state=state, age=age, origin=origin, archive=archive, curve=curve, steps=steps,
                               rnd=rnd, gbest=gbest, wall=time.monotonic() - t0, rng=rng.bit_generator.state))
            last_ck = time.monotonic()
            if STOP:
                dump(out, a, archive, meta)
                print(f"SIGTERM: checkpointed at step {steps}", flush=True)
                return
        if steps >= (rnd + 1) * a.round_steps:
            rnd += 1
            order = np.argsort(np.where(np.isfinite(best), best, 1e9))
            for j in range(R):
                rounds_fh.write(json.dumps(dict(round=rnd, row=j, best=None if not np.isfinite(best[j]) else
                                                float(best[j]), age=int(age[j]), origin=str(origin[j]))) + "\n")
            rounds_fh.flush()
            reset = order[int(np.ceil(a.keep * R)):]
            state[0][reset] = draw(len(reset))
            for j in (1, 2):
                state[j][reset] = 0.0
            state[3][reset], state[5][reset], age[reset], origin[reset] = 0, np.inf, 0, a.start
            state[6][reset] = state[0][reset]
    dump(out, a, archive, meta)
    top = distinct_top(archive, 1)
    res = dict(meta, status="success" if top else "failed", best=top[0][0] if top else None,
               best_bounded=top[0][1].tolist() if top else None, curve=curve, steps=steps, rounds=rnd,
               wall=time.monotonic() - t_start)
    with open(out / "result.json", "x") as fh:
        json.dump(res, fh)
    print(json.dumps(dict(best=res["best"], steps=steps, rounds=rnd)), flush=True)


def save_ckpt(path, d):
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(pickle.dumps(d))
    os.replace(tmp, path)


def dump(out, a, archive, meta):
    rows = [dict(topology_seed=a.topology_seed, topology=meta["topology"], best=l, best_bounded=x.tolist(), **m,
                 chart=a.chart, power=a.power, fast_feasible=True) for l, x, m in distinct_top(archive, a.top)]
    tmp = out / "best.jsonl.tmp"
    tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
    os.replace(tmp, out / "best.jsonl")


if __name__ == "__main__":
    main()
