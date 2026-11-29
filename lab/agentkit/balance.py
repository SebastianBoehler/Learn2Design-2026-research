"""Auto-balance of the local queue across clusters (owner, Nov 29: keep every cluster's slots full).

Before each pump, an idea batch whose runs are all still local, that has no explicit route and whose cluster has no
room is routed whole to the cluster with the most room that already holds a matching BASE control (same stage,
budget, recorder setting and keys; on Galvani the HX5 screen reference counts for the unrecorded screen). The move is
logged in routes.jsonl like `lab run route`. BASE batches never move: they define where a control exists. A batch
is never split across clusters, so paired scores stay within one cluster.
"""
from . import backends as BK
from . import ideas as I
from . import paths as P
from . import recording as REC

AUTHOR = "lab auto-balance"


def has_control(cluster, stage, budget, record, keys, batches, gone):
    if cluster == "galvani" and not record and stage == P.NOISE["stage"] and int(budget) == int(P.NOISE["budget"]):
        return True
    have = set()
    for rs in batches.values():
        for r in rs:
            if (r["idea"] == "i000" and r["stage"] == stage and int(r["budget"]) == int(budget)
                    and REC.of(r) == record and (r["batch"], r["key"]) not in gone
                    and (BK.of(r) if r.get("job") else BK.queued_cluster(r)) == cluster):
                have.add(r["key"])
    return set(keys) <= have


def candidates(queued, batches):
    """Clusters (besides each batch's own) that hold a matching BASE for some movable batch; only these need a
    scheduler query for balancing."""
    rt, gone, out, seen = BK.routes(), BK.withdrawn(), set(), {}
    for r in queued:
        seen.setdefault(r["batch"], []).append(r)
    for b, rs in seen.items():
        if rs[0]["idea"] == "i000" or b in rt:
            continue
        here = BK.queued_cluster(rs[0], rt)
        for c in P.ALL_CLUSTERS:
            if c != here and c not in out and has_control(c, rs[0]["stage"], rs[0]["budget"], REC.of(rs[0]),
                                                        [x["key"] for x in rs], batches, gone):
                out.add(c)
    return out


def plan(queued, rooms, batches):
    """Route eligible batches (appends to routes.jsonl); returns {batch: (from, to)}. `rooms` is decremented in place
    by what each cluster is about to take."""
    rt, gone = BK.routes(), BK.withdrawn()
    order, rows = [], {}
    for r in queued:
        if r["batch"] not in rows:
            order.append(r["batch"])
        rows.setdefault(r["batch"], []).append(r)
    moved = {}
    for b in order:
        rs = rows[b]
        here = BK.queued_cluster(rs[0], rt)
        whole = len(rs) == len([x for x in batches.get(b, rs) if (x["batch"], x["key"]) not in gone])
        if rs[0]["idea"] == "i000" or b in rt or not whole or rooms.get(here, 0) > 0:
            rooms[here] = max(0, rooms.get(here, 0) - len(rs))
            continue
        keys = [r["key"] for r in rs]
        stage, budget, record = rs[0]["stage"], rs[0]["budget"], REC.of(rs[0])
        ok = [c for c, room in rooms.items() if c != here and room > 0
              and has_control(c, stage, budget, record, keys, batches, gone)]
        if not ok:
            continue
        to = max(ok, key=lambda c: rooms[c])
        P.append_jsonl(P.ROUTES, dict(batch=b, cluster=to, t=I.now(), author=AUTHOR,
                                      reason=f"auto-balance: {here} has no room; {to} has room {rooms[to]} and an "
                                      f"on-cluster BASE for {stage} {budget} s record={record}"))
        rooms[to] = max(0, rooms[to] - len(rs))
        moved[b] = (here, to)
    return moved
