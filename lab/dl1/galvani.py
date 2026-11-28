"""DL1 Galvani replicate (protocol addendum): lib-v4 and lib-v5 rep2-long-30 on the ten Round 4 cases, one A100 each.

    .venv/bin/python lab/dl1/galvani.py sync | check
    .venv/bin/python lab/dl1/galvani.py submit smoke|r4     # waits while >= CAP of our Galvani jobs are queued/running
    .venv/bin/python lab/dl1/galvani.py status | wait | pull | ledger

Every job goes through lab/dl1/galvani/submit.sh (held submit, nonce, ledger, verify, release). Only job IDs recorded
in galvani-jobs.json are queried or pulled; no other job is touched.
"""
import hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster_galvani as G  # noqa: E402  (ssh/rsync/retry/state/_secs helpers only)

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/dl1-20261128"
JOBS = DATA / "galvani-jobs.json"
R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/dl1"
RSRC, RRUNS, RF2 = f"{R}/src", f"{R}/runs", f"{R}/fused2"
REP2 = F2 / "data/hx1-20261126/cands/followup/rep2-long.py"
REP2_SHA = "c4e591e349e3e57a912dfb15d4aff514d2653113098b59008e1f5c111fc81dc0"
LIBS = {"v4": "assets/lib-v4.json", "v5": "assets/lib-v5.json"}
R4 = [(f"r4-c{l.split()[0]}", int(l.split()[1])) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
CAP = 20  # all our Galvani jobs queued or running (cooling limit, owner Nov 28)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def note(line):
    with open(DATA / "galvani-submitted.txt", "a") as fh:
        fh.write(line.rstrip() + "\n")


def sync():
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {R} {RSRC}/cands {RRUNS} {R}/slurm {RF2}/assets")
    files = [ROOT / "lab/hx1" / f for f in ("evaluator.py", "context.py", "sandbox.py")] + \
            [HERE / "galvani/job.sbatch", HERE / "galvani/submit.sh", F2 / "data/hx1-20261126/train-v1.json"]
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *map(str, files), f"{G.HOST}:{RSRC}/"],
            timeout=600)
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", str(REP2), f"{G.HOST}:{RSRC}/cands/"])
    py = sorted(str(p) for p in F2.glob("*.py"))
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *py, f"{G.HOST}:{RF2}/"], timeout=600)
    libs = [str(F2 / "data" / l) for l in LIBS.values()]
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *libs, f"{G.HOST}:{RF2}/assets/"],
            timeout=900)


def check():
    want = {f"{RSRC}/{f}": sha(ROOT / "lab/hx1" / f) for f in ("evaluator.py", "context.py", "sandbox.py")}
    want |= {f"{RSRC}/cands/rep2-long.py": REP2_SHA, f"{RSRC}/train-v1.json": sha(F2 / "data/hx1-20261126/train-v1.json"),
             f"{RSRC}/job.sbatch": sha(HERE / "galvani/job.sbatch"), f"{RSRC}/submit.sh": sha(HERE / "galvani/submit.sh")}
    want |= {f"{RF2}/{f}": sha(F2 / f) for f in ("s2ft_base.py", "skeleton_moves.py", "kl_sweep.py")}
    want |= {f"{RF2}/{l}": sha(F2 / "data" / l) for l in LIBS.values()}
    out = G.retry(G.ssh, "sha256sum " + " ".join(want) + f"; find {R}/../differometor-fast/src -name '*.py' | sort | "
                  "xargs sha256sum | sha256sum")
    lines = out.strip().splitlines()
    got = {l.split()[1]: l.split()[0] for l in lines[:-1]}
    diff = {k: (v, got.get(k)) for k, v in want.items() if got.get(k) != v}
    rec = dict(checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), remote=got,
               differometor_fast_tree=lines[-1].split()[0], differences=diff)
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "galvani-source-identity.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(dict(differences=diff, differometor_fast_tree=rec["differometor_fast_tree"]), indent=1))
    assert not diff, diff


def plan(which):
    if which == "smoke":
        return [("smoke2", "r3-c2-v5", 650941223, "v5", 600, 20)]  # smoke (3175648) ran seed 0: argument bug, fixed
    return [("r4", f"{c}-{arm}", t, arm, 1800, 45) for c, t in R4 for arm in ("v4", "v5")]


def ours():
    return len(G.retry(G.ssh, "squeue -u $USER -h -o %i").split())


def submit(which):
    sync()
    check()
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
    done = {j["task"] for j in rec["jobs"]}
    for batch, name, seed, arm, bud, mins in plan(which):
        task = f"{batch}-{name}"
        if task in done:
            continue
        while ours() >= CAP:
            time.sleep(120)
        # one sbatch attempt per task (the controller's reserve/ledger refuses a second one)
        out = G.ssh(f"bash {RSRC}/submit.sh {task} hx1 {name}-rep2-long {seed} 0 cands/rep2-long.py {bud} {RRUNS}/{batch} "
                    f"00:{mins:02d}:00 8 {LIBS[arm]}", timeout=240)
        jid = out.strip().splitlines()[-1]
        assert jid.isdigit(), out
        led = json.loads(G.ssh(f"cat /mnt/lustre/work/gehler/gfh527/.learn2design/slurm-controller/dl1/ledger/{task}.json"))
        assert int(led["topology_seed"]) == seed and led["library"] == LIBS[arm], led
        rec["jobs"].append(dict(task=task, batch=batch, name=f"{name}-rep2-long", arm=arm, topology_seed=seed, id=jid,
                                library=LIBS[arm], budget=bud, submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
        JOBS.write_text(json.dumps(rec, indent=1))
        note(f"dl1 galvani {task}: {jid} (a100-galvani normal, {mins} min, {LIBS[arm]}) submitted {time.strftime('%b %d %H:%M %Z')}")
        print(task, jid, flush=True)


def states():
    rec = json.loads(JOBS.read_text())
    out = G.retry(G.ssh, f"sacct -X -n -P -j {','.join(j['id'] for j in rec['jobs'])} -o JobID,State,Elapsed")
    return rec, {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def status():
    rec, st = states()
    for j in rec["jobs"]:
        print(j["task"], j["id"], *st.get(j["id"], ["?"]))


def wait(poll=300):
    while True:
        rec, st = states()
        if not [j for j in rec["jobs"] if st.get(j["id"], ["PENDING"])[0].split()[0] in G.TERMINAL_WAIT]:
            return
        time.sleep(poll)


def pull():
    for b in sorted({j["batch"] for j in json.loads(JOBS.read_text())["jobs"]}):
        dst = DATA / "raw-galvani" / b
        dst.mkdir(parents=True, exist_ok=True)
        G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", f"{G.HOST}:{RRUNS}/{b}/", f"{dst}/"], timeout=900)


def ledger():
    rec, st = states()
    led = {j["id"]: dict(task=j["task"], state=st[j["id"]][0], elapsed=st[j["id"]][1],
                         a100_h=round(G._secs(st[j["id"]][1]) / 3600, 3))
           for j in rec["jobs"] if j["id"] in st and st[j["id"]][0].split()[0] not in G.TERMINAL_WAIT}
    (DATA / "gpu_ledger_galvani.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} finished Galvani jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"sync": sync, "check": check, "status": status, "wait": wait, "pull": pull, "ledger": ledger,
     "submit": lambda: submit(a[1])}[a[0]]()
