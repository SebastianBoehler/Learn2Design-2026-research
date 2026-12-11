"""`lab run submit|status|pull|route`: batches of one method on a stage's cases and seeds, through a cluster's held-submit
controller (Galvani: cluster.py; Leonardo/Ferranti: remote.py; backends.py routes batches).

`submit` validates the method, stages its exact bytes (content-addressed), appends one row per run to the local
queue (fused2/data/lab/queue.jsonl) and pumps. `pump` (also run by `status`) moves queued runs into Slurm only while
our running Galvani jobs (all campaigns) + lab jobs pending in Slurm stay <= 36 and lab's own pending-or-running jobs
<= LAB_MAX; on an extra cluster while lab's jobs there <= its lab_max_inflight and all our jobs there <= its
user_job_cap. Submitted jobs are appended to runs.jsonl (batch, idea, stage, method sha, case, seeds, budget, job,
cluster, source identity). Raw results go to fused2/data/lab/raw/<batch>/; GPU-h to gpu_ledger_<cluster>.json.
"""
import ast
import json
import time
from pathlib import Path

from . import backends as BK
from . import guard
from . import ideas as I
from . import paths as P
from . import recording as REC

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
    done = {(r["batch"], r["key"]) for r in registry()} | BK.withdrawn()
    q = [q for q in P.read_jsonl(P.QUEUE) if (q["batch"], q["key"]) not in done]
    rank = {b: i for i, b in enumerate(_order())}
    return sorted(q, key=lambda r: rank.get(r["batch"], len(rank)))  # stable: FIFO within and after priorities


def batches():
    """{batch: [rows]} in plan order; a row without "job" is still in the local queue."""
    sub = {(r["batch"], r["key"]): r for r in registry()}
    out = {}
    for q in P.read_jsonl(P.QUEUE):
        out.setdefault(q["batch"], []).append(sub.get((q["batch"], q["key"]), q))
    planned = set(out)
    for r in registry():  # rows submitted without a queue row (older layout): every row of such a batch
        if r["batch"] not in planned:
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


def submit(idea, method=None, kind=None, stage="screen", cases=None, seeds=None, budget=None, flags="",
           dry=False, _confirm_ok=False, cluster="galvani", record=None):
    if "," in flags:  # sbatch --export splits on ',' and silently drops the rest (b164, b165 lost their rungs)
        raise SystemExit("--flags must not contain ','; use ':' inside a value (e.g. --rungs 2000:4000)")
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
    kind = "search" if idea == "i000" else (kind or ns[idea].get("kind") or "search")  # default: the node's kind
    check_method(method, kind)
    ident = I.code_identity(method)
    budget = int(budget or P.STAGES[stage]["budget"])
    rows = plan(stage, cases, seeds)
    B = BK.get(cluster)
    batch = f"{P.BATCH_PREFIX}b{len(batches()) + 1:03d}-{idea}-{stage}{BK.suffix(cluster)}"
    names = [guard.name_ok(f"{batch}-{k}") for k, *_ in rows]
    record = REC.default() if record is None else bool(record)  # recorder setting (lab/agentkit/recording.py)
    if dry:
        return dict(batch=batch, runs=[r[0] for r in rows], budget=budget, method=ident, dry_run=True, names=names,
                    cluster=cluster, record=record)
    if idea != "i000" and (ns[idea].get("method") or {}).get("sha256") != ident["sha256"]:
        I.set_method(idea, method, kind)  # the node records the exact bytes that run
    src = checked_identity(cluster)
    inner = ident["sha256"]
    if record:
        method, kind = REC.wrap(method, kind)
        ident = I.code_identity(method)
    rel = f"methods/{ident['sha256'][:12]}-{method.name}"
    B.stage_method(rel, method)
    for key, case, topo, oseed in rows:
        P.append_jsonl(P.QUEUE, dict(batch=batch, idea=idea, stage=stage, kind=kind, method=ident["path"],
                                     method_sha256=ident["sha256"], method_remote=rel, key=key, case=case,
                                     topology_seed=topo, optimizer_seed=oseed, budget=budget, flags=flags,
                                     source_id=src["source_id"], same_as_hx5=src["same_as_hx5"], queued_utc=I.now(),
                                     cluster=cluster, record=record, inner_method_sha256=inner))
    base = None
    if record and idea != "i000":  # the paired control must record too
        need = REC.missing_base(batches(), rows, stage, budget, cluster, BK.withdrawn())
        if need:
            base = submit("i000", stage=stage, cases=sorted({r[1] for r in need}),
                          seeds=sorted({r[3] for r in need}) if stage != "r4" else None, budget=budget,
                          cluster=cluster, record=True, _confirm_ok=True)["batch"]
    if idea != "i000" and ns[idea]["status"] == "proposed":
        I.status(idea, "screening", f"batch {batch} submitted")
    p = pump()
    return dict(batch=batch, runs=[r[0] for r in rows], budget=budget, method=ident, submitted=p["submitted"],
                still_queued=p["queued"], room=p["room"], cluster=cluster, record=record, recorded_base_batch=base)


def select(batch=None, idea=None):
    bs = batches()
    keep = {b: rs for b, rs in bs.items() if (batch is None or b == batch) and (idea is None or rs[0]["idea"] == idea)}
    if batch and not keep:
        raise SystemExit(f"no batch {batch}")
    return keep


def lab_inflight(st):
    return sum(1 for r in registry() if (BK.state(r, st) or ("PENDING",))[0] not in TERMINAL) + len(queued())


def status(batch=None, idea=None, do_pump=True, errors=None):
    """Batch states on every cluster (and a pump). With `errors` (a dict), a cluster whose query fails is reported
    there and skipped; without it the failure is raised."""
    st = all_states(errors=errors)
    write_ledger(st)
    pumped = pump(st, errors=errors) if do_pump else None
    if pumped and pumped["submitted"]:
        st = all_states(errors=errors)
    out, gone = {}, BK.withdrawn()
    for b, rs in select(batch, idea).items():
        cnt, cls = {}, set()
        for r in rs:
            if (r["batch"], r["key"]) in gone and not r.get("job"):
                s, cl = "WITHDRAWN", BK.queued_cluster(r)
            elif r.get("job"):
                s, cl = (BK.state(r, st) or ("?",))[0], BK.of(r)
            else:
                s, cl = "QUEUED-LOCAL", BK.queued_cluster(r)
            cls.add(cl)
            cnt[s] = cnt.get(s, 0) + 1
        out[b] = dict(idea=rs[0]["idea"], stage=rs[0]["stage"], budget=rs[0]["budget"], n=len(rs), states=cnt,
                      clusters=sorted(cls),
                      done=all((r["batch"], r["key"]) in gone and not r.get("job")
                               or r.get("job") and (BK.state(r, st) or ("?",))[0] in TERMINAL for r in rs))
    return out


def write_ledger(st):
    """GPU-h (Slurm elapsed x 1 GPU) per cluster: gpu_ledger_galvani.json (a100_h, unchanged layout),
    gpu_ledger_leonardo.json (a100_h), gpu_ledger_ferranti.json (h100_h). Returns lab A100-h on Galvani."""
    led = {}
    for cl in P.ALL_CLUSTERS:
        f = P.LEDGER if cl == "galvani" else P.DATA / f"gpu_ledger_{cl}.json"
        led[cl] = (f, json.loads(f.read_text()) if f.exists() else {})
    for r in registry():
        s = BK.state(r, st)
        if s is None:
            continue
        cl = BK.of(r)
        st_, el, node = s
        h = round(BK.get(cl).secs(el) / 3600, 3)
        row = dict(batch=r["batch"], name=r["key"], state=st_, elapsed=el, node=node)
        row["h100_h" if BK.gpu(cl) == "H100" else "a100_h"] = h
        if cl != "galvani":
            row["cluster"] = cl
        led[cl][1][r["job"]] = row
    P.DATA.mkdir(parents=True, exist_ok=True)
    for cl, (f, d) in led.items():
        if d or f.exists():
            f.write_text(json.dumps(d, indent=1, sort_keys=True))
    return sum(v.get("a100_h", 0) for v in led["galvani"][1].values())


def watch(every=300, max_hours=12.0, sleep=time.sleep, clock=time.time, max_fail_ticks=6):
    """Pump every cluster until the local queue is empty and every lab job is terminal (or max_hours pass); one line
    per tick. A cluster whose query fails (e.g. SSH re-auth) is skipped that tick; the watch ends when every cluster
    with lab work has failed for max_fail_ticks consecutive ticks."""
    t0, ticks, fails = clock(), 0, 0
    while True:
        ticks += 1
        err = {}
        st = status(errors=err)
        live = sum(1 for v in st.values() if not v["done"])
        q = queued()
        per = {}
        for r in q:
            c = BK.queued_cluster(r)
            per[c] = per.get(c, 0) + 1
        print(time.strftime("%H:%M:%S"), f"queued {len(q)} {per}, batches not done {live}",
              f"errors {sorted(err)}: {list(err.values())[:1]}" if err else "", flush=True)
        if not q and live == 0:
            return dict(ticks=ticks, reason="all done")
        used = {BK.of(r) for r in registry()} | set(per)
        fails = fails + 1 if err and used <= set(err) else 0
        if fails >= max_fail_ticks:
            return dict(ticks=ticks, reason=f"every cluster failing: {err}")
        if clock() - t0 > max_hours * 3600:
            return dict(ticks=ticks, reason="max hours")
        sleep(every)


def pull(batch=None, idea=None):
    """Fetch raw results of each batch from every cluster it has jobs on (a cluster with no output yet is noted)."""
    got, missing = {}, {}
    for b, rs in select(batch, idea).items():
        for cl in sorted({BK.of(r) for r in rs if r.get("job")}):
            try:
                BK.get(cl).pull(b, P.RAW / b)
                got[b] = str(P.RAW / b)
            except (RuntimeError, OSError) as e:
                missing[f"{b}@{cl}"] = str(e)[:200]
    status(batch, idea, errors={})
    return dict(pulled=got, failed=missing, at=time.strftime("%H:%M:%S"))


from .pumping import all_states, checked_identity, pump, route  # noqa: E402,F401  (pumping imports this module)
