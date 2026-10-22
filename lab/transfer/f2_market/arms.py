"""The four F2 arms at equal evaluation budget, and the donor-library helpers.

cold      B random chains, parallel Adam for the whole budget (no audition).
restarts  n_cand random starts -> screen -> successive-halving audition -> B chains of parallel Adam.
donor     the same pipeline with the archive's solved parameter vectors as candidates (target excluded).
shuffled  the same with every donor's values permuted among its coordinates of the same property
          (marginals per property kept, the slot structure destroyed).
"""
import json

import numpy as np

import market as mk
import optim as op

ARMS = ("cold", "restarts", "donor", "shuffled")
GROUPS = [slice(i * mk.NSLOT, (i + 1) * mk.NSLOT) for i in range(3)] + \
         [slice(3 * mk.NSLOT + i * mk.A, 3 * mk.NSLOT + (i + 1) * mk.A) for i in range(3)]


def load_archive(path, exclude=None, max_loss=None):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    rows = [r for r in rows if r["instance_seed"] != exclude and np.isfinite(r["best_train"])]
    if max_loss is not None:
        rows = [r for r in rows if r["best_train"] <= max_loss]
    return rows


def shuffle_donors(Z, seed):
    rng = np.random.default_rng(seed)
    out = np.array(Z, copy=True)
    for row in out:
        for g in GROUPS:
            row[g] = row[g][rng.permutation(row[g].shape[0])]
    return out


def candidates(arm, rng, archive_rows, n_cand, shuffle_seed):
    if arm == "restarts":
        return mk.random_init(rng, n_cand)
    Z = np.asarray([r["best"] for r in archive_rows], np.float32)
    if arm == "shuffled":
        Z = shuffle_donors(Z, shuffle_seed)
    return Z


def finish(eng, state, chains, depth, meta):
    """Refinement after the starts: plain parallel Adam, or the depth stages (commit, leader + annealing copy)."""
    if depth:
        _, meta["depth"] = op.refine_depth(eng, state, chains)
    else:
        op.refine(eng, state, chains)
    return meta


def run_arm(arm, eng, rng, chains, archive_rows=None, n_cand=None, shuffle_seed=0, rounds=((4, 25), (2, 50)),
            depth=False):
    """Spend eng.budget evaluations with `arm`; returns run metadata (the engine holds the results). depth=True
    replaces the final parallel-Adam phase by the depth stages; the starts and audition are unchanged."""
    meta = dict(arm=arm, chains=chains, depth=bool(depth))
    if arm == "cold":
        return finish(eng, (mk.random_init(rng, chains), None), chains, depth, meta)
    if arm in ("donor", "shuffled"):
        n_cand = len(archive_rows)
        meta["donors"] = [r["instance_seed"] for r in archive_rows]
    cands = candidates(arm, rng, archive_rows, n_cand, shuffle_seed)
    meta.update(n_cand=int(len(cands)), rounds=[list(r) for r in rounds])
    state = op.audition(eng, cands, chains, rounds)
    meta["audition_evals"] = eng.evals
    return finish(eng, state, chains, depth, meta)
