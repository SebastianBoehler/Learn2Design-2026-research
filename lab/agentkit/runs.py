"""`lab run submit|status|pull`: batches of one method on a stage's cases and seeds, through the Galvani controller.

`submit` validates the method, stages its exact bytes (content-addressed), appends one row per run to the local
queue (fused2/data/lab/queue.jsonl) and pumps. `pump` (also run by `status`) moves queued runs into Slurm only while
our running Galvani jobs (all campaigns) + lab jobs pending in Slurm stay <= 36 and lab's own pending-or-running jobs
<= LAB_MAX. Submitted jobs are appended to runs.jsonl (batch, idea, stage, method sha, case, seeds, budget, job,
source identity). Raw results go to fused2/data/lab/raw/<batch>/; A100-h to gpu_ledger_galvani.json.
"""
import ast
import json
import time
from pathlib import Path

from . import cluster as C
from . import guard
from . import ideas as I
from . import paths as P

TERMINAL = ("COMPLETED", "FAILED", "CANCELLED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL",
            "DEADLINE")


def registry():
    return P.read_jsonl(P.RUNS)


def priority_file():
    return P.DATA / "priority.jsonl"


def prioritize(batch):
    """Move a queued batch ahead of the rest of the local queue (append-only log; the latest call goes first)."""
    if batch not in batches():
        raise SystemExit(f"no batch {batch}")
    P.append_jsonl(priority_file(), dict(batch=batch, t=I.now(), author=I.author()))
    return [b for b in _order()]


def _order():
    seen, out = set(), []
    for r in reversed(P.read_jsonl(priority_file())):
        if r["batch"] not in seen:
            seen.add(r["batch"]); out.append(r["batch"])
    return out


def queued():
    done = {(r["batch"], r["key"]) for r in registry()}
    q = [q for q in P.read_jsonl(P.QUEUE) if (q["batch"], q["key"]) not in done]
    rank = {b: i for i, b in enumerate(_order())}
    return sorted(q, key=lambda r: rank.get(r["batch"], len(rank)))  # stable: FIFO within and after priorities


def batches():
    """{batch: [rows]} in plan order; a row without "job" is still in the local queue."""
    sub = {(r["batch"], r["key"]): r for r in registry()}
    out = {}
    for q in P.read_jsonl(P.QUEUE):
        out.setdefault(q["batch"], []).append(sub.get((q["batch"], q["key"]), q))
    for r in registry():  # rows submitted without a queue row (older layout)
        if r["batch"] not in out:
            out.setdefault(r["batch"], []).append(r)
    return out


def check_method(path, kind):
    code = Path(path).read_text()
    if kind == "search":
        why = _sandbox_check(code)
        if why:
            raise SystemExit(f"method refused by the HX5/HX1 sandbox: {why}")
        if "def search" not in code:
            raise SystemExit("a search-kind method must define search(ctx) (see steered-r14.py)")
    else:
        ast.parse(code)
    return code


def _sandbox_check(code):
    """HX5's frame check (HX1 sandbox rules), imported without leaving lab/hx1 or lab/hx5 on sys.path or their
    generic module names (sandbox, context, ...) in sys.modules, so other campaigns' imports are unaffected."""
    import importlib.util
    import sys
    path, mods = list(sys.path), set(sys.modules)
    try:
        spec = importlib.util.spec_from_file_location("lab_agentkit_hx5_frame", P.ROOT / "lab/hx5/hx5_frame.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.check(code)
    finally:
        sys.path[:] = path
        for m in set(sys.modules) - mods:
            del sys.modules[m]


def wall(budget):
    s = int(budget) + 3600
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:00"


def plan(stage, cases=None, seeds=None):
    rows = P.runs_for(stage, seeds)
    if cases:
        want = set(cases)
        rows = [r for r in rows if r[1] in want or r[0] in want]
        if not rows:
            raise SystemExit(f"no {stage} case matches {sorted(want)}")
    return rows


def submit(idea, method=None, kind="search", stage="screen", cases=None, seeds=None, budget=None, flags="",
           dry=False, _confirm_ok=False):
    if stage == "confirm" and not _confirm_ok:
        raise SystemExit("the confirm stage is reached only through `lab confirm` (limited calls per idea)")
    ns = I.nodes()
    if idea not in ns:
        raise SystemExit(f"no node {idea}; create one with `lab idea new`")
    if ns[idea]["status"] in ("rejected", "abandoned", "confirmed") and idea != "i000":
        raise SystemExit(f"{idea} is closed ({ns[idea]['status']}); branch a child node instead")
    if not method and idea != "i000" and not ns[idea].get("method"):
        raise SystemExit(f"{idea} has no method file; pass --method")
    method = Path(method or (P.BASE_METHOD if idea == "i000" else P.ROOT / ns[idea]["method"]["path"]))
    kind = "search" if idea == "i000" else kind
    check_method(method, kind)
    ident = I.code_identity(method)
    budget = int(budget or P.STAGES[stage]["budget"])
    rows = plan(stage, cases, seeds)
    batch = f"b{len(batches()) + 1:03d}-{idea}-{stage}"
    names = [guard.name_ok(f"{batch}-{k}") for k, *_ in rows]
    if dry:
        return dict(batch=batch, runs=[r[0] for r in rows], budget=budget, method=ident, dry_run=True, names=names)
    if idea != "i000" and (ns[idea].get("method") or {}).get("sha256") != ident["sha256"]:
        I.set_method(idea, method, kind)  # the node records the exact bytes that run
    src = C.identity()
    if src["differences"]:
        raise SystemExit(f"remote sources differ from this checkout: {src['differences']}; run `lab run setup`")
    rel = f"methods/{ident['sha256'][:12]}-{method.name}"
    C.stage_method(rel, method)
    for key, case, topo, oseed in rows:
        P.append_jsonl(P.QUEUE, dict(batch=batch, idea=idea, stage=stage, kind=kind, method=ident["path"],
                                     method_sha256=ident["sha256"], method_remote=rel, key=key, case=case,
                                     topology_seed=topo, optimizer_seed=oseed, budget=budget, flags=flags,
                                     source_id=src["source_id"], same_as_hx5=src["same_as_hx5"], queued_utc=I.now()))
    if idea != "i000" and ns[idea]["status"] == "proposed":
        I.status(idea, "screening", f"batch {batch} submitted")
    p = pump()
    return dict(batch=batch, runs=[r[0] for r in rows], budget=budget, method=ident, submitted=p["submitted"],
                still_queued=p["queued"], room=p["room"])


def pump(st=None):
    """Submit queued runs into the free room; returns what went in."""
    q = queued()
    if not q:
        return dict(submitted=[], queued=0, room=None)
    jobs = [r["job"] for r in registry()]
    st = st if st is not None else (C.states(jobs) if jobs else {})
    live = [j for j in jobs if st.get(j, ("PENDING",))[0] not in TERMINAL]
    lab_pending = sum(1 for j in live if st.get(j, ("PENDING",))[0] == "PENDING")
    running, _pending, _ = C.ours()
    room = guard.galvani_room(running + lab_pending, len(live))
    sent = []
    for r in q[:room]:
        jid, msha = C.submit(f"{r['batch']}-{r['key']}", r["key"], r["kind"], r["method_remote"], r["topology_seed"],
                             r["optimizer_seed"], r["budget"], r["batch"], wall(r["budget"]), r["flags"])
        rec = dict(r, job=jid, cluster="galvani", submitted_utc=I.now(), remote_method_sha256=msha)
        P.append_jsonl(P.RUNS, rec)
        sent.append(jid)
        if msha != r["method_sha256"]:
            raise SystemExit(f"staged method hash {msha} != planned {r['method_sha256']}; job {jid} recorded, stop")
    return dict(submitted=sent, queued=len(q) - len(sent), room=room)


def select(batch=None, idea=None):
    bs = batches()
    keep = {b: rs for b, rs in bs.items() if (batch is None or b == batch) and (idea is None or rs[0]["idea"] == idea)}
    if batch and not keep:
        raise SystemExit(f"no batch {batch}")
    return keep


def lab_inflight(st):
    return sum(1 for r in registry() if st.get(r["job"], ("PENDING",))[0] not in TERMINAL) + len(queued())


def status(batch=None, idea=None, do_pump=True):
    jids = [r["job"] for r in registry()]
    st = C.states(jids) if jids else {}
    write_ledger(st)
    pumped = pump(st) if do_pump else None
    if pumped and pumped["submitted"]:
        jids = [r["job"] for r in registry()]
        st = C.states(jids)
    out = {}
    for b, rs in select(batch, idea).items():
        cnt = {}
        for r in rs:
            s = st.get(r["job"], ("?",))[0] if r.get("job") else "QUEUED-LOCAL"
            cnt[s] = cnt.get(s, 0) + 1
        out[b] = dict(idea=rs[0]["idea"], stage=rs[0]["stage"], budget=rs[0]["budget"], n=len(rs), states=cnt,
                      done=all(r.get("job") and st.get(r["job"], ("?",))[0] in TERMINAL for r in rs))
    return out


def write_ledger(st):
    old = json.loads(P.LEDGER.read_text()) if P.LEDGER.exists() else {}
    for r in registry():
        if r["job"] in st:
            s, el, node = st[r["job"]]
            old[r["job"]] = dict(batch=r["batch"], name=r["key"], state=s, elapsed=el, node=node,
                                 a100_h=round(C.secs(el) / 3600, 3))
    P.DATA.mkdir(parents=True, exist_ok=True)
    P.LEDGER.write_text(json.dumps(old, indent=1, sort_keys=True))
    return sum(v["a100_h"] for v in old.values())


def watch(every=300, max_hours=12.0, sleep=time.sleep, clock=time.time):
    """Pump until the local queue is empty and every lab job is terminal (or max_hours pass); prints one line per tick.
    A failing cluster query (e.g. SSH re-auth) ends the watch instead of retrying silently."""
    t0, ticks = clock(), 0
    while True:
        ticks += 1
        st = status()
        live = sum(1 for v in st.values() if not v["done"])
        print(time.strftime("%H:%M:%S"), f"queued {len(queued())}, batches not done {live}", flush=True)
        if not queued() and live == 0:
            return dict(ticks=ticks, reason="all done")
        if clock() - t0 > max_hours * 3600:
            return dict(ticks=ticks, reason="max hours")
        sleep(every)


def pull(batch=None, idea=None):
    got = {}
    for b in select(batch, idea):
        C.pull(b, P.RAW / b)
        got[b] = str(P.RAW / b)
    status(batch, idea)
    return dict(pulled=got, at=time.strftime("%H:%M:%S"))
