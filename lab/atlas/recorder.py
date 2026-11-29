"""Opt-in evaluation recorder for lab runs (OFF unless a run uses the wrapper from `lab atlas record-wrap`).

What it records, per run, into <out>.rec/ (compressed numpy, columnar):
  evals.npz      every Objective-logged evaluation row: objective time, loss, feasible, log-call index and a 64-bit
                 digest of the raw parameter vector. The Objective already holds these in memory
                 (save_batched_params_history=True in fused_runner); they are written AFTER the run's clock stops.
  reservoir.npz  a uniform reservoir sample (default 2048) of logged parameter vectors, bounded space, float32, plus
                 every record-breaking (best-so-far) design in float64.
  chains.npz     periodic snapshots of S2fTX's parallel rows (every `every` fused dispatches and the last one):
                 objective time, row best merits and row best parameters (raw z, float32). Copied from host arrays the
                 loop has already produced; nothing in the loop's state, rng or Objective is touched.
  meta.json      counts, bytes, and the measured cost: seconds spent in the in-clock hook and in the post-clock dump.
Per-frequency loss vectors are not computed in the run (that would need a second kernel output on every evaluation);
`lab atlas` computes them offline on CPU for stored vectors (lab/atlas/physics.py).

Install before the runner imports run: `install(out_dir)`; it patches fused_runner.finish (post-clock dump) and
S2fTX._after_dispatch (snapshots). Neither changes an argument, a return value or the evaluation sequence.
"""
import hashlib
import json
import time
from pathlib import Path

import numpy as np

STATE = dict(snaps=[], hook_s=0.0, dispatches=0)


def digest(a):
    a = np.ascontiguousarray(np.asarray(a, np.float64))
    return np.frombuffer(b"".join(hashlib.blake2b(r.tobytes(), digest_size=8).digest() for r in a), np.uint64)


def reservoir_indices(n, k, seed=0):
    """Indices of a uniform sample of k of n rows (Algorithm R order-independent equivalent)."""
    if n <= k:
        return np.arange(n)
    return np.sort(np.random.default_rng(seed).choice(n, k, replace=False))


def snapshot_hook(orig, every, clock):
    def _after_dispatch(self, state, before, live):
        out = orig(self, state, before, live)
        t0 = time.perf_counter()
        STATE["dispatches"] += 1
        if STATE["dispatches"] % every == 0:
            STATE["snaps"].append((clock(self), np.array(out[3], np.float64), np.array(out[4], np.float32),
                                   np.array(live, bool)))
        STATE["last"] = (clock(self), out[3], out[4], live)
        STATE["hook_s"] += time.perf_counter() - t0
        return out
    return _after_dispatch


def _clock(alg):
    obj = getattr(alg, "obj", None)
    return float(obj.time_elapsed) if obj is not None else float("nan")


def dump(objective, rec_dir, k=2048, seed=0):
    """Write evals/reservoir/chains/meta from the Objective's in-memory histories (call after the clock stops)."""
    t0 = time.perf_counter()
    rec = Path(rec_dir)
    rec.mkdir(parents=True, exist_ok=True)
    T = getattr(objective, "time_steps_history", None)
    T = np.asarray(objective.time_steps if T is None else T, float)
    L, F, P = objective.loss_history, objective.is_feasible_history, objective.params_history
    ts, ls, fs, calls, rows = [], [], [], [], []
    for i in range(min(len(T), len(L), len(P))):
        p = np.asarray(P[i], np.float64)
        p = p[None] if p.ndim == 1 else p
        l = np.atleast_1d(np.asarray(L[i], np.float64))
        f = np.atleast_1d(np.asarray(F[i], bool)) if F[i] is not None else np.zeros(len(l), bool)
        if len(l) != len(p):
            continue
        ts.append(np.full(len(l), T[i]))
        ls.append(l)
        fs.append(f if len(f) == len(l) else np.zeros(len(l), bool))
        calls.append(np.full(len(l), i, np.int32))
        rows.append(p)
    n = sum(len(x) for x in ls)
    meta = dict(evals=n, hook_seconds=STATE["hook_s"], dispatches=STATE["dispatches"], snapshots=len(STATE["snaps"]))
    if n:
        X = np.concatenate(rows)
        t, l, f = np.concatenate(ts), np.concatenate(ls), np.concatenate(fs)
        np.savez_compressed(rec / "evals.npz", t=t.astype(np.float32), loss=l.astype(np.float32), feasible=f,
                            call=np.concatenate(calls), digest=digest(X))
        idx = reservoir_indices(n, k, seed)
        ok = np.where(f & np.isfinite(l), l, np.inf)
        rb = np.flatnonzero(ok < np.minimum.accumulate(np.r_[np.inf, ok[:-1]]))  # record-breaking rows
        bmap = getattr(objective, "_map_unbounded_to_bounded", None)
        bound = (lambda z: np.asarray(bmap(z), np.float64)) if bmap else (lambda z: z)
        import jax.numpy as jnp
        np.savez_compressed(rec / "reservoir.npz", idx=idx, x=bound(jnp.asarray(X[idx])).astype(np.float32),
                            loss=l[idx], feasible=f[idx], best_idx=rb, best_x=bound(jnp.asarray(X[rb])),
                            best_loss=l[rb], best_t=t[rb])
    snaps = list(STATE["snaps"])
    if "last" in STATE:
        tl, m, z, live = STATE["last"]
        snaps.append((tl, np.array(m, np.float64), np.array(z, np.float32), np.array(live, bool)))
    if snaps:  # S2fTX doubles its rows at the solo fork: pad every snapshot to the widest (NaN / False)
        R = max(len(s[1]) for s in snaps)

        def pad(a, fill):
            out = np.full((R,) + a.shape[1:], fill, a.dtype)
            out[:len(a)] = a
            return out
        np.savez_compressed(rec / "chains.npz", t=np.array([s[0] for s in snaps]),
                            rows=np.array([len(s[1]) for s in snaps]), merit=np.stack([pad(s[1], np.nan) for s in snaps]),
                            z=np.stack([pad(s[2], np.nan) for s in snaps]), live=np.stack([pad(s[3], False) for s in snaps]))
    meta["dump_seconds"] = time.perf_counter() - t0
    meta["bytes"] = {p.name: p.stat().st_size for p in sorted(rec.glob("*.npz"))}
    (rec / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def install(out_dir, every=16, k=2048, seed=0):
    """Patch the run path in this process. out_dir: the run's --out directory (records go to <out>.rec/)."""
    import fused_runner as FR
    import s2ftx
    rec = Path(str(out_dir).rstrip("/") + ".rec")
    s2ftx.S2fTX._after_dispatch = snapshot_hook(s2ftx.S2fTX._after_dispatch, every, _clock)
    orig = FR.finish

    def finish(res, objective, algorithm, error, t0, a, out):
        try:
            return orig(res, objective, algorithm, error, t0, a, out)
        finally:  # result.json is written first; the recorder never changes it
            try:
                m = dump(objective, rec, k, seed)
                print(f"recorder: {m['evals']} evals, {m['snapshots']} snapshots, hook {m['hook_seconds']:.3f} s, "
                      f"dump {m['dump_seconds']:.1f} s, bytes {sum(m['bytes'].values())}", flush=True)
            except Exception as e:  # noqa: BLE001  (a recorder failure must not fail the run)
                rec.mkdir(parents=True, exist_ok=True)
                (rec / "error.txt").write_text(f"{type(e).__name__}: {e}")
    FR.finish = finish
    return rec
