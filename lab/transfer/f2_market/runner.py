"""F2 runner: one (instance, arm, optimizer seed) at a fixed evaluation budget -> result.json.

    python runner.py --instance 1000 --arm donor --seed 1 --budget 40000 --archive data/archive.jsonl \
        --refs data/refs --out runs/donor-1000-1

result.json: arm, instance, seed, budget, evals, best (z), best_train (in-sample loss), best_test /
best_test_skill (out-of-sample), ref_* (reference optimum), curve (evals, sec, best_train, skill_test),
lock (skill >= LOCK at the end), evals_to_lock (first checkpoint at or above LOCK), source hashes.
"""
import argparse
import hashlib
import json
import os
import platform
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import jax  # noqa: E402

import arms  # noqa: E402
import market as mk  # noqa: E402
import optim as op  # noqa: E402
import reference as rf  # noqa: E402

LOCK = 0.85          # predeclared lock threshold on out-of-sample skill (protocol 2026-10-20)
SOURCES = ("market.py", "optim.py", "reference.py", "arms.py", "runner.py")


def source_sha():
    h = hashlib.sha256()
    for f in SOURCES:
        h.update(open(os.path.join(HERE, f), "rb").read())
    return h.hexdigest()[:16]


def family_from(jitter):
    return None if jitter is None else dict(mk.FAMILY, jitter=float(jitter))


def evals_to(curve, thr):
    for c in curve:
        if c["skill_test"] >= thr:
            return c["evals"], c["sec"]
    return None, None


def run(instance, arm, seed, budget, chains=16, archive=None, refs=None, n_cand=64, ckpt=1000, lr0=0.05,
        family=None, ref_steps=1500, depth=False):
    t0 = time.time()
    inst = mk.draw_instance(instance, family or mk.FAMILY)
    data = rf.datasets(inst)
    obj = rf.objectives(inst, data)
    ref = rf.load_or_make(inst, obj, refs, ref_steps)
    eng = op.Engine(obj["train"], obj["test"], ref["ref_test"], budget, lr0=lr0, ckpt=ckpt)
    rows = arms.load_archive(archive, exclude=instance) if arm in ("donor", "shuffled") else None
    rng = np.random.default_rng([instance, seed, arms.ARMS.index(arm)])
    meta = arms.run_arm(arm, eng, rng, chains, rows, n_cand, shuffle_seed=seed, depth=depth)
    res = eng.result()
    e_lock, s_lock = evals_to(res["curve"], LOCK)
    res.update(meta, instance=instance, seed=seed, budget=budget, lr0=lr0, lock_threshold=LOCK,
               lock=res["best_test_skill"] >= LOCK, evals_to_lock=e_lock, sec_to_lock=s_lock,
               best_test=res["best_test_skill"] * ref["ref_test"],
               delay_recovery=mk.delay_recovery(res["best"], inst),
               ceiling_skill=ref["ceiling_test"] / ref["ref_test"],
               in_out_gap=res["best_train"] - res["best_test_skill"] * ref["ref_test"],
               ref_test=ref["ref_test"], ref_train=ref["ref_train"], ref_pop=ref["ref_pop"],
               horizon=inst["horizon"], family=inst["family"], archive=archive,
               archive_sha=hashlib.sha256(open(archive, "rb").read()).hexdigest()[:16] if archive else None,
               source_sha=source_sha(), jax=jax.__version__, backend=jax.default_backend(),
               host=platform.node(), wall=round(time.time() - t0, 2))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instance", type=int, required=True)
    ap.add_argument("--arm", choices=arms.ARMS, required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--budget", type=int, default=40000)
    ap.add_argument("--chains", type=int, default=16)
    ap.add_argument("--n-cand", type=int, default=64)
    ap.add_argument("--archive")
    ap.add_argument("--refs", default=os.path.join(HERE, "data", "refs"))
    ap.add_argument("--ckpt", type=int, default=1000)
    ap.add_argument("--jitter", type=float, default=None, help="family delay jitter (default: FAMILY)")
    ap.add_argument("--depth", action="store_true", help="depth stages (commit at 0.33, leader + annealing copy at 0.75)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.arm in ("donor", "shuffled") and not a.archive:
        ap.error("--archive is required for donor and shuffled arms")
    res = run(a.instance, a.arm, a.seed, a.budget, a.chains, a.archive, a.refs, a.n_cand, a.ckpt,
              family=family_from(a.jitter), depth=a.depth)
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "result.json"), "w"))
    print(json.dumps({k: res[k] for k in ("arm", "instance", "seed", "evals", "best_train", "best_test_skill",
                                          "lock", "evals_to_lock", "delay_recovery", "wall")}))


if __name__ == "__main__":
    main()
