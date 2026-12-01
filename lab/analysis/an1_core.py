"""AN1 core: design features for maps, valley labels by the `lab basins` share criterion, PCA and classical MDS.

Representations of one design (same topology):
  unit     u = (x - lb) / (ub - lb), the coordinates `lab explore --design` and CT1's hand-over use.
  physics  reflectivity -> logit / 27.6 (±1 at the generator bounds); tunings and angles -> cos, sin of 2θ (period
           180°, so ±360° and 0° coincide); mass, length -> log10 scaled to [0, 1]; power, db -> unit.
  share    hard-side carrier-power shares per component (ST1 diagnostics); distance 1 - overlap, the valley metric.
"""
import json

import numpy as np

from lab.agentkit import basins as BS
from lab.agentkit import design as D
from lab.agentkit import paths as P

LOGIT_MAX = 27.631  # logit(1 - 1e-12)


def topology(seed):
    for line in open(P.DATA / "atlas" / "topologies.jsonl"):
        r = json.loads(line)
        if r.get("topology_seed") == seed:
            return r
    raise KeyError(seed)


def kinds(keys):
    out = []
    for k in keys:
        s = k.rsplit("|", 1)[-1].strip("'\"[] ")
        out.append(s.split(",")[-1].strip(" '\"") if "," in s else s)
    return out


def physics_features(X, keys, bounds):
    X = np.atleast_2d(np.asarray(X, float))
    lb, ub = np.asarray(bounds[0], float), np.asarray(bounds[1], float)
    cols = []
    for j, kd in enumerate(kinds(keys)):
        x = X[:, j]
        if kd == "reflectivity":
            r = np.clip(x, 1e-12, 1 - 1e-12)
            cols.append(np.log(r / (1 - r)) / LOGIT_MAX)
        elif kd in ("tuning", "angle"):
            a = np.deg2rad(2 * x)
            cols += [np.cos(a) / np.sqrt(2), np.sin(a) / np.sqrt(2)]
        elif kd in ("mass", "length") and lb[j] > 0:
            cols.append((np.log10(x) - np.log10(lb[j])) / (np.log10(ub[j]) - np.log10(lb[j])))
        else:
            cols.append((x - lb[j]) / max(ub[j] - lb[j], 1e-300))
    return np.stack(cols, 1)


def unit_features(X, bounds):
    return np.stack([D.unit(x, np.asarray(bounds)) for x in np.atleast_2d(X)])


SHARE_CACHE = P.CAMPAIGN_DATA / "an1-20261201" / "share-cache"  # an1_share: power shares only


def diag(e):
    k = D.diag_key(e)
    for p in (P.DIAG / f"{k}.json", SHARE_CACHE / f"{k}.json"):
        if p.exists():
            return json.loads(p.read_text())
    return None


def share_vectors(diags):
    """Rows of hard-side power shares over the union of components; None diags give NaN rows."""
    comps = sorted({c for g in diags if g for c, _ in g.get("hard_MW") or []})
    idx = {c: i for i, c in enumerate(comps)}
    S = np.full((len(diags), len(comps)), np.nan)
    for i, g in enumerate(diags):
        if not g:
            continue
        S[i] = 0
        h = dict(g.get("hard_MW") or [])
        tot = sum(h.values())
        for c, v in h.items():
            S[i, idx[c]] = v / tot if tot else 0
    return S, comps


def share_distance(S):
    """1 - overlap (sum of elementwise minima of share vectors); NaN rows give NaN."""
    n = len(S)
    Dm = np.full((n, n), np.nan)
    for i in range(n):
        Dm[i] = 1 - np.minimum(S[i][None], S).sum(1)
    return Dm


def valleys(order_loss, Dm, cut=BS.SHARE_CUT):
    """Greedy valley labels: walk designs from deepest to shallowest; each joins the first representative it shares
    a valley with (overlap >= cut), else founds a new valley. Valley 0 is the deepest. NaN rows get -1."""
    lab = np.full(len(order_loss), -1)
    reps = []
    for i in np.argsort(order_loss):
        if np.isnan(Dm[i, i]):
            continue
        for v, r in enumerate(reps):
            if 1 - Dm[i, r] >= cut:
                lab[i] = v
                break
        else:
            reps.append(i)
            lab[i] = len(reps) - 1
    return lab, reps


def pca(F, fit_rows=None, k=2):
    F = np.asarray(F, float)
    A = F if fit_rows is None else F[fit_rows]
    mu = A.mean(0)
    _, s, Vt = np.linalg.svd(A - mu, full_matrices=False)
    ev = s ** 2 / max((s ** 2).sum(), 1e-300)
    return (F - mu) @ Vt[:k].T, ev[:k]


def mds(Dm, k=2):
    """Classical (Torgerson) MDS of a distance matrix; returns coordinates and the positive-eigenvalue share."""
    n = len(Dm)
    J = np.eye(n) - 1.0 / n
    B = -0.5 * J @ (Dm ** 2) @ J
    w, V = np.linalg.eigh(B)
    o = np.argsort(w)[::-1]
    w, V = w[o], V[:, o]
    pos = w[w > 0]
    return V[:, :k] * np.sqrt(np.maximum(w[:k], 0)), w[:k] / max(pos.sum(), 1e-300)


def knn_depth(Dm, loss, k=3):
    """Spearman rank correlation between each design's loss and the mean loss of its k nearest other designs
    (how well location in a representation predicts depth)."""
    loss = np.asarray(loss, float)
    pred = []
    for i in range(len(loss)):
        d = Dm[i].copy()
        d[i] = np.inf
        pred.append(loss[np.argsort(d)[:k]].mean())
    return spearman(loss, np.array(pred))


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])
