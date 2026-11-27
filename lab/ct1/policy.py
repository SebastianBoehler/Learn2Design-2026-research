"""CT1 commit policies and the lineage archive (pure numpy; no engine).

A policy is asked at each commit check whether to hand the run to the fused refinement. `rows` are S2fTX's commit
rows (up to R distinct locked lineages, merit < 0, RMS u-distance >= LINEAGE_MIN_U), so a policy only changes WHEN the
run commits, never WHAT it commits.
"""
import numpy as np

LINEAGE_MIN_U = 0.05  # s2ft_base.LINEAGE_MIN_U
POLICIES = ("ctl", "thr", "rel", "never", "global")


def sigmoid(z):
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(-np.abs(z))
    return np.where(z >= 0, 1.0 / (1.0 + e), e / (1.0 + e))


def distinct_locked(best, best_z, k, min_u=LINEAGE_MIN_U):
    """Same rule as s2ft_base.commit_rows: up to k locked rows by merit, pairwise RMS u-distance >= min_u."""
    u = sigmoid(best_z)
    keep = []
    for i in np.argsort(best, kind="stable"):
        if len(keep) == k or not best[i] < 0.0:
            break
        if all(np.sqrt(np.mean((u[i] - u[j]) ** 2)) >= min_u for j in keep):
            keep.append(int(i))
    return keep


def lead(best, best_z, min_u=LINEAGE_MIN_U):
    """Margin of the best locked lineage over the third-best distinct locked lineage; a missing third lineage counts
    at the locking boundary (merit 0). None when nothing is locked."""
    rows = distinct_locked(best, best_z, 3, min_u)
    if not rows:
        return None
    third = float(best[rows[2]]) if len(rows) >= 3 else 0.0
    return third - float(best[rows[0]])


def lead_from_log(merits):
    """lead() from the merits an S2fTX 'commit check' log line lists (its distinct locked rows, best first)."""
    if not merits:
        return None
    third = merits[2] if len(merits) >= 3 else 0.0
    return third - merits[0]


def should_commit(policy, rows, best, lead_value, final, threshold=None, margin=None):
    """Commit now? `final` is True at the last commit check (S2fT's 0.58), where every policy but `never` falls back
    to the current rule (commit if anything is locked)."""
    if policy not in POLICIES:
        raise ValueError(policy)
    if policy == "never" or not rows:
        return False
    if policy == "ctl" or final:
        return True
    if policy in ("thr", "global"):
        return float(best[rows[0]]) < threshold
    return lead_value is not None and lead_value >= margin


class LineageArchive:
    """Distinct locked lineages seen so far (best points in u, RMS distance >= min_u). A point within min_u of a member
    replaces it when better; otherwise it opens a new lineage. Size = basins visited (lower bound, sampled)."""

    def __init__(self, min_u=LINEAGE_MIN_U, cap=4096):
        self.min_u, self.cap = min_u, cap
        self.U, self.M = None, np.zeros(0)

    def __len__(self):
        return len(self.M)

    def update(self, best, best_z):
        best = np.asarray(best, float)
        idx = np.flatnonzero(best < 0.0)
        if not len(idx):
            return
        U = sigmoid(np.asarray(best_z, float)[idx])
        for u, m in zip(U, best[idx]):
            if self.U is None:
                self.U, self.M = u[None].copy(), np.array([m])
                continue
            d = np.sqrt(np.mean((self.U - u) ** 2, axis=1))
            j = int(np.argmin(d))
            if d[j] < self.min_u:
                if m < self.M[j]:
                    self.U[j], self.M[j] = u, m
            elif len(self.M) < self.cap:
                self.U, self.M = np.vstack([self.U, u]), np.append(self.M, m)

    def summary(self):
        m = np.sort(self.M)
        return dict(lineages=len(m), below_m03=int(np.sum(m < -0.3)), below_m05=int(np.sum(m < -0.5)),
                    best=None if not len(m) else float(m[0]))
