"""HX1 development rounds: two arms (long, steered) in lockstep, one Leonardo debug node per round.

    .venv/bin/python lab/hx1/orchestrate.py controls          # round 0: the two controls, scored
    .venv/bin/python lab/hx1/orchestrate.py rounds [N]        # rounds 1..N (resumes from saved records)
Records: data/hx1-20261126/rounds/rNN/<arm>.json. Stops before a round that could cross the GPU or USD caps.
"""
import hashlib, importlib, json, os, random, sys, threading, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
C = importlib.import_module(os.environ.get("HX1_CLUSTER", "cluster"))  # cluster_galvani for replicate 2
import labeller, llm  # noqa: E402
from archive import Archive, Controller  # noqa: E402
from families import ASSIGNABLE, FAMILIES  # noqa: E402
from sandbox import check  # noqa: E402
from task import parse, task_text  # noqa: E402

CASES = [("r3-c2", 650941223), ("r3-c4", 1363760596)]
ARMS, ROUNDS, DEV_BUDGET, MARK = ("long", "steered"), int(os.environ.get("HX1_ROUNDS", "20")), 900, "900"
WORKER, LABELLER = "sonnet", "opus"
GPU_CAP = float(os.environ.get("HX1_GPU_CAP", "40"))
HELDOUT_RESERVE = float(os.environ.get("HX1_HELDOUT_RESERVE", "13"))
ROUND_MAX_GPUH = 2.0
SYSTEM = "You are an AI research agent working on the project described by the user. Be concrete and practical."
OUT = C.DATA / "rounds"
LOCK = threading.Lock()


def gpu_spent():
    p = C.DATA / "gpu_ledger.json"
    return sum(json.loads(p.read_text()).values()) if p.exists() else 0.0


def book_gpu(jid, elapsed):
    p = C.DATA / "gpu_ledger.json"
    d = json.loads(p.read_text()) if p.exists() else {}
    d[jid] = C.gpu_hours(elapsed)
    p.write_text(json.dumps(d, indent=1))


def run_batch(batch, jobs, labels=None):
    jid = C.submit(batch, jobs, debug=True, minutes=30)
    print(f"{batch}: job {jid}", flush=True)
    if labels:
        labels()
    st, el = C.wait(jid)
    book_gpu(jid, el)
    C.note(f"hx1 {batch}: {jid} {st} {el}")
    dst = C.pull(batch)
    return {name: C.read_result(dst, name) for name, *_ in jobs}, jid, st


def score(per_case):
    v = [r.get("best_at", {}).get(MARK) for r in per_case.values()]
    return None if not v or any(x is None for x in v) else sum(v) / len(v)


def controls():
    jobs = [(f"{c}-{name}", seed, str(Path(__file__).parent / f"controls/{name}.py"), DEV_BUDGET)
            for name in ("lib_halving", "resonly_halving") for c, seed in CASES]
    res, jid, st = run_batch("r00", jobs)
    out = {}
    for name in ("lib_halving", "resonly_halving"):
        pc = {c: res[f"{c}-{name}"] for c, _ in CASES}
        out[name] = dict(score=score(pc), per_case={c: r.get("best_at") for c, r in pc.items()},
                         status={c: r.get("status") for c, r in pc.items()}, job=jid)
    (C.DATA / "controls.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def controls_text():
    p = C.DATA / "controls.json"
    if not p.exists():
        return ""
    d = json.loads(p.read_text())
    desc = dict(lib_halving="every library transplant, successive-halving Adam (100/300/1000 steps, keep 1/4, "
                            "then best 16)", resonly_halving="2048 rule-built power-routing starts with resonant "
                                                             "tunings, same halving schedule")
    return "\n".join(f"- {desc[k]}: {v['score']:+.4f}" if v["score"] is not None else f"- {desc[k]}: no feasible"
                     for k, v in d.items())


def feedback(rnd, rec, arch):
    lines = [f"Result of your round-{rnd} method:"]
    for c, r in rec["per_case"].items():
        lines.append(f"- {c}: status {r.get('status')}, best feasible merit at 5/10/15 min "
                     + "/".join(f"{r.get('best_at', {}).get(s):+.4f}" if r.get("best_at", {}).get(s) is not None
                                else "none" for s in ("300", "600", "900"))
                     + f", {r.get('evals', 0)} evaluated rows, first evaluation at {r.get('first_eval_s')} s")
        if r.get("error"):
            lines.append(f"  error: {str(r['error'])[-900:]}")
        if r.get("stdout_tail"):
            lines.append(f"  output tail: {r['stdout_tail'][-600:]}")
    s, b = rec["score"], arch.best()
    lines.append(f"Development score: {s:+.4f}." if s is not None else "Development score: none (not feasible on both).")
    lines.append(f"Best score so far: {b:+.4f}." if b is not None else "No feasible score yet.")
    return "\n".join(lines)


def load(arm):
    recs = []
    for d in sorted(OUT.glob("r[0-9][0-9]")):
        p = d / f"{arm}.json"
        if p.exists():
            recs.append(json.loads(p.read_text()))
    return recs


def rebuild(arm, recs):
    arch, ctl = Archive(), Controller()
    for r in recs:
        arch.add(r["round"], r["label"]["code"], r["title"] or "(untitled)", r["score"], r["status"], None,
                 r["candidate"])
        ctl.update(arch, r["round"], r["label"]["code"], r["score"], r["mode"])
    return arch, ctl


def propose(arm, rnd, recs, arch, ctl):
    task, nxt = task_text(controls_text()), f"Propose your method for round {rnd} of {ROUNDS}."
    mode, assigned, banned, session, resume = "normal", None, None, None, False
    if arm == "long":
        session = recs[0]["session"] if recs else llm.new_session()
        resume = bool(recs)
        if resume and session not in llm._SESSION_TOTAL:  # restarted process: cumulative cost from the ledger
            llm.seed_session_total(session, "worker:long:")
        prompt = (feedback(rnd - 1, recs[-1], arch) + "\n\n" + nxt) if recs else f"{task}\n\n{nxt}"
    else:
        prompt = f"{task}\n\n{arch.summary()}\n\n{nxt}"
        order = ASSIGNABLE[:]
        random.Random(20261126).shuffle(order)
        if rnd <= len(order):
            mode = "assigned"
            c = Counter(r["assigned"] for r in recs if r["assigned"])
            assigned = min(order, key=lambda f: (c.get(f, 0), order.index(f)))
            prompt += (f"\nThis round your method must use this family as its key idea: {FAMILIES[assigned]}. "
                       "Do not mention this instruction in TITLE or MECHANISM.")
        else:
            mode = ctl.pending if recs and recs[-1]["mode"] != "assigned" else "normal"
            if mode == "explore":
                banned = ctl.banned_last
                prompt += (f"\nYour method must NOT use this family as its key idea: {FAMILIES.get(banned, banned)}. "
                           "Choose a substantially different mechanism. Do not mention this instruction.")
            else:
                ref = recs[-1] if mode == "exploit" else arch.best_entry()
                if ref and ref.get("candidate", ref.get("path")):
                    code = Path(ref.get("candidate", ref.get("path"))).read_text()
                    prompt += ("\nRefine and strengthen this method (the current best" if mode == "normal" else
                               "\nRefine and strengthen this method (the last explore round's") + \
                              f" approach), keeping its mechanism:\n```python\n{code}\n```"
    w = llm.call(prompt, WORKER, SYSTEM, f"worker:{arm}:r{rnd}", session=session, resume=resume)
    title, mech, code = parse(w["text"])
    d = OUT / f"r{rnd:02d}"
    d.mkdir(parents=True, exist_ok=True)
    cand = d / f"{arm}.py"
    cand.write_text(code or "")
    return dict(arm=arm, round=rnd, mode=mode, assigned=assigned, banned=banned, session=session, prompt=prompt,
                response=w["text"], worker_cost=w["cost"], usage=w["envelope"].get("usage"), title=title,
                mechanism=mech, candidate=str(cand), code_sha256=hashlib.sha256((code or "").encode()).hexdigest(),
                check=check(code) if code else "no python block found")


def one_round(rnd, state):
    props = {}
    with ThreadPoolExecutor(2) as ex:
        for arm, p in zip(ARMS, ex.map(lambda a: propose(a, rnd, *state[a]), ARMS)):
            props[arm] = p
    jobs, reuse = [], {}
    for arm, p in props.items():
        prev = [r for r in state[arm][0] if r["code_sha256"] == p["code_sha256"] and not p["check"]]
        if prev:
            reuse[arm] = prev[-1]  # identical resubmission: earlier result reused, no GPU
        elif not p["check"]:
            jobs += [(f"{c}-{arm}", seed, p["candidate"], DEV_BUDGET) for c, seed in CASES]

    def labels():
        with ThreadPoolExecutor(2) as ex:
            for arm, lab in zip(ARMS, ex.map(lambda a: labeller.label(
                    props[a]["title"], props[a]["mechanism"], Path(props[a]["candidate"]).read_text()
                    or props[a]["response"], f"label:r{rnd}:{a}", LABELLER), ARMS)):
                props[arm]["label"] = {k: lab[k] for k in ("code", "secondary", "confidence", "raw", "cost")}
    res, jid = {}, None
    if jobs:
        res, jid, _ = run_batch(f"r{rnd:02d}", jobs, labels)
    else:
        labels()
    for arm, p in props.items():
        recs, arch, ctl = state[arm]
        if arm in reuse:
            pc, p["duplicate_of"] = reuse[arm]["per_case"], reuse[arm]["round"]
        elif p["check"]:
            pc = {c: dict(status="rejected", error=p["check"]) for c, _ in CASES}
        else:
            pc = {c: res[f"{c}-{arm}"] for c, _ in CASES}
        p.update(per_case=pc, score=score(pc), job=jid,
                 status=",".join(sorted({r.get("status", "?") for r in pc.values()})))
        arch.add(rnd, p["label"]["code"], p["title"] or "(untitled)", p["score"], p["status"], None, p["candidate"])
        ctl.update(arch, rnd, p["label"]["code"], p["score"], p["mode"])
        p["controller"] = ctl.log[-1]
        recs.append(p)
        (OUT / f"r{rnd:02d}" / f"{arm}.json").write_text(json.dumps(p, indent=1, default=str))
        print(f"r{rnd:02d} {arm}: [{p['label']['code']}] {p['title'][:70]} -> {p['score']} ({p['status']})",
              flush=True)


def rounds(n):
    state = {a: (lambda recs: (recs, *rebuild(a, recs)))(load(a)) for a in ARMS}
    start = min(len(state[a][0]) for a in ARMS) + 1
    for rnd in range(start, n + 1):
        if gpu_spent() + ROUND_MAX_GPUH > GPU_CAP - HELDOUT_RESERVE:
            print(f"stop: GPU {gpu_spent():.1f} h + round would cross the development share", flush=True)
            return
        if llm.spent() > llm.BUDGET_USD - 4.0:
            print(f"stop: model calls at {llm.spent():.2f} USD", flush=True)
            return
        one_round(rnd, state)
        print(f"after r{rnd:02d}: GPU {gpu_spent():.2f} h, USD {llm.spent():.2f}", flush=True)


if __name__ == "__main__":
    {"controls": lambda: controls(), "rounds": lambda: rounds(int(sys.argv[2]) if len(sys.argv) > 2 else ROUNDS)}[
        sys.argv[1]]()
