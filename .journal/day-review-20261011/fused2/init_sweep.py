"""Initialization sweep (Oct 30): how much depth does each library donor carry onto a target topology?

Mode ``sweep``: on one target (fast core, z space as S2fT), every library donor outside the target's
orbit is transplanted exactly as S2fT does (s2ft_base.transplant) and run for --steps Adam steps with
S2fT's audition update (sanitize_grad, adam_direction, audition_lr over --steps). The --deep-top best
donors at --steps continue to --deep-steps (fresh LR schedule over the extra steps). Alongside, S2fT's
own selection is replayed on the same target: library cap (prior, raw merit), the audition rungs
without natives, and admit(). Per donor it records the predictors (donor loss, prior, source,
Hamming distance, exact-key and token-fill fractions, raw merit) and the merit curve.

Mode ``oracle``: from a sweep file, write a library of the 16 donors with the lowest deep merit
(per-topology cap 2, as admit()) so fused_runner.py --library starts S2fTX from them.

    python init_sweep.py sweep --topology-seed T --library assets/lib-v4.json --out runs/isw-X/sweep.json
    python init_sweep.py oracle --sweep runs/isw-X/sweep.json --library assets/lib-v4.json --out assets/orc-X.json
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402

CHECKPOINTS = (0, 20, 50, 90, 150, 300, 600, 1000, 1500)


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def adam_run(z0, grad_eval, steps, ckpts, offset=0):
    """S2fT audition update on all rows for `steps` steps; best merit per row at offset+checkpoints."""
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    curve = {}
    for s in range(1, steps + 1):
        merits, grads = grad_eval(z)
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        if s - 1 + offset in ckpts:
            curve[s - 1 + offset] = best.copy()
        m, v, step = B.adam_direction(m, v, B.sanitize_grad(grads), s)
        z -= B.audition_lr(s, steps) * step
    merits, _ = grad_eval(z)
    better = merits < best
    best[better], best_z[better] = merits[better], z[better]
    curve[steps + offset] = best.copy()
    return best, best_z, curve


def sweep(a):
    import jax, jax.numpy as jnp
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    res = dict(schema='learn2design.init-sweep.v1', topology_seed=a.topology_seed, library=a.library,
               library_sha256=hashlib.sha256(Path(a.library).read_bytes()).hexdigest(),
               source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), steps=a.steps,
               deep_top=a.deep_top, deep_steps=a.deep_steps, host=socket.gethostname(),
               job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()], start_utc=now())
    obj = dff.make_fast_objective(a.topology_seed, kind='root', max_time=1e9)
    problem = obj._problem
    target = str(obj.problem_spec['params']['topology'])
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    lb, ub = bounds[0], bounds[1]
    bj = jnp.asarray(bounds)

    def f(z):
        loss, aux = problem.objective_function_aux(lb_ub_map(z))
        return loss, (aux['is_feasible'], aux['penalty'])

    def lb_ub_map(z):
        return bj[0] + (bj[1] - bj[0]) * jax.nn.sigmoid(z)

    vg = jax.jit(jax.vmap(jax.value_and_grad(f, has_aux=True)))
    chunk = a.chunk

    def grad_eval(z):
        n, out = len(z), []
        pad = (-n) % chunk
        zz = np.concatenate([z, np.repeat(z[-1:], pad, axis=0)]) if pad else z
        for i in range(0, len(zz), chunk):
            (loss, (feas, pen)), g = vg(jnp.asarray(zz[i:i + chunk]))
            out.append((np.asarray(loss), np.asarray(feas), np.asarray(pen), np.asarray(g)))
        loss, feas, pen, g = (np.concatenate([o[k] for o in out])[:n] for k in range(4))
        return B.merit(loss, feas.astype(bool), pen), g.astype(np.float64)

    library = B.load_library(a.library)
    raw_entries = json.loads(Path(a.library).read_text())['entries']
    orbit = B.own_orbit(target)
    idx = [i for i, e in enumerate(library) if e['topology'] not in orbit]
    if a.max_donors:
        idx = idx[:a.max_donors]
    lib = [library[i] for i in idx]
    X = np.array([B.transplant(e['kv'], keys, lb, ub) for e in lib])
    Z = B.bounded_to_z(X, lb, ub)
    t0 = time.time()
    raw = grad_eval(Z)[0]
    res['compile_and_raw_s'] = time.time() - t0

    # S2fT's own selection on this target (library cap by prior and raw merit, rungs without natives, admit)
    cap = B.library_cap_order([e['prior'] for e in lib], raw, B.LIBRARY_CAP) if len(lib) > B.LIBRARY_CAP \
        else np.arange(len(lib))
    rungs = tuple((max(t - B.N_CHAINS, 0), s) for t, s in B.AUDITION_RUNGS)
    t0 = time.time()
    aud = B.run_audition(Z[cap], 0, grad_eval, lambda: False, rungs)
    chosen = B.admit(aud['best'], [lib[i]['prior'] for i in cap], [lib[i]['topology'] for i in cap],
                     [True] * len(cap), aud['alive'], B.N_CHAINS)
    res['s2ft_audition_s'] = time.time() - t0
    s2ft_aud = {int(cap[j]): float(aud['best'][j]) for j in range(len(cap))}
    s2ft_admit = {int(cap[j]) for j in chosen}

    t0 = time.time()
    best, best_z, curve = adam_run(Z, grad_eval, a.steps, set(CHECKPOINTS))
    res['sweep_s'] = time.time() - t0
    deep = np.argsort(best, kind='stable')[:a.deep_top]
    t0 = time.time()
    dbest, _, dcurve = adam_run(best_z[deep], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
    res['deep_s'] = time.time() - t0
    deep_pos = {int(j): k for k, j in enumerate(deep)}

    in_cap = set(int(c) for c in cap)
    rows = []
    for j, e in enumerate(lib):
        kv = e['kv']
        tokens = {B.property_token(k) for k in kv}
        exact = sum(k in kv for k in keys)
        token_fill = sum((k not in kv) and (B.property_token(k) in tokens) for k in keys)
        row = dict(entry=idx[j], topology=e['topology'], topology_seed=raw_entries[idx[j]].get('topology_seed'),
                   source=raw_entries[idx[j]].get('source'), rotation=raw_entries[idx[j]].get('rotation', 0),
                   donor_loss=e['loss'], prior=e['prior'], hamming=B.hamming(e['topology'], target),
                   exact_frac=exact / len(keys), token_frac=token_fill / len(keys), raw_merit=float(raw[j]),
                   in_cap=j in in_cap, s2ft_audition=s2ft_aud.get(j),
                   s2ft_admitted=j in s2ft_admit,
                   curve={str(c): float(curve[c][j]) for c in sorted(curve)})
        if j in deep_pos:
            row['curve'].update({str(c): float(dcurve[c][deep_pos[j]]) for c in sorted(dcurve)})
        rows.append(row)
    res.update(target=target, n_keys=len(keys), n_donors=len(lib), rows=rows, finished_utc=now())
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)
    s = sorted(r['curve'][str(a.steps)] for r in rows)
    adm = sorted(r['curve'][str(a.steps)] for r in rows if r['s2ft_admitted'])
    print(f"{target}: {len(rows)} donors, best@{a.steps} {s[0]:.4f}, 16th {s[min(15, len(s) - 1)]:.4f}, "
          f"S2fT-admitted best {adm[0] if adm else None}", flush=True)


def oracle(a):
    sw = json.loads(Path(a.sweep).read_text())
    entries = json.loads(Path(a.library).read_text())['entries']
    if hashlib.sha256(Path(a.library).read_bytes()).hexdigest() != sw['library_sha256']:
        sys.exit('library differs from the sweep library')
    final = str(sw['deep_steps'])
    rows = sorted(sw['rows'], key=lambda r: (r['curve'].get(final, np.inf), r['entry']))
    picked, per = [], Counter()
    for r in rows:
        if len(picked) == B.N_CHAINS:
            break
        if per[r['topology']] >= B.PER_TOPOLOGY_CAP or not np.isfinite(r['curve'].get(final, np.inf)):
            continue
        picked.append(r)
        per[r['topology']] += 1
    lib = dict(note=f"oracle library: 16 lowest merit@{final} donors of sweep {sw['topology_seed']}",
               sweep_sha256=hashlib.sha256(Path(a.sweep).read_bytes()).hexdigest(),
               entries=[entries[r['entry']] for r in picked])
    with open(a.out, 'x') as fh:
        json.dump(lib, fh)
    print(f"oracle {sw['topology_seed']}: merits {[round(r['curve'][final], 3) for r in picked]}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='mode', required=True)
    s = sub.add_parser('sweep')
    s.add_argument('--topology-seed', type=int, required=True); s.add_argument('--library', required=True)
    s.add_argument('--out', required=True); s.add_argument('--steps', type=int, default=300)
    s.add_argument('--deep-top', type=int, default=64); s.add_argument('--deep-steps', type=int, default=1500)
    s.add_argument('--chunk', type=int, default=32); s.add_argument('--max-donors', type=int, default=None)
    o = sub.add_parser('oracle')
    o.add_argument('--sweep', required=True); o.add_argument('--library', required=True)
    o.add_argument('--out', required=True)
    a = ap.parse_args()
    sweep(a) if a.mode == 'sweep' else oracle(a)


if __name__ == '__main__':
    main()
