"""HX5 orchestrator: null batches, tree search (two expansion slots), confirm stage, final holdout.
Protocol: docs/research/2026-11-29-hx5-protocol.md.

Entry point: lab/hx5/search.py (null | search).
Resumable: submitted runs are re-attached from jobs.jsonl by (batch, name); saved nodes are kept.
"""
import json, os, sys, threading, time
from pathlib import Path

os.environ.setdefault("HX1_DATA", "hx5-20261129")  # model-call ledger in our data dir
os.environ.setdefault("HX1_BUDGET_USD", "30")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hx1"))
sys.path.insert(0, str(HERE))
import llm  # noqa: E402  (lab/hx1)
import hx5_brief as BR, hx5_cases as CS, hx5_cluster as C, hx5_frame as FR, hx5_score as SC, hx5_tree as TR  # noqa: E402

WORKER, SYSTEM, USD_STOP, SLOTS = "sonnet", "You are an AI research agent working on the project described by the " \
    "user. Be concrete and practical.", 28.5, 2
WALL = dict(screen="01:10:00", confirm="01:15:00", holdout="01:15:00")
PRIO = dict(screen=0, holdout=0, confirm=1)
D = C.DATA
LOG_LOCK, TREE_LOCK = threading.Lock(), threading.Lock()


def log(*a):
    line = time.strftime("%m-%d %H:%M ") + " ".join(str(x) for x in a)
    with LOG_LOCK:
        print(line, flush=True)
        with open(D / "progress.log", "a") as fh:
            fh.write(line + "\n")


class Pump(threading.Thread):
    """Keeps at most min(CAP - our other jobs, HX5_MAX) HX5 jobs queued/running; pulls each run when it ends."""

    def __init__(self):
        super().__init__(daemon=True)
        self.lock, self.queue, self.active, self.seq = threading.Lock(), [], {}, 0
        self.known = {(j["batch"], j["name"]): j["job"] for j in C.jobs()}

    def add(self, spec):
        with self.lock:
            jid = self.known.get((spec["batch"], spec["name"]))
            if jid:
                self.active[jid] = spec
            else:
                self.seq += 1
                self.queue.append((PRIO[spec["stage"]], self.seq, spec))
                self.queue.sort(key=lambda x: x[:2])

    def tick(self):
        with self.lock:
            act = dict(self.active)
        st = C.states(list(act)) if act else {}
        for jid, spec in act.items():
            s = st.get(jid, ("PENDING", ""))[0]
            if s not in C.G.TERMINAL_WAIT:
                C.pull(spec["batch"], spec["name"])
                spec["state"] = s
                with self.lock:
                    self.active.pop(jid, None)
                spec["event"].set()
        with self.lock:
            free = min(C.CAP - C.mine(), C.HX5_MAX - len(self.active))
            todo = [self.queue.pop(0)[2] for _ in range(max(0, min(free, len(self.queue))))]
        for spec in todo:
            jid = C.submit(spec["task"], spec["name"], spec["cand"], spec["t"], spec["o"], spec["budget"], spec["batch"],
                           WALL[spec["stage"]])
            with self.lock:
                self.active[jid] = spec
                self.known[(spec["batch"], spec["name"])] = jid

    def run(self):
        while True:
            try:
                self.tick()
            except Exception as e:  # noqa: BLE001  transport trouble: keep trying, never resubmit a recorded run
                log("pump error:", str(e)[:300])
            time.sleep(60)


PUMP = None


def run_batch(batch, cand_rel, stage):
    """Runs every (topology, seed) of `stage` with candidate cand_rel; returns ({key: value}, {key: info})."""
    specs = []
    for key, case, t, o in CS.runs(stage):
        sp = dict(batch=batch, name=key, task=f"{batch}-{key}", cand=cand_rel, t=t, o=o, budget=CS.budget(stage),
                  stage=stage, event=threading.Event())
        PUMP.add(sp)
        specs.append(sp)
    for sp in specs:
        sp["event"].wait()
    vals, infos = {}, {}
    for sp in specs:
        v, info = SC.run_value(D / "raw" / batch, sp["name"], sp["budget"])
        info["slurm_state"] = sp.get("state")
        vals[sp["name"]], infos[sp["name"]] = v, info
    return vals, infos


def stage_cand(name, code):
    p = D / "cands" / f"{name}.py"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(code)
    C.stage(f"cands/{name}.py", p)
    return f"cands/{name}.py"


def batch_rec(name):
    p = D / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def null():
    """Base (global40 racing, lib-v5) run twice per stage: `ref` is the reference of every score, `null` is scored
    like a node (same-code noise). Screen first, then confirm."""
    rel = stage_cand("base", FR.base_code())
    ths = []
    for stage in ("screen", "confirm"):
        for arm in ("ref", "null"):
            def go(stage=stage, arm=arm):
                b = f"{stage}-{arm}"
                if batch_rec(b):
                    return
                v, i = run_batch(b, rel, stage)
                (D / f"{b}.json").write_text(json.dumps(dict(values=v, info=i), indent=1, default=str))
                log(b, "done:", sum(x is not None for x in v.values()), "/", len(v), "values")
            ths.append(threading.Thread(target=go))
            ths[-1].start()
    for t in ths:
        t.join()
    for stage in ("screen", "confirm"):
        p = SC.paired(batch_rec(f"{stage}-null")["values"], batch_rec(f"{stage}-ref")["values"])
        rec = batch_rec(f"{stage}-null")
        rec["paired"] = p
        (D / f"{stage}-null.json").write_text(json.dumps(rec, indent=1, default=str))
        log(f"{stage} null:", SC.fmt(p))


def ref(stage):
    return batch_rec(f"{stage}-ref")["values"]


def nullp(stage):
    return batch_rec(f"{stage}-null")["paired"]


def controls():
    out = []
    for st, txt in (("screen", "Screen (12 x 1, 20 min)"), ("confirm", "Confirm (10 x 2, 30 min)")):
        p = nullp(st)
        out.append(f"- {txt}: BASE vs BASE {SC.fmt(p)}; per topology " +
                   ", ".join(f"{v:+.3f}" for v in p["per_topology"].values()) + ".")
    return "\n".join(out)
