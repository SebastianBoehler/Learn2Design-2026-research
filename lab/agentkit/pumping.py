"""Queue pumping per cluster, cluster identity checks and batch routing (`lab run route`). Split from runs.py; runs
re-exports these names. Each cluster is pumped within its own caps; a cluster whose query fails is skipped (and
reported) when the caller passes an `errors` dict.
"""
import time

from . import backends as BK
from . import balance as BAL
from . import guard
from . import ideas as I
from . import paths as P
from . import runs as RU


def checked_identity(cluster):
    B = BK.get(cluster)
    src = B.identity()
    why = ([f"sources differ: {src['differences']}"] if src["differences"] else []) if cluster == "galvani" \
        else B.problems(src)
    if why:
        raise SystemExit(f"{cluster} refused: {'; '.join(why)}; run `lab run setup --cluster {cluster}`")
    return src


def route(batch, cluster, reason):
    """Send a batch's local-queue rows to another cluster. A batch with jobs already in Slurm is re-planned: a new
    batch with every key goes to the target cluster and the old batch's remaining local rows are withdrawn (its
    submitted jobs are left alone), so no batch mixes clusters."""
    BK.get(cluster)
    if not reason:
        raise SystemExit("give a --reason")
    bs = RU.batches()
    if batch not in bs:
        raise SystemExit(f"no batch {batch}")
    rows = bs[batch]
    sent = [r for r in rows if r.get("job")]
    waiting = [r for r in RU.queued() if r["batch"] == batch]
    if not waiting:
        raise SystemExit(f"{batch} has nothing in the local queue")
    if not sent:
        P.append_jsonl(P.ROUTES, dict(batch=batch, cluster=cluster, reason=reason, t=I.now(), author=I.author()))
        return dict(batch=batch, cluster=cluster, moved=len(waiting), replanned=None)
    stem = batch.split("-", 1)[1]
    for c in P.CLUSTERS:
        stem = stem.removesuffix(BK.suffix(c))
    new = f"b{len(bs) + 1:03d}-{stem}{BK.suffix(cluster)}"
    for r in waiting:
        P.append_jsonl(P.WITHDRAWN, dict(batch=batch, key=r["key"], replanned_as=new, reason=reason, t=I.now(),
                                         author=I.author()))
    for r in rows:
        q = {k: v for k, v in r.items() if k not in ("job", "submitted_utc", "remote_method_sha256")}
        P.append_jsonl(P.QUEUE, dict(q, batch=new, cluster=cluster, replans=batch, queued_utc=I.now()))
    P.append_jsonl(P.ROUTES, dict(batch=new, cluster=cluster, reason=reason, t=I.now(), author=I.author()))
    return dict(batch=batch, cluster=cluster, moved=len(waiting), replanned=new, left_in_slurm=[r["job"] for r in sent])


def all_states(clusters=None, errors=None):
    """{cluster: {job: (state, elapsed, node)}} for recorded job IDs only. A cluster whose query fails is left out
    and its error recorded in `errors` (when given) instead of stopping the other clusters."""
    by = {}
    for r in RU.registry():
        by.setdefault(BK.of(r), []).append(r["job"])
    out = {}
    for cl, jids in by.items():
        if clusters is not None and cl not in clusters:
            continue
        try:
            out[cl] = BK.get(cl).states(jids)
        except (RuntimeError, OSError) as e:
            if errors is None:
                raise
            errors[cl] = str(e)[:300]
    return out


def pump(st=None, errors=None, balance=True):
    """Submit queued runs into each cluster's free room (after auto-balancing whole batches onto clusters with room
    and a matching BASE control, balance.py); returns what went in."""
    q = RU.queued()
    if not q:
        return dict(submitted=[], queued=0, room=None)
    st = st if st is not None else all_states(errors=errors)
    rt = BK.routes()
    bs = RU.batches()
    wanted = sorted({BK.queued_cluster(r, rt) for r in q} | (BAL.candidates(q, bs) if balance else set()))
    rooms = {}
    for cl in wanted:
        if errors is not None and cl in errors:
            continue
        try:
            rooms[cl] = _room(cl, st)
        except (RuntimeError, OSError) as e:
            if errors is None:
                raise
            errors[cl] = str(e)[:300]
    moved = BAL.plan(q, dict(rooms), bs) if balance else {}
    rt = BK.routes() if moved else rt
    sent = []
    for cl in sorted(rooms):
        rows = [r for r in q if BK.queued_cluster(r, rt) == cl]
        if not rows or not rooms[cl]:
            continue
        try:
            sent += _send(cl, rows, rooms[cl])
        except (RuntimeError, OSError) as e:
            if errors is None:
                raise
            errors[cl] = str(e)[:300]
    shown = {c: v for c, v in rooms.items() if any(BK.queued_cluster(r, rt) == c for r in q)} or rooms
    return dict(submitted=sent, queued=len(q) - len(sent), balanced=moved,
                room=shown.get("galvani") if list(shown) == ["galvani"] else shown)


def _room(cl, st):
    B = BK.get(cl)
    mine = [r for r in RU.registry() if BK.of(r) == cl]
    live = [r for r in mine if (BK.state(r, st) or ("PENDING",))[0] not in RU.TERMINAL]
    lab_pending = sum(1 for r in live if (BK.state(r, st) or ("PENDING",))[0] == "PENDING")
    running, pending, _ = B.ours()
    if cl == "galvani":
        return guard.galvani_room(running + lab_pending, len(live))
    return guard.cluster_room(len(live), running + pending, *BK.cap(cl))


_IDENT = {}


def _identity(cl, max_age=1800):
    """checked_identity, cached per process for max_age seconds (the watch pumps every few minutes)."""
    t, src = _IDENT.get(cl, (0, None))
    if src is None or time.time() - t > max_age:
        src = checked_identity(cl)
        _IDENT[cl] = (time.time(), src)
    return src


def _send(cl, q, room):
    B = BK.get(cl)
    src = _identity(cl)
    staged, sent = set(), []
    for r in q[:room]:
        if r["method_remote"] not in staged:  # routed/balanced batches: stage the exact bytes on this cluster too
            B.stage_method(r["method_remote"], P.ROOT / r["method"])
            staged.add(r["method_remote"])
        task, extra = f"{r['batch']}-{r['key']}", {}
        try:
            jid, msha = B.submit(task, r["key"], r["kind"], r["method_remote"], r["topology_seed"],
                                 r["optimizer_seed"], r["budget"], r["batch"], RU.wall(r["budget"]), r["flags"])
        except Exception:
            if (r["batch"], r["key"]) in {(x["batch"], x["key"]) for x in RU.registry()}:
                continue  # another pump (another agent's lab command) submitted and recorded it
            led = B.ledger(task)
            if not led or not str(led.get("job_id", "")).isdigit():
                raise
            jid, msha, extra = str(led["job_id"]), led.get("method_sha256"), dict(reconciled_from_ledger=led["nonce"])
        if (r["batch"], r["key"]) in {(x["batch"], x["key"]) for x in RU.registry()}:
            continue
        rec = dict(r, job=jid, cluster=cl, submitted_utc=I.now(), remote_method_sha256=msha, **extra)
        rec.update(source_id=src["source_id"], same_as_hx5=src.get("same_as_hx5", False),
                   same_as_galvani=src.get("same_as_galvani", cl == "galvani"))
        P.append_jsonl(P.RUNS, rec)
        sent.append(jid)
        if msha != r["method_sha256"]:
            raise SystemExit(f"staged method hash {msha} != planned {r['method_sha256']}; job {jid} recorded, stop")
    return sent


