"""`lab confirm`: the held-out stage on fresh set 4 (10 topologies x seeds 1, 2, 1,800 s) — costly on purpose.

* Only after a screen that passes the gate (gate.py, owner decision Dec 1): deeper than BASE beyond noise at 1,200 s,
  or level there with a recorded `lab basins` split whose valley changes lean deeper beyond the null (or --force with a
  logged reason). A gain seen only at the 300-s filter does not qualify.
* At most MAX_CONFIRMS_PER_IDEA confirm requests per node, each logged in the tree before anything is submitted. The
  method is checked first (a dry submit with the node's recorded kind), so a call refused before submission is not
  logged and does not count; a request whose submission then fails is logged as withdrawn and does not count either.
* BASE's confirm batch is shared by every node and submitted once.
* `--read` scores the confirm batch at 1,800 s (primary) with 1,200 s and 300 s beside it and logs the read; a
  confirmed node needs one read confirm. Four hours is only for finalists, with two draws per case (GX1).
Every confirm request on any node spends the same holdout, so the tree shows the total count next to each read.
"""
from . import backends as BK
from . import gate as G
from . import ideas as I
from . import paths as P
from . import runs as RU
from . import score as SC


def _batches(idea, stage="confirm", cluster=None):
    return [b for b, rs in RU.batches().items() if rs[0]["idea"] == idea and rs[0]["stage"] == stage
            and (cluster is None or (BK.of(rs[0]) if rs[0].get("job") else BK.queued_cluster(rs[0])) == cluster)]


def used_calls(n):
    """Confirm calls that count against the limit: requests minus requests withdrawn because submission failed."""
    return sum((c["action"] == "request") - (c["action"] == "withdrawn") for c in n["confirms"])


def total_requests():
    return sum(used_calls(n) for n in I.nodes().values())


def request(idea, reason, method=None, kind=None, force=False, dry=False, cluster="galvani"):
    """BASE's confirm batch is shared per cluster (pairs never cross clusters)."""
    ns = I.nodes()
    if idea not in ns or idea == "i000":
        raise SystemExit("confirm a proposed node (not BASE)")
    n = ns[idea]
    used = used_calls(n)
    kind = kind or n.get("kind") or "search"  # a runner node confirms as a runner
    if used >= P.MAX_CONFIRMS_PER_IDEA:
        raise SystemExit(f"refused: {idea} already used {used}/{P.MAX_CONFIRMS_PER_IDEA} confirm calls")
    g = G.node(n, "screen")
    if not force and g["gate"] != "pass":
        raise SystemExit(f"refused: the screen gate is {g['gate']} ({g['why'] or 'no screen score recorded'}"
                         f"{'; early-polish-only' if g['label'] else ''}). Record `lab score <batch> --record` and, "
                         "when level at 1,200 s, `lab basins <batch> --record`; use --force with --reason only for a "
                         "deliberate exception")
    if not reason.strip():
        raise SystemExit("a confirm call needs --reason (why the screen is convincing)")
    pre = RU.submit(idea, method=method, kind=kind, stage="confirm", _confirm_ok=True, cluster=cluster, dry=True)
    if dry:
        return dict(idea=idea, gate=g, kind=kind, method=pre["method"], would_use=f"{used + 1}/{P.MAX_CONFIRMS_PER_IDEA}", total_requests=total_requests() + 1,
                    cluster=cluster, base_exists=bool(_batches("i000", cluster=cluster)))
    I.record_confirm(idea, "request", None, ("FORCED: " if force else "") + reason + f" [cluster {cluster}]")
    out = dict(idea=idea, calls_used=f"{used + 1}/{P.MAX_CONFIRMS_PER_IDEA}", total_requests=total_requests(),
               cluster=cluster)
    if not _batches("i000", cluster=cluster):
        out["base"] = RU.submit("i000", stage="confirm", _confirm_ok=True, cluster=cluster)
    try:
        out["method"] = RU.submit(idea, method=method, kind=kind, stage="confirm", _confirm_ok=True, cluster=cluster)
    except (SystemExit, Exception) as e:
        I.record_confirm(idea, "withdrawn", None, f"submission failed, call not counted: {str(e)[:300]}")
        raise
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
    r = SC.score(b, at_s) if at_s is not None else SC.score_horizons(b)
    r["total_confirm_requests"] = total_requests()
    hz = "" if r["horizon_s"] == r["budget"] else f"@{r['horizon_s']}"
    for x in reversed(list((r.get("horizons") or {}).values())):  # secondary first, primary last
        I.record_result(idea, f"confirm@{x['horizon_s']}", b, _short(x))
    I.record_confirm(idea, "read", b, f"{cl}{hz}: d={r['d']} ci={r['ci']} verdict={r['verdict']}")
    I.record_result(idea, "confirm" + hz, b, _short(r))
    return r


def _short(r):
    return {k: r.get(k) for k in ("d", "ci", "se", "z", "verdict", "n_topologies", "deeper")}
