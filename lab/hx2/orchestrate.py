"""HX2 development rounds (Step 3): one arm, 20 rounds, the HX2 controller. Galvani, one A100 per evaluation (moved
from Leonardo debug QOS on Nov 27 at the owner's request; HX2_SITE=leonardo restores the original placement).

    .venv/bin/python lab/hx2/orchestrate.py round0       # control on the hidden cases + control re-run on dev cases
    .venv/bin/python lab/hx2/orchestrate.py rounds [N]   # rounds 1..N, resumes from data/hx2-20261127/rounds/
"""
import hashlib, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("HX1_DATA", "hx2-20261127")  # hx1's llm ledger -> HX2 data dir (before importing llm)
os.environ.setdefault("HX1_BUDGET_USD", "30")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sites as S  # noqa: E402  (also puts lab/hx1 on sys.path)
import controller as K  # noqa: E402
import measures as M  # noqa: E402
import prompts as P  # noqa: E402
from bounds import with_bounds  # noqa: E402
from thresholdout import Thresholdout  # noqa: E402
import labeller, llm  # noqa: E402
from sandbox import check  # noqa: E402
from task import parse, task_text  # noqa: E402

DEV = [("r3-c2", 650941223), ("r3-c4", 1363760596)]
HIDDEN = [("r3-c5", 1795982962), ("r3-c8", 1410548495)]  # drawn with default_rng(20261127), never shown to workers
ROUNDS, BUDGET, MARK = int(os.environ.get("HX2_ROUNDS", "20")), 900, "900"
WORKER, LABELLER = "sonnet", "opus"
STEP3_CAP = float(os.environ.get("HX2_STEP3_CAP", "42"))  # A100-h for round 0 and the rounds (re-runs included)
LEDGER = "gpu_step3.json"
SYSTEM = "You are an AI research agent working on the project described by the user. Be concrete and practical."
OUT = S.DATA / "rounds"
D1 = S.F2 / "data/hx1-20261126"
SEEDS = dict(dict(DEV), **dict(HIDDEN))


def step3_spent():
    p = S.DATA / LEDGER
    return sum(v["gpu_h"] for v in json.loads(p.read_text()).values()) if p.exists() else 0.0


SITE = os.environ.get("HX2_SITE", "galvani")  # owner, Nov 27: "shift then more runs to Galvani" (from round 1 on)


def run(batch, jobs, gpus):
    """One evaluation per job on Galvani (default) or one Leonardo debug node; returns ({name: record}, job id)."""
    def seed_of(n):
        return SEEDS[n.rsplit("-", 1)[0] if n.endswith("-rr") else n]
    if SITE == "galvani":
        res, ids = S.gal_run(f"hx2-g-{batch[4:]}", jobs, LEDGER)
        print(f"{batch}: galvani jobs {','.join(ids)}", flush=True)
        return {n: with_bounds(r, seed_of(n)) for n, r in res.items()}, ",".join(ids)
    jid = S.leo_submit(batch, jobs, minutes=30, gpus=gpus)
    print(f"{batch}: job {jid}", flush=True)
    st, el = S.L.wait(jid)
    S.book(LEDGER, jid, S.L.gpu_hours(el, gpus), f"leonardo A100 ({gpus} GPUs, debug)")
    S.note(f"hx2 {batch}: {jid} {st} {el}")
    dst = S.L.pull(batch)
    return {n: with_bounds(S.L.read_result(dst, n), seed_of(n)) for n, *_ in jobs}, jid


def val(r):
    return (r.get("best_at") or {}).get(MARK)


def round0():
    ctl = str(S.HX1 / "controls/lib_halving.py")
    jobs = [(c, s, ctl, BUDGET, None) for c, s in HIDDEN] + [(f"{c}-rr", s, ctl, BUDGET, 1000) for c, s in DEV]
    res, jid = run("hx2-r00", jobs, 4)
    orig = {c: with_bounds(json.loads((D1 / f"raw/r00/{c}-lib_halving.json").read_text()), s) for c, s in DEV}
    out = dict(job=jid, hidden={c: val(res[c]) for c, _ in HIDDEN},
               dev_runs={c: [val(orig[c]), val(res[f"{c}-rr"])] for c, _ in DEV},
               pairs={c: [M.fingerprint(orig[c]), M.fingerprint(res[f"{c}-rr"])] for c, _ in DEV})
    (S.DATA / "round0.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "pairs"}, indent=1))


def controls_text():
    d = json.loads((D1 / "controls.json").read_text())
    desc = dict(lib_halving="every library transplant, successive-halving Adam (100/300/1000 steps, keep 1/4, "
                            "then best 16)", resonly_halving="2048 rule-built power-routing starts with resonant "
                                                             "tunings, same halving schedule")
    return "\n".join(f"- {desc[k]}: {v['score']:+.4f}" for k, v in d.items())


def load():
    return [json.loads(p.read_text()) for p in sorted(OUT.glob("r[0-9][0-9].json"))]


def thresholdout(recs, r0):
    t = Thresholdout()
    for r in recs:
        if "adv" in r:
            t.query(f"r{r['round']:02d}", *r["adv"])
    return t


V3_FROM = 11


def v3_tolerance(rnd):
    """Deviation v3 (owner, Nov 27): from round 11 the gate tolerates a per-case loss up to the Step-2 re-run noise
    (v3-tolerance.json, committed before round 11 was scored). Rounds before 11 keep tolerance 0."""
    if rnd < V3_FROM:
        return 0.0
    return float(json.loads((S.DATA / "v3-tolerance.json").read_text())["tolerance"])


def phi(rec, inc, r0):
    """Deviation v2 query: candidate minus reference on development (first runs vs the reference's confirmed mean)
    and on hidden cases. Reference = incumbent, or the control before there is one."""
    first = [v[0] for v in (rec.get("runs") or {}).values()]
    hid = list(rec["hidden"].values())
    if not first or None in first or None in hid:
        return [None, None]
    ref_dev = M.confirmed(inc["runs"] if inc else r0["dev_runs"])[0]
    ref_hid = list((inc["hidden"] if inc else r0["hidden"]).values())
    return [sum(first) / len(first) - ref_dev, sum(hid) / len(hid) - sum(ref_hid) / len(ref_hid)]


def thresholdout_v2(recs):
    t = Thresholdout()
    for r in recs:
        if "q" in r:
            t.query_sign(f"r{r['round']:02d}", *r["q"])
    return t


def replay_v2():
    """Deviation v2 (Nov 27): re-decide signal and incumbent of the saved rounds in order under the v2 query; the
    original v1 fields are kept under rec['v1']. Lines and modes are unchanged (they were the rounds' prompts)."""
    r0 = json.loads((S.DATA / "round0.json").read_text())
    recs, done = load(), []
    for rec in recs:
        rec.setdefault("v1", {k: rec.get(k) for k in ("signal", "incumbent", "gate")})
        inc = K.incumbent(done)
        rec["q"] = phi(rec, inc, r0)
        rec["signal"] = thresholdout_v2(done).query_sign(f"r{rec['round']:02d}", *rec["q"])
        two = all(len(v) >= 2 and None not in v for v in rec["runs"].values())
        if K.challenger(rec, done) and two:
            rec["incumbent"], rec["gate"] = K.decide_incumbent(rec, done)
        else:
            rec["incumbent"] = False
            rec["gate"] = "challenger without a re-run (v1 placement)" if K.challenger(rec, done) else "not a challenger"
        done.append(rec)
        (OUT / f"r{rec['round']:02d}.json").write_text(json.dumps(rec, indent=1, default=str))
        print(f"r{rec['round']:02d}: q {rec['q']} signal {rec['signal']} incumbent {rec['incumbent']} ({rec['gate']})")


def advantage(runs_first, ref):
    v = [runs_first[c] - ref[c] for c in ref if runs_first.get(c) is not None]
    return None if len(v) < len(ref) else sum(v) / len(v)


def one_round(rnd, recs, r0):
    mode, detail = K.next_mode(recs)
    prompt = (f"{task_text(controls_text())}\n{P.RULES}\n{P.archive(recs)}\n\nPropose your method for round {rnd} "
              f"of {ROUNDS}.{P.instruction(mode, detail, recs)}")
    pp = OUT / f"r{rnd:02d}.proposal.json"  # saved before any job, so a restart reuses the proposal and its jobs
    if pp.exists():
        w = json.loads(pp.read_text())
    else:
        w = {k: v for k, v in llm.call(prompt, WORKER, SYSTEM, f"worker:hx2:r{rnd}").items() if k != "envelope"}
        OUT.mkdir(parents=True, exist_ok=True)
        pp.write_text(json.dumps(w))
    title, mech, code = parse(w["text"])
    cand = OUT / f"r{rnd:02d}.py"
    cand.write_text(code or "")
    sha = hashlib.sha256((code or "").encode()).hexdigest()
    rec = dict(round=rnd, mode=mode, detail=detail, prompt=prompt, response=w["text"], worker_cost=w["cost"],
               title=title, mechanism=mech, candidate=str(cand), code_sha256=sha,
               check=check(code) if code else "no python block found", scaffold=M.scaffold(code) if code and not
               (check(code) if code else True) else None)
    dup = next((r for r in recs if r["code_sha256"] == sha and not rec["check"]), None)
    with ThreadPoolExecutor(1) as ex:
        lab = ex.submit(labeller.label, title, mech, code or w["text"], f"label:hx2:r{rnd}", LABELLER)
        if rec["check"]:
            res = {c: dict(status="rejected", error=rec["check"]) for c in SEEDS}
        elif dup:
            res, rec["duplicate_of"] = dup["raw"], dup["round"]
        else:
            res, rec["job"] = run(f"hx2-r{rnd:02d}", [(c, s, str(cand), BUDGET, None) for c, s in DEV + HIDDEN], 4)
        rec["label"] = {k: lab.result()[k] for k in ("code", "secondary", "confidence", "cost")}
    rec["raw"] = res
    rec["dev_raw"] = {c: res[c] for c, _ in DEV}
    rec["runs"] = {c: [val(res[c])] for c, _ in DEV}
    rec["fps"] = {c: [M.fingerprint(res[c])] for c, _ in DEV if res[c].get("best_x")}
    rec["hidden"] = {c: val(res[c]) for c, _ in HIDDEN}  # never shown to the worker
    ctl_dev = M.confirmed(r0["dev_runs"])[1]
    rec["adv"] = [advantage({c: v[0] for c, v in rec["runs"].items()}, ctl_dev), advantage(rec["hidden"], r0["hidden"])]
    rec["q"] = phi(rec, K.incumbent(recs), r0)  # deviation v2 (from round 10); rec["adv"] kept for the record
    rec["signal"] = thresholdout_v2(recs).query_sign(f"r{rnd:02d}", *rec["q"])
    env = K.envelope(recs, [tuple(v) for v in r0["pairs"].values()])
    rec["envelope"] = env
    rec["cluster"], rec["novel"], rec["nearest"] = K.assign_cluster(rec, recs, env)
    rec["rerun"] = K.challenger(rec, recs) and not dup
    if rec["rerun"]:
        rr, rec["rerun_job"] = run(f"hx2-r{rnd:02d}-rr", [(f"{c}-rr", s, str(cand), BUDGET, 1000 + rnd)
                                                          for c, s in DEV], 2)
        for c, _ in DEV:
            rec["runs"][c].append(val(rr[f"{c}-rr"]))
            if c in rec["fps"] and rr[f"{c}-rr"].get("best_x"):
                rec["fps"][c].append(M.fingerprint(rr[f"{c}-rr"]))
        rec["rerun_raw"] = {c: {k: v for k, v in rr[f"{c}-rr"].items() if k != "trace"} for c, _ in DEV}
        if any(v[1] is None for v in rec["runs"].values()):
            rec["incumbent"], rec["gate"] = False, "re-run not feasible on every case"
        else:
            rec["incumbent"], rec["gate"] = K.decide_incumbent(rec, recs, v3_tolerance(rnd))
    rec["line"] = K.line_for(mode, detail, rec, recs)
    (OUT / f"r{rnd:02d}.json").write_text(json.dumps(rec, indent=1, default=str))
    m = M.confirmed(rec["runs"])[0]
    print(f"r{rnd:02d} {mode}: B{rec['cluster']} novel={rec['novel']} [{rec['label']['code']}] {title[:60]} -> "
          f"{m} signal={rec['signal']} incumbent={rec.get('incumbent')} line={rec['line']}", flush=True)
    return rec


def rounds(n):
    r0 = json.loads((S.DATA / "round0.json").read_text())
    recs = load()
    for rnd in range(len(recs) + 1, n + 1):
        if rnd >= V3_FROM and not (S.DATA / "v3-tolerance.json").exists():
            print("stop: v3 tolerance not set before round 11", flush=True)
            return
        if step3_spent() + 2.0 > STEP3_CAP:
            print(f"stop: step 3 at {step3_spent():.1f} A100-h", flush=True)
            return
        if llm.spent() > llm.BUDGET_USD - 4.0:
            print(f"stop: model calls at {llm.spent():.2f} USD", flush=True)
            return
        recs.append(one_round(rnd, recs, r0))
        print(f"after r{rnd:02d}: step 3 {step3_spent():.2f} A100-h, HX2 total {S.spent():.2f}, "
              f"USD {llm.spent():.2f}", flush=True)


if __name__ == "__main__":
    {"round0": round0, "replay-v2": replay_v2, "rounds": lambda: rounds(int(sys.argv[2]) if len(sys.argv) > 2 else ROUNDS)}[sys.argv[1]]()
