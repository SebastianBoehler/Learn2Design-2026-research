"""Cluster backends and batch routing. Galvani is lab/agentkit/cluster.py; the clusters in project.json `clusters`
(Leonardo, Ferranti) are remote.Remote instances with the same interface. A run's cluster is recorded on its queue
and registry rows ("cluster"; rows without it are Galvani). `route` moves a batch's local-queue rows to another
cluster; a batch that already has jobs is re-planned as a new batch on the target cluster instead, so paired
comparisons never mix clusters.
"""
from . import paths as P

_CACHE = {}


def get(name):
    if name == "galvani":
        from . import cluster as C
        return C
    if name not in P.CLUSTERS:
        raise SystemExit(f"unknown cluster {name}; known: {', '.join(P.ALL_CLUSTERS)}")
    if name not in _CACHE:
        from .remote import Remote
        _CACHE[name] = Remote(name)
    return _CACHE[name]


def of(row):
    return row.get("cluster") or "galvani"


def routes():
    out = {}
    for r in P.read_jsonl(P.ROUTES):
        out[r["batch"]] = r["cluster"]
    return out


def withdrawn():
    return {(r["batch"], r["key"]) for r in P.read_jsonl(P.WITHDRAWN)}


def queued_cluster(row, rt=None):
    """Cluster a local-queue row will be submitted to: the batch's latest route, else the row's own."""
    rt = routes() if rt is None else rt
    return rt.get(row["batch"], of(row))


def state(row, st):
    """Slurm state tuple of a registry row from {cluster: {job: (state, elapsed, node)}}."""
    return st.get(of(row), {}).get(row["job"])


def suffix(cluster):
    return "" if cluster == "galvani" else "-" + P.CLUSTERS[cluster].get("suffix", cluster[:3])


def gpu(cluster):
    return "A100" if cluster == "galvani" else P.CLUSTERS[cluster]["gpu"]


def cap(cluster):
    """(lab pending-or-running share, all-campaign job cap) on an extra cluster."""
    c = P.CLUSTERS[cluster]
    return int(c["lab_max_inflight"]), int(c["user_job_cap"])
