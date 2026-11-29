"""HX4 development rounds: one worker per round writes rep2-long's explore stage; each candidate is scored paired
against rep2-long(lib-v5) on 12 dev topologies x 2 optimizer seeds at 600 s (cached clock, Leonardo debug QOS).
Protocol: docs/research/2026-11-28-hx4-protocol.md.

    .venv/bin/python lab/hx4/orchestrate.py warmup | ref | null
    .venv/bin/python lab/hx4/orchestrate.py rounds 40     # resumes from saved records; checkpoints every 10 rounds
"""
import hashlib, json, os, sys, threading
from pathlib import Path

os.environ.setdefault("HX1_DATA", "hx4-20261128")  # model-call ledger in our data dir
os.environ.setdefault("HX1_BUDGET_USD", "30")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hx1"))
sys.path.insert(0, str(HERE))
import llm  # noqa: E402  (lab/hx1)
from sandbox import check  # noqa: E402
import brief, brief_v3 as B3, frame  # noqa: E402
import hx4_campaign as K  # noqa: E402
from hx4_controller import incumbent, next_mode  # noqa: E402,F401
import score as SC  # noqa: E402

WORKER, USD_RESERVE, EVERY = "sonnet", 1.5, 10
SYSTEM = "You are an AI research agent working on the project described by the user. Be concrete and practical."
OUT = K.DATA / "rounds"
NODES = 6  # 24 runs, one per A100


def results(dst, tag):
    return {K.key(c, o): K.read_result(dst, f"{K.key(c, o)}-{tag}") for c, _, o in K.PAIRS}


def slim(pc, dst, tag):
    out = {}
    for k, r in pc.items():
        out[k] = {f: r.get(f) for f in ("status", "error", "best_at", "evals", "lowfi_evals", "lowfi_by_nfreq",
                                         "first_eval_s", "stdout_tail", "library_n")}
        out[k]["commit_frac"] = K.commit_frac(dst, f"{k}-{tag}")
    return out


def warmup():
    K.sync()
    d = K.stage_cands("warm", {"warm.py": HERE.parent / "hx3/probes/warm.py"})
    lines = [K.ev_line(f"{c}-warm", f"{d}/warm.py", s, 900, 1) for c, s in K.DEV]
    jid, st, dst = K.run("warm", lines, 3, tag="hx4 warm")
    for c, _ in K.DEV:
        r = K.read_result(dst, f"{c}-warm")
        print(c, r.get("status"), "first_eval", r.get("first_eval_s"), "lowfi", r.get("first_lowfi_s"),
              "cache", (r.get("cache") or {}).get("state"), flush=True)


def ref(batch="ref"):
    """rep2-long verbatim (c4e591e3) with lib-v5 on every (topology, optimizer seed): run once, reused every round.
    Deviation v1: batch ref2 reruns it on the fully warm cache (ref had one compile-cache miss per run)."""
    K.sync()
    src = K.DATA / "cands" / "ref-src" / "rep2-long.py"
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(frame.rep2_code())
    d = K.stage_cands(batch, {"rep2-long.py": src})
    jid, st, dst = K.run(batch, K.dev_lines(batch, f"{d}/rep2-long.py"), NODES, tag=f"hx4 {batch}")
    pc = results(dst, batch)
    rec = dict(job=jid, state=st, sha256=frame.REP2_SHA, per_run=slim(pc, dst, batch),
               best_at={k: r.get("best_at") for k, r in pc.items()})
    (K.DATA / f"{batch}.json").write_text(json.dumps(rec, indent=1, default=str))
    print({k: (r.get("status"), (r.get("best_at") or {}).get("600")) for k, r in pc.items()})


def ref_best_at():
    p = K.DATA / "ref2.json"  # deviation v1: the warm-cache reference replaces ref.json once it exists
    return json.loads((p if p.exists() else K.DATA / "ref.json").read_text())["best_at"]


def rescore():
    """Deviation v1: rescore the null round and every scored round against ref2; the ref values stay as *_ref1."""
    paths = [K.DATA / "null.json"] + sorted(OUT.glob("r[0-9][0-9].json"))
    for p in paths:
        r = json.loads(p.read_text())
        ba = {k: v.get("best_at") for k, v in r["per_run"].items()}
        if "paired_ref1" not in r:
            r["paired_ref1"] = r["paired"]
            if "paired_300" in r:
                r["paired_300_ref1"] = r["paired_300"]
        r["paired"] = SC.paired(ba, ref_best_at())
        if "paired_300" in r:
            r["paired_300"] = SC.paired(ba, ref_best_at(), "300")
        p.write_text(json.dumps(r, indent=1, default=str))
        print(p.stem, "ref1", SC.fmt(r["paired_ref1"]), "| ref2", SC.fmt(r["paired"]), flush=True)


def null():
    """Round 0: the assembled base (frame + BASE_EXPLORE, same calls as rep2-long) scored like a candidate; its
    paired score is the same-code noise of the HX4 score."""
    K.sync()
    src = K.DATA / "cands" / "null-src" / "base.py"
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(frame.assemble(frame.BASE_EXPLORE))
    d = K.stage_cands("null", {"base.py": src})
    jid, st, dst = K.run("null", K.dev_lines("null", f"{d}/base.py"), NODES, tag="hx4 null")
    pc = results(dst, "null")
    p = SC.paired({k: r.get("best_at") for k, r in pc.items()}, ref_best_at())
    rec = dict(job=jid, state=st, paired=p, per_run=slim(pc, dst, "null"),
               code_sha256=hashlib.sha256(src.read_bytes()).hexdigest())
    (K.DATA / "null.json").write_text(json.dumps(rec, indent=1, default=str))
    print("null:", SC.fmt(p), flush=True)


def controls_text():
    out = []
    rb = [v.get("600") for v in ref_best_at().values()]
    if all(x is not None for x in rb):
        out.append(f"- rep2-long (lib-v5) itself averages {sum(rb) / len(rb):+.4f} at 10 min over the 24 runs.")
    p = K.DATA / "null.json"
    if p.exists():
        n = json.loads(p.read_text())["paired"]
        out.append(f"- Same code (BASE assembled in the frame) scored against rep2-long: {SC.fmt(n)}. Per topology "
                   "the same-code differences reach " + ", ".join(f"{v:+.3f}" for v in n["per_topology"].values())
                   + ". Differences of this size are noise.")
    return "\n".join(out)


def load():
    return [json.loads(p.read_text()) for p in sorted(OUT.glob("r[0-9][0-9].json"))]


def archive_text(recs):
    if not recs:
        return "Archive: empty (round 1)."
    lines = ["Archive (round, mode, paired score vs rep2-long, median commit fraction, title):"]
    for r in recs:
        cf = sorted(x for x in (v.get("commit_frac") for v in r["per_run"].values()) if x is not None)
        lines.append(f"- r{r['round']:02d}{' [family]' if r.get('phase') == 'v3-family' else ''} {r['mode']:9s} {SC.fmt(r['paired'])}; commit "
                     + (f"{cf[len(cf) // 2]:.2f}" if cf else "n/a") + f"; {r['title'][:90]}")
    inc = incumbent(recs)
    if inc:
        lines.append(f"Current best: round {inc['round']} ({SC.fmt(inc['paired'])}).")
    return "\n".join(lines)


def feedback(r):
    ref = ref_best_at()
    lines = [f"Result of the round-{r['round']} method ({r['title'][:80]}): {SC.fmt(r['paired'])}"]
    for k, v in r["per_run"].items():
        ba, rb = v.get("best_at") or {}, ref.get(k) or {}
        f = lambda x: f"{x:+.4f}" if x is not None else "none"  # noqa: E731
        lines.append(f"- {k}: {v.get('status')}, yours at 5/10 min {f(ba.get('300'))}/{f(ba.get('600'))}, rep2-long "
                     f"{f(rb.get('300'))}/{f(rb.get('600'))}, commit at {v.get('commit_frac')}, "
                     f"{v.get('evals', 0)} full and {v.get('lowfi_evals', 0)} low-fi rows")
        if v.get("error"):
            lines.append(f"  error: {str(v['error'])[-600:]}")
    tails = [v.get("stdout_tail") for v in r["per_run"].values() if v.get("stdout_tail")]
    if tails:
        lines.append(f"  output tail (first run): {tails[0][-500:]}")
    return "\n".join(lines)


def propose(rnd, n, recs, mode):
    v3 = rnd >= B3.V3_FROM  # deviation v3: family-choice retarget
    prompt = (B3 if v3 else brief).task_text(controls_text()) + "\n\n" + archive_text(recs)
    if recs:
        prompt += "\n\n" + feedback(recs[-1])
    prompt += f"\n\nPropose your explore stage for round {rnd} of {n}."
    inc = incumbent(recs)
    if v3:
        src = recs[-1] if mode == "exploit" else inc
        code = Path(src["explore"]).read_text() if src else frame.BASE_EXPLORE
        prompt += B3.MODES[mode].format(r=inc["round"] if inc else 0, code=code)
    elif mode == "normal" and inc:
        prompt += ("\nRefine and strengthen the current best explore stage (round "
                   f"{inc['round']}), keeping its mechanism:\n```python\n{Path(inc['explore']).read_text()}\n```")
    elif mode == "exploit":
        prompt += ("\nRefine and strengthen the last round's explore stage, keeping its mechanism:\n```python\n"
                   f"{Path(recs[-1]['explore']).read_text()}\n```")
    elif mode == "diversify":
        prompt += ("\nThe last rounds did not beat the current best. Propose a substantially different explore stage: "
                   "change the mechanism of at least one lever (starting set, fidelity ladder, cuts, respawn rule or "
                   "commit point), not only constants. The current best, for reference (do not resubmit it):\n"
                   f"```python\n{Path(inc['explore']).read_text() if inc else frame.BASE_EXPLORE}\n```")
    w = llm.call(prompt, WORKER, SYSTEM, f"worker:r{rnd}")
    title, mech, code = brief.parse(w["text"])
    d = K.DATA / "cands" / f"r{rnd:02d}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "explore.py").write_text(code or "")
    reason = frame.check_explore(code) if code else "no python block found"
    full = frame.assemble(code, with_table=v3) if code and not reason else ""
    reason = reason or check(full)
    (d / "cand.py").write_text(full)
    return dict(round=rnd, mode=mode, phase="v3-family" if v3 else "v1", prompt=prompt, prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                response=w["text"], worker_cost=w["cost"], usage=w["envelope"].get("usage"), title=title,
                mechanism=mech, explore=str(d / "explore.py"), candidate=str(d / "cand.py"),
                code_sha256=hashlib.sha256((code or "").encode()).hexdigest(), check=reason)


def one_round(rnd, n, recs):
    mode = next_mode(recs)
    p = propose(rnd, n, recs, mode)
    prev = [r for r in recs if r["code_sha256"] == p["code_sha256"] and not p["check"]]
    if prev:
        p.update(per_run=prev[-1]["per_run"], duplicate_of=prev[-1]["round"], job=None)
    elif p["check"]:
        p.update(per_run={K.key(c, o): dict(status="rejected", error=p["check"]) for c, _, o in K.PAIRS}, job=None)
    else:
        batch = f"r{rnd:02d}"
        d = K.stage_cands(batch, {"cand.py": p["candidate"]})
        jid, st, dst = K.run(batch, K.dev_lines("cand", f"{d}/cand.py"), NODES, tag="hx4 dev")
        p.update(per_run=slim(results(dst, "cand"), dst, "cand"), job=jid, job_state=st)
    p["paired"] = SC.paired({k: v.get("best_at") for k, v in p["per_run"].items()}, ref_best_at())
    p["paired_300"] = SC.paired({k: v.get("best_at") for k, v in p["per_run"].items()}, ref_best_at(), "300")
    p["clock"] = "cached"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"r{rnd:02d}.json").write_text(json.dumps(p, indent=1, default=str))
    recs.append(p)
    inc = incumbent(recs)
    print(f"r{rnd:02d} {mode}: {p['title'][:70]} -> {SC.fmt(p['paired'])} | best r{inc['round'] if inc else '-'} "
          f"{SC.fmt(inc['paired']) if inc else ''} | GPU {K.gpu_spent():.1f} A100-h, USD {llm.spent():.2f}", flush=True)


def rounds(n):
    import holdout as HO
    K.sync()
    recs = load()
    # HX4_NO_RESUME=1: pending checkpoints are being run by a separate holdout process (lab/hx4/holdout.py resume)
    threads = [] if os.environ.get("HX4_NO_RESUME") else [HO.resume_thread(k) for k in HO.pending()]
    for rnd in range(len(recs) + 1, n + 1):
        if HO.stopped():
            print(f"stop rule met before round {rnd}: {HO.stopped()}", flush=True)
            break
        if llm.spent() > llm.BUDGET_USD - USD_RESERVE:
            print(f"stop: model calls at {llm.spent():.2f} USD", flush=True)
            break
        one_round(rnd, n, recs)
        if rnd % EVERY == 0:
            HO.freeze(rnd // EVERY, incumbent(recs))
            threads.append(HO.resume_thread(rnd // EVERY))
    for t in threads:
        if t is not None:
            t.join()
    print("rounds finished; stop state:", HO.stopped(), flush=True)


if __name__ == "__main__":
    {"warmup": warmup, "ref": ref, "ref2": lambda: ref("ref2"), "rescore": rescore, "null": null,
     "rounds": lambda: rounds(int(sys.argv[2]) if len(sys.argv) > 2 else 40)}[sys.argv[1]]()
