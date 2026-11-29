"""HX4 holdout on Galvani: rep2-long(lib-v5) once, and every 10 rounds the frozen dev-best, on fresh set 4 at 1800 s
(no cache), optimizer seeds 1 and 2; paired readout and the pre-registered stop rule.

    .venv/bin/python lab/hx4/holdout.py sync | check | smoke | ref | status | readout
Every job goes through lab/hx4/galvani/submit.sh (held submit, nonce, ledger, verify, release). Only job IDs recorded
in galvani-jobs.json are queried or pulled. At most CAP of our Galvani jobs (all campaigns) queued or running.
"""
import hashlib, json, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
sys.path.insert(0, str(HERE))
import cluster_galvani as G  # noqa: E402
import frame  # noqa: E402
import score as SC  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/hx4-20261128"
JOBS, CK = DATA / "galvani-jobs.json", DATA / "checkpoints"
R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx4"
RSRC, RRUNS, RF2 = f"{R}/src", f"{R}/runs", f"{R}/fused2"
LIB = "assets/lib-v5.json"
CAP, BUDGET, MINUTES, OPT_SEEDS, MARK = 36, 1800, 50, (1, 2), "1800"  # owner Nov 28 evening: 36 across campaigns
HX3 = ["evaluator.py", "budget.py", "jaxcache.py", "blocks.py"]
_LOCK = threading.Lock()


def cases():
    return [(c["case"], c["topology_seed"]) for c in json.loads((DATA / "fresh4-cases.json").read_text())["cases"]]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def note(line):
    with open(DATA / "galvani-submitted.txt", "a") as fh:
        fh.write(line.rstrip() + "\n")


def local_files():
    out = {f"{RSRC}/{f}": ROOT / "lab/hx3" / f for f in HX3}
    out |= {f"{RSRC}/hx1/{f}": ROOT / "lab/hx1" / f for f in ("evaluator.py", "context.py", "sandbox.py")}
    out |= {f"{RSRC}/job.sbatch": HERE / "galvani/job.sbatch", f"{RSRC}/submit.sh": HERE / "galvani/submit.sh",
            f"{RSRC}/train-v1.json": F2 / "data/hx1-20261126/train-v1.json"}
    out |= {f"{RF2}/{f}": F2 / f for f in ("s2ft_base.py", "skeleton_moves.py", "kl_sweep.py")}
    out[f"{RF2}/{LIB}"] = F2 / "data" / LIB
    return out


def sync():
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {R} {RSRC}/hx1 {RSRC}/cands {RRUNS} {R}/slurm {RF2}/assets")
    rs = lambda srcs, dst: G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx",  # noqa: E731
                                          *map(str, srcs), dst], timeout=900)
    rs([ROOT / "lab/hx3" / f for f in HX3] + [HERE / "galvani/job.sbatch", HERE / "galvani/submit.sh",
                                               F2 / "data/hx1-20261126/train-v1.json"], f"{G.HOST}:{RSRC}/")
    rs([ROOT / "lab/hx1" / f for f in ("evaluator.py", "context.py", "sandbox.py")], f"{G.HOST}:{RSRC}/hx1/")
    rs(sorted(F2.glob("*.py")), f"{G.HOST}:{RF2}/")
    rs([F2 / "data" / LIB], f"{G.HOST}:{RF2}/assets/")


def check():
    want = {k: sha(v) for k, v in local_files().items()}
    out = G.retry(G.ssh, "sha256sum " + " ".join(want) + f"; find {R}/../differometor-fast/src -name '*.py' | sort | "
                  "xargs sha256sum | sha256sum")
    lines = out.strip().splitlines()
    got = {l.split()[1]: l.split()[0] for l in lines[:-1]}
    diff = {k: (v, got.get(k)) for k, v in want.items() if got.get(k) != v}
    rec = dict(checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), remote=got,
               differometor_fast_tree=lines[-1].split()[0], differences=diff)
    (DATA / "galvani-source-identity.json").write_text(json.dumps(rec, indent=1))
    assert not diff, diff
    return rec


def ours():
    return len(G.retry(G.ssh, "squeue -u $USER -h -o %i").split())


def stage(local, rel):
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {RSRC}/cands/{Path(rel).parent.name}")
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--chmod=go-rwx", str(local), f"{G.HOST}:{RSRC}/{rel}"])
    got = G.retry(G.ssh, f"sha256sum {RSRC}/{rel}").split()[0]
    assert got == sha(local), (rel, got)


def submit_one(batch, name, seed, oseed, cand_rel, budget, minutes):
    """One sbatch attempt per task (the controller's reserve/ledger refuses a second one). Idempotent by task."""
    task = f"{batch}-{name}"
    with _LOCK:
        rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
        if task in {j["task"] for j in rec["jobs"]}:
            return
    while ours() >= CAP:
        time.sleep(120)
    out = G.ssh(f"bash {RSRC}/submit.sh {task} hx4 {name} {seed} {oseed} {cand_rel} {budget} {RRUNS}/{batch} "
                f"00:{minutes:02d}:00 8 {LIB}", timeout=240)
    jid = out.strip().splitlines()[-1]
    assert jid.isdigit(), out
    led = json.loads(G.ssh(f"cat /mnt/lustre/work/gehler/gfh527/.learn2design/slurm-controller/hx4/ledger/{task}.json"))
    assert int(led["topology_seed"]) == seed and int(led["optimizer_seed"]) == oseed, led
    with _LOCK:
        rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
        rec["jobs"].append(dict(task=task, batch=batch, name=name, topology_seed=seed, optimizer_seed=oseed, id=jid,
                                candidate=cand_rel, candidate_sha256=led["candidate_sha256"], budget=budget,
                                submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
        JOBS.write_text(json.dumps(rec, indent=1))
    note(f"hx4 galvani {task}: {jid} (a100-galvani normal, {minutes} min) submitted {time.strftime('%b %d %H:%M %Z')}")
    print(task, jid, flush=True)


def submit_batch(batch, local_cand):
    rel = f"cands/{batch}/cand.py"
    stage(local_cand, rel)
    for c, s in cases():
        for o in OPT_SEEDS:
            submit_one(batch, SC_key(c, o), s, o, rel, BUDGET, MINUTES)


def SC_key(c, o):
    return f"{c}-s{o}"


def states(batch=None):
    rec = json.loads(JOBS.read_text())
    js = [j for j in rec["jobs"] if batch is None or j["batch"] == batch]
    if not js:
        return js, {}
    out = G.retry(G.ssh, f"sacct -X -n -P -j {','.join(j['id'] for j in js)} -o JobID,State,Elapsed")
    return js, {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def wait(batch, poll=300):
    while True:
        js, st = states(batch)
        if js and not [j for j in js if st.get(j["id"], ["PENDING"])[0].split()[0] in G.TERMINAL_WAIT]:
            return
        time.sleep(poll)


def pull(batch):
    dst = DATA / "raw-galvani" / batch
    dst.mkdir(parents=True, exist_ok=True)
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", f"{G.HOST}:{RRUNS}/{batch}/", f"{dst}/"], timeout=900)
    return dst


def ledger():
    js, st = states()
    led = {j["id"]: dict(task=j["task"], state=st[j["id"]][0], elapsed=st[j["id"]][1],
                         a100_h=round(G._secs(st[j["id"]][1]) / 3600, 3))
           for j in js if j["id"] in st and st[j["id"]][0].split()[0] not in G.TERMINAL_WAIT}
    (DATA / "gpu_ledger_galvani.json").write_text(json.dumps(led, indent=1))
    return sum(v["a100_h"] for v in led.values())


def best_at(batch):
    dst = pull(batch)
    return {SC_key(c, o): G.read_result(dst, SC_key(c, o)).get("best_at") for c, _ in cases() for o in OPT_SEEDS}


def ref():
    src = DATA / "cands" / "ref-src" / "rep2-long.py"
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(frame.rep2_code())
    submit_batch("h-ref", src)


def smoke():
    """Infrastructure smoke (not scored): rep2-long on R3 c2 (a development case), 600 s, optimizer seed 1."""
    src = DATA / "cands" / "ref-src" / "rep2-long.py"
    src.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(frame.rep2_code())
    stage(src, "cands/smoke/cand.py")
    submit_one("smoke", "r3-c2-s1", 650941223, 1, "cands/smoke/cand.py", 600, 25)


# ---- checkpoints (called from orchestrate.rounds) ----
def freeze(k, inc):
    """Freeze the dev-best before any of its holdout runs exist (checkpoints/ckK.json, never rewritten)."""
    CK.mkdir(parents=True, exist_ok=True)
    p = CK / f"ck{k}.json"
    if p.exists():
        return
    p.write_text(json.dumps(dict(checkpoint=k, round=inc["round"], title=inc["title"], dev=inc["paired"],
                                 candidate=inc["candidate"], code_sha256=sha(inc["candidate"]),
                                 frozen_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), indent=1))


def pending():
    return sorted(int(p.stem[2:]) for p in CK.glob("ck[0-9]*.json") if "result" not in json.loads(p.read_text()))


def run_checkpoint(k):
    p = CK / f"ck{k}.json"
    ck = json.loads(p.read_text())
    prev = [json.loads(q.read_text()) for q in CK.glob("ck[0-9]*.json")]
    same = [c for c in prev if c["code_sha256"] == ck["code_sha256"] and "result" in c]
    if same:
        ck["result"], ck["reused_from"] = same[0]["result"], same[0]["checkpoint"]
    else:
        submit_batch(f"h-ck{k}", Path(ck["candidate"]))
        wait("h-ref")
        wait(f"h-ck{k}")
        ref_b, cand_b = best_at("h-ref"), best_at(f"h-ck{k}")
        ck["result"] = {m: SC.paired(cand_b, ref_b, m) for m in (MARK, "900")}
        ck["result"]["abs"] = dict(cand=cand_b, ref=ref_b)
    ck["fails"] = SC.fails_holdout(ck["result"][MARK])
    ck["gpu_galvani_total"] = ledger()
    p.write_text(json.dumps(ck, indent=1))
    print(f"checkpoint {k} (r{ck['round']}): {SC.fmt(ck['result'][MARK])} at 1800 s; fails={ck['fails']}", flush=True)


def resume_thread(k):
    t = threading.Thread(target=run_checkpoint, args=(k,), daemon=False)
    t.start()
    return t


def stopped():
    """Stop rule: two consecutive checkpoints whose current best fails to beat rep2-long on fresh set 4."""
    cks = {int(p.stem[2:]): json.loads(p.read_text()) for p in CK.glob("ck[0-9]*.json")}
    for k in sorted(cks):
        a, b = cks[k], cks.get(k + 1)
        if b and a.get("fails") and b.get("fails"):
            return f"checkpoints {k} and {k + 1} fail"
    return None


def readout():
    for p in sorted(CK.glob("ck[0-9]*.json")):
        ck = json.loads(p.read_text())
        r = ck.get("result")
        print(f"ck{ck['checkpoint']} r{ck['round']} dev {SC.fmt(ck['dev'])}",
              *(f"| {m} s {SC.fmt(r[m])}" for m in (MARK, "900")) if r else ("| pending",))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"sync": sync, "check": lambda: print(json.dumps(check()["differences"])), "smoke": smoke, "ref": ref,
     "resume": lambda: [t.join() for t in [resume_thread(k) for k in pending()]],
     "readout": readout, "ledger": lambda: print(f"{ledger():.2f} A100-h"),
     "status": lambda: [print(j["task"], j["id"], *s.get(j["id"], ["?"])) for js, s in [states()] for j in js]}[a[0]]()
