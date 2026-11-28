"""HX3 development rounds: four brief variants (lab/hx3/briefs.py), fresh context every round, 8 dev topologies,
600 s cached clock. Protocol: docs/research/2026-11-28-hx3-protocol.md.

    .venv/bin/python lab/hx3/orchestrate.py warmup     # compile cache, once
    .venv/bin/python lab/hx3/orchestrate.py controls   # round 0: code bases and block compositions, scored
    .venv/bin/python lab/hx3/orchestrate.py rounds N   # rounds 1..N for every variant (resumes from saved records)
Records: data/hx3-20261128/rounds/rNN/<variant>.json. Variants run in two groups of two (one 4-node job per group
and round); at most one of our debug jobs runs at a time.
"""
import hashlib, json, math, os, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("HX1_DATA", "hx3-20261128")  # model-call ledger in our data dir
os.environ.setdefault("HX1_BUDGET_USD", "30")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hx1"))
sys.path.insert(0, str(HERE))
import labeller, llm  # noqa: E402  (lab/hx1)
from archive import Archive, Controller  # noqa: E402
from families import FAMILIES  # noqa: E402
from sandbox import check  # noqa: E402
import briefs  # noqa: E402
import campaign as K  # noqa: E402

VARIANTS, GROUPS = briefs.VARIANTS, {"a": ("V1", "V4"), "b": ("V2", "V3")}
DEV_BUDGET, MARK, MARK5 = 600, "600", "300"
WORKER, LABELLER = "sonnet", "opus"
USD_RESERVE = 3.0
SYSTEM = "You are an AI research agent working on the project described by the user. Be concrete and practical."
OUT = K.DATA / "rounds"
CONTROLS = {"rep2-long": "code base rep2-long (verbatim)", "steered-r14": "code base steered-r14 (verbatim)",
            "blocks-rep2": "ctx.blocks composition 'rep2-long as stages'",
            "blocks-race": "ctx.blocks composition 'CT1-style racing, then commit and refine'"}


def score(per_case, mark=MARK):
    v = [r.get("best_at", {}).get(mark) for r in per_case.values()]
    return None if not v or any(x is None for x in v) else sum(v) / len(v)


def nodes_for(lines):
    return max(1, math.ceil(len(lines) / 4))


def warmup():
    K.sync()
    d = K.stage_cands("warm", {"warm.py": HERE / "probes" / "warm.py"})
    lines = [K.ev_line(f"{c}-warm", f"{d}/warm.py", s, 900) for c, s in K.DEV]
    jid, st, dst = K.run("warm", lines, nodes_for(lines), minutes=30, tag="hx3 warm")
    for c, _ in K.DEV:
        r = K.read_result(dst, f"{c}-warm")
        print(c, r.get("status"), "first_eval", r.get("first_eval_s"), "lowfi", r.get("first_lowfi_s"),
              "cache", (r.get("cache") or {}).get("state"))


def control_files():
    ex = briefs.block_examples()
    d = K.DATA / "cands" / "r00-src"
    d.mkdir(parents=True, exist_ok=True)
    (d / "blocks-rep2.py").write_text(ex[0])
    (d / "blocks-race.py").write_text(ex[1])
    return {"rep2-long.py": briefs.CODE_BASES["rep2-long"][0], "steered-r14.py": briefs.CODE_BASES["steered-r14"][0],
            "blocks-rep2.py": d / "blocks-rep2.py", "blocks-race.py": d / "blocks-race.py"}


def controls():
    K.sync()
    files, out = control_files(), {}
    for b, names in (("r00-a", ("rep2-long", "steered-r14")), ("r00-b", ("blocks-rep2", "blocks-race"))):
        d = K.stage_cands(b, {f"{n}.py": files[f"{n}.py"] for n in names})
        lines = [K.ev_line(f"{c}-{n}", f"{d}/{n}.py", s, DEV_BUDGET) for n in names for c, s in K.DEV]
        jid, st, dst = K.run(b, lines, nodes_for(lines), tag="hx3 controls")
        for n in names:
            pc = {c: K.read_result(dst, f"{c}-{n}") for c, _ in K.DEV}
            out[n] = dict(score=score(pc), score5=score(pc, MARK5), job=jid,
                          per_case={c: r.get("best_at") for c, r in pc.items()},
                          status={c: r.get("status") for c, r in pc.items()},
                          sha256=hashlib.sha256(Path(files[f"{n}.py"]).read_bytes()).hexdigest())
    (K.DATA / "controls.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: (v["score"], v["score5"], v["status"]) for k, v in out.items()}, indent=1))


def controls_text():
    p = K.DATA / "controls.json"
    if not p.exists():
        return ""
    d = json.loads(p.read_text())
    return "\n".join(f"- {CONTROLS[k]}: " + (f"{v['score']:+.4f}" if v["score"] is not None else "not feasible on all")
                     for k, v in d.items())


def feedback(rec):
    lines = [f"Result of the round-{rec['round']} method ({rec['title'][:80]}):"]
    for c, r in rec["per_case"].items():
        ba = r.get("best_at") or {}
        lines.append(f"- {c}: status {r.get('status')}, best feasible merit at 5/10 min "
                     + "/".join(f"{ba.get(s):+.4f}" if ba.get(s) is not None else "none" for s in (MARK5, MARK))
                     + f", {r.get('evals', 0)} full rows, {r.get('lowfi_evals', 0)} low-fi rows, first full "
                       f"evaluation at {r.get('first_eval_s')} s")
        if r.get("error"):
            lines.append(f"  error: {str(r['error'])[-700:]}")
    tails = [r.get("stdout_tail") for r in rec["per_case"].values() if r.get("stdout_tail")]
    if tails:
        lines.append(f"  output tail ({next(iter(rec['per_case']))}): {tails[0][-500:]}")
    s = rec["score"]
    lines.append(f"Development score: {s:+.4f}." if s is not None else "Development score: none (not feasible on all).")
    return "\n".join(lines)


def load(v):
    return [json.loads((d / f"{v}.json").read_text()) for d in sorted(OUT.glob("r[0-9][0-9]")) if (d / f"{v}.json").exists()]


def rebuild(recs):
    arch, ctl = Archive(), Controller()
    for r in recs:
        arch.add(r["round"], r["label"]["code"], r["title"] or "(untitled)", r["score"], r["status"], None, r["candidate"])
        ctl.update(arch, r["round"], r["label"]["code"], r["score"], r["mode"])
    return arch, ctl


def propose(v, rnd, n, recs, arch, ctl):
    mode = ctl.pending if recs else "normal"
    prompt = briefs.task_text(v, controls_text()) + "\n\n" + arch.summary()
    if recs:
        prompt += "\n\n" + feedback(recs[-1])
    prompt += f"\n\nPropose your method for round {rnd} of {n}."
    banned = None
    if mode == "explore":
        banned = ctl.banned_last
        prompt += (f"\nYour method must NOT use this family as its key idea: {FAMILIES.get(banned, banned)}. "
                   "Choose a substantially different mechanism. Do not mention this instruction.")
    elif recs:
        ref = recs[-1] if mode == "exploit" else arch.best_entry()
        if ref and ref.get("path"):
            prompt += ("\nRefine and strengthen this method (the current best" if mode == "normal" else
                       "\nRefine and strengthen this method (the last explore round's") + \
                      f" approach), keeping its mechanism:\n```python\n{Path(ref['path']).read_text()}\n```"
    w = llm.call(prompt, WORKER, SYSTEM, f"worker:{v}:r{rnd}")
    title, mech, code = briefs.parse(w["text"])
    d = OUT / f"r{rnd:02d}"
    d.mkdir(parents=True, exist_ok=True)
    cand = d / f"{v}.py"
    cand.write_text(code or "")
    return dict(variant=v, round=rnd, mode=mode, banned=banned, prompt=prompt, prompt_sha256=hashlib.sha256(
        prompt.encode()).hexdigest(), response=w["text"], worker_cost=w["cost"], usage=w["envelope"].get("usage"),
        title=title, mechanism=mech, candidate=str(cand), code_sha256=hashlib.sha256((code or "").encode()).hexdigest(),
        check=check(code) if code else "no python block found")


def group_round(g, rnd, n, state):
    vs = GROUPS[g]
    with ThreadPoolExecutor(len(vs)) as ex:
        props = dict(zip(vs, ex.map(lambda v: propose(v, rnd, n, *state[v]), vs)))
    lines, reuse, files = [], {}, {}
    for v, p in props.items():
        prev = [r for r in state[v][0] if r["code_sha256"] == p["code_sha256"] and not p["check"]]
        if prev:
            reuse[v] = prev[-1]
        elif not p["check"]:
            files[f"{v}.py"] = p["candidate"]
    batch = f"r{rnd:02d}-{g}"

    def labels():
        with ThreadPoolExecutor(len(vs)) as ex:
            for v, lab in zip(vs, ex.map(lambda v: labeller.label(
                    props[v]["title"], props[v]["mechanism"], Path(props[v]["candidate"]).read_text()
                    or props[v]["response"], f"label:r{rnd}:{v}", LABELLER), vs)):
                props[v]["label"] = {k: lab[k] for k in ("code", "secondary", "confidence", "raw", "cost")}
    res, jid = {}, None
    lt = threading.Thread(target=labels)
    lt.start()
    if files:
        d = K.stage_cands(batch, files)
        lines = [K.ev_line(f"{c}-{f[:-3]}", f"{d}/{f}", s, DEV_BUDGET) for f in files for c, s in K.DEV]
        jid, st, dst = K.run(batch, lines, nodes_for(lines), tag="hx3 dev")
        res = {f"{c}-{f[:-3]}": K.read_result(dst, f"{c}-{f[:-3]}") for f in files for c, _ in K.DEV}
    lt.join()
    for v, p in props.items():
        recs, arch, ctl = state[v]
        if v in reuse:
            pc, p["duplicate_of"] = reuse[v]["per_case"], reuse[v]["round"]
        elif p["check"]:
            pc = {c: dict(status="rejected", error=p["check"]) for c, _ in K.DEV}
        else:
            pc = {c: res[f"{c}-{v}"] for c, _ in K.DEV}
        for r in pc.values():  # keep records small: traces stay in raw/
            r.pop("trace", None), r.pop("wall_trace", None), r.pop("best_x", None), r.pop("keys", None)
        p.update(per_case=pc, score=score(pc), score5=score(pc, MARK5), job=jid, batch=batch, clock="cached",
                 status=",".join(sorted({r.get("status", "?") for r in pc.values()})))
        arch.add(rnd, p["label"]["code"], p["title"] or "(untitled)", p["score"], p["status"], None, p["candidate"])
        ctl.update(arch, rnd, p["label"]["code"], p["score"], p["mode"])
        p["controller"] = ctl.log[-1]
        recs.append(p)
        (OUT / f"r{rnd:02d}" / f"{v}.json").write_text(json.dumps(p, indent=1, default=str))
        print(f"r{rnd:02d} {v}: [{p['label']['code']}] {p['title'][:70]} -> {p['score']} ({p['status']})", flush=True)


def group_loop(g, n, state):
    start = min(len(state[v][0]) for v in GROUPS[g]) + 1
    for rnd in range(start, n + 1):
        if llm.spent() > llm.BUDGET_USD - USD_RESERVE:
            print(f"stop {g}: model calls at {llm.spent():.2f} USD", flush=True)
            return
        group_round(g, rnd, n, state)
        print(f"after r{rnd:02d}-{g}: GPU {K.gpu_spent():.2f} A100-h, USD {llm.spent():.2f}", flush=True)


def rounds(n):
    K.sync()
    state = {v: (lambda recs: (recs, *rebuild(recs)))(load(v)) for v in VARIANTS}
    ts = [threading.Thread(target=group_loop, args=(g, n, state)) for g in GROUPS]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


if __name__ == "__main__":
    {"warmup": warmup, "controls": controls,
     "rounds": lambda: rounds(int(sys.argv[2]) if len(sys.argv) > 2 else 10)}[sys.argv[1]]()
