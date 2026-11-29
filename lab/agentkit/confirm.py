"""`lab confirm`: the held-out stage on fresh set 4 (10 topologies x seeds 1, 2, 1,800 s) — costly on purpose.

* Only after a screen: the node needs a recorded screen score with d < 0 (or --force with a logged reason).
* At most MAX_CONFIRMS_PER_IDEA confirm requests per node, each logged in the tree before anything is submitted.
* BASE's confirm batch is shared by every node and submitted once.
* `--read` scores the confirm batch and logs the read; a confirmed node needs one read confirm.
Every confirm request on any node spends the same holdout, so the tree shows the total count next to each read.
"""
from . import backends as BK
from . import ideas as I
from . import paths as P
from . import runs as RU
from . import score as SC


def _batches(idea, stage="confirm", cluster=None):
    return [b for b, rs in RU.batches().items() if rs[0]["idea"] == idea and rs[0]["stage"] == stage
            and (cluster is None or (BK.of(rs[0]) if rs[0].get("job") else BK.queued_cluster(rs[0])) == cluster)]


def total_requests():
    return sum(1 for n in I.nodes().values() for c in n["confirms"] if c["action"] == "request")


def request(idea, reason, method=None, kind="search", force=False, dry=False, cluster="galvani"):
    """BASE's confirm batch is shared per cluster (pairs never cross clusters)."""
    ns = I.nodes()
    if idea not in ns or idea == "i000":
        raise SystemExit("confirm a proposed node (not BASE)")
    n = ns[idea]
    used = sum(1 for c in n["confirms"] if c["action"] == "request")
    if used >= P.MAX_CONFIRMS_PER_IDEA:
        raise SystemExit(f"refused: {idea} already used {used}/{P.MAX_CONFIRMS_PER_IDEA} confirm calls")
    scr = I.last_score(n, "screen")
    if not force and (not scr or scr.get("d") is None or scr["d"] >= 0):
        raise SystemExit("refused: no screen score with d < 0 recorded for this node (`lab score <batch> --record`); "
                         "use --force with --reason only for a deliberate exception")
    if not reason.strip():
        raise SystemExit("a confirm call needs --reason (why the screen is convincing)")
    if dry:
        return dict(idea=idea, would_use=f"{used + 1}/{P.MAX_CONFIRMS_PER_IDEA}", total_requests=total_requests() + 1,
                    cluster=cluster, base_exists=bool(_batches("i000", cluster=cluster)))
    I.record_confirm(idea, "request", None, ("FORCED: " if force else "") + reason + f" [cluster {cluster}]")
    out = dict(idea=idea, calls_used=f"{used + 1}/{P.MAX_CONFIRMS_PER_IDEA}", total_requests=total_requests(),
               cluster=cluster)
    if not _batches("i000", cluster=cluster):
        out["base"] = RU.submit("i000", stage="confirm", _confirm_ok=True, cluster=cluster)
    out["method"] = RU.submit(idea, method=method, kind=kind, stage="confirm", _confirm_ok=True, cluster=cluster)
    I.record_confirm(idea, "submitted", out["method"]["batch"], reason)
    return out


def read(idea, at_s=None):
    bs = _batches(idea)
    if not bs:
        raise SystemExit(f"{idea} has no confirm batch")
    b = bs[-1]
    st = RU.status(batch=b)[b]
    if not st["done"]:
        raise SystemExit(f"{b} not finished: {st['states']}")
    RU.pull(batch=b)
    cl = SC.batch_rows(b)[0]
    for base in _batches("i000", cluster=cl):
        RU.pull(batch=base)
    r = SC.score(b, at_s)
    r["total_confirm_requests"] = total_requests()
    hz = "" if r["horizon_s"] == r["budget"] else f"@{r['horizon_s']}"
    I.record_confirm(idea, "read", b, f"{cl}{hz}: d={r['d']} ci={r['ci']} verdict={r['verdict']}")
    I.record_result(idea, "confirm" + hz, b, _short(r))
    return r


def _short(r):
    return {k: r.get(k) for k in ("d", "ci", "se", "z", "verdict", "n_topologies", "deeper")}
