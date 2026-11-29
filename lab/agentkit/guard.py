"""Guardrails checked before anything reaches a cluster. Each check raises SystemExit with a plain reason."""
from . import paths as P


def name_ok(name):
    if any(p.lower() in name.lower() for p in P.PROTECTED):
        raise SystemExit(f"refused: job name {name!r} contains a protected fragment {P.PROTECTED}")
    return name


def leonardo_account(acct):
    if acct in P.FORBIDDEN_ACCOUNTS or acct != P.LEONARDO_ACCOUNT:
        raise SystemExit(f"refused: Leonardo account must be {P.LEONARDO_ACCOUNT} (never {P.FORBIDDEN_ACCOUNTS})")
    return acct


def galvani_room(occupied, lab_inflight):
    """How many more lab jobs may enter Slurm now. occupied = our running Galvani jobs (all campaigns) + lab jobs
    pending in Slurm; it must stay <= GALVANI_CAP, and this toolkit's pending-or-running jobs <= LAB_MAX."""
    return max(0, min(P.GALVANI_CAP - occupied, P.LAB_MAX - lab_inflight))


def own_jobs(jids, registry_jids):
    stray = sorted(set(jids) - set(registry_jids))
    if stray:
        raise SystemExit(f"refused: job IDs {stray} are not in the lab registry; the toolkit only touches its own jobs")
    return jids


def cluster_room(lab_live, our_jobs, lab_cap, user_cap):
    """Room on an extra cluster: this toolkit's pending-or-running jobs <= lab_cap and all our jobs on that cluster
    (every campaign, running or pending) <= user_cap."""
    return max(0, min(lab_cap - lab_live, user_cap - our_jobs))
