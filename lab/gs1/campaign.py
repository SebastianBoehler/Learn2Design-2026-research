"""GS1 (docs/research/2026-11-28-gs1-protocol.md): plan, submit, wait and pull the global-search-first runs.

    .venv/bin/python lab/gs1/campaign.py plan                 # writes data/gs1-20261128/plan/*.txt and plan.json
    .venv/bin/python lab/gs1/campaign.py submit leo-4h|leo-30|smoke [--debug]
    .venv/bin/python lab/gs1/campaign.py galvani-queue        # writes the Galvani lane-chain task file
    .venv/bin/python lab/gs1/campaign.py status | wait | pull | ledger

Leonardo plumbing is lab/hx1/cluster.py's (one multiplexed SSH master, retries on transport errors). Only jobs this
module submitted (recorded in jobs.json by ID) are queried or pulled; nothing else on the account is touched.
"""
import hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster as HX  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gs1-20261128"
PLAN = DATA / "plan"
JOBS = DATA / "jobs.json"
RSRC, RRUNS = f"{HX.L}/src/gs1", f"{HX.L}/runs/gs1"
REP2 = F2 / "data/hx1-20261126/cands/followup/rep2-long.py"
REP2_SHA = "c4e591e349e3e57a912dfb15d4aff514d2653113098b59008e1f5c111fc81dc0"
STEERED = "--steered frozen/steered-r14.py"
R4 = [(f"r4-c{l.split()[0]}", int(l.split()[1]), int(l.split()[2]))
      for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
TX_MISSING = ("tx-c5", "tx-c6", "tx-c8", "tx-c10")  # HX2 final test: ctl absent on these four (Galvani)
# arm -> (kind, budget, flags); ct1 flags are added to H2H ctl's S2fTX flags by gs1.sbatch.
ARMS_4H = {
    "global40": ("ct1", 14400, f"--policy global --global-frac 0.40 --threshold -0.3 {STEERED}"),
    "global40-c58": ("ct1", 14400, f"--policy global --global-frac 0.40 --threshold -9 {STEERED}"),
    "rep2-long-4h": ("hx1", 14400, "cands/rep2-long.py"),
    "global25": ("ct1", 14400, f"--policy global --global-frac 0.25 --threshold -0.3 {STEERED}"),
    "global60": ("ct1", 14400, f"--policy global --global-frac 0.60 --threshold -0.3 {STEERED}"),
}
# Addendum (Nov 28, owner): anneal40 = global40 with lab/gs1/anneal.py in place of the racing (runner_anneal.py).
ANNEAL = ("ann", 14400, "--policy global --global-frac 0.40 --threshold -0.3 --steered gs1/anneal.py")
R3C2 = ("r3-c2", 650941223, 887131975)  # calibration topology (development, not Round 4)
GALVANI_CASES = ("r4-c1", "r4-c6", "r4-c8", "r4-c9")  # the four CT1 cases with a Galvani ctl and global
GALVANI_ARMS = {"g40rep": "--policy global --global-frac 0.40 --threshold -0.3",
                "g40c58": "--policy global --global-frac 0.40 --threshold -9"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tx_cases():
    cs = json.loads((F2 / "data/hx2-20261127/test-cases.json").read_text())["cases"]
    return [(c["case"], c["topology_seed"], c["optimizer_seed"]) for c in cs if c["case"] in TX_MISSING]


def line(name, kind, t, o, bud, flags=""):
    return " ".join(str(x) for x in (name, kind, t, o, bud, flags)).rstrip()


def plan_lines():
    """{file: [lines]}. 4-h lines are ordered by case, so each node runs several arms on the same topologies."""
    four = [line(f"{a}-{c}", k, t, o, b, f) for c, t, o in R4 for a, (k, b, f) in ARMS_4H.items()]
    thirty = [line(f"ctl30-{c}", "ctl", t, o, 1800) for c, t, o in R4 + tx_cases()]
    c1, t1, o1 = R4[0]
    c9, t9, o9 = R4[8]
    smoke = [line(f"global40-c58-{c1}", "ct1", t1, o1, 1080, ARMS_4H["global40-c58"][2]),
             line(f"global60-{c9}", "ct1", t9, o9, 1080, ARMS_4H["global60"][2]),
             line(f"rep2-long-{c1}", "hx1", t1, o1, 600, "cands/rep2-long.py"),
             line(f"ctl30-{c9}", "ctl", t9, o9, 300)]
    ann = [line(f"anneal40-{c}", ANNEAL[0], t, o, ANNEAL[1], ANNEAL[2]) for c, t, o in R4]
    cal = [line(f"anneal-cal-{R3C2[0]}", "ann", R3C2[1], R3C2[2], 900, ANNEAL[2]),
           line(f"anneal40-smoke-{R3C2[0]}", "ann", R3C2[1], R3C2[2], 1080, ANNEAL[2])]
    return {"leo-4h": four, "leo-30": thirty, "smoke": smoke, "leo-ann": ann, "ann-cal": cal[:1], "ann-smoke": cal[1:]}


def groups(lines, n=4):
    return [lines[i:i + n] for i in range(0, len(lines), n)]


def plan():
    assert sha(REP2) == REP2_SHA
    PLAN.mkdir(parents=True, exist_ok=True)
    (PLAN / "cands").mkdir(exist_ok=True)
    (PLAN / "cands/rep2-long.py").write_bytes(REP2.read_bytes())
    files = plan_lines()
    for k, v in files.items():
        (PLAN / f"{k}.txt").write_text("\n".join(v) + "\n")
    meta = dict(r4=R4, tx=tx_cases(), arms_4h=ARMS_4H, rep2_sha256=REP2_SHA, galvani_cases=GALVANI_CASES,
                galvani_arms=GALVANI_ARMS, sources={p.name: sha(p) for p in sorted(HERE.glob("*")) if p.is_file()})
    (DATA / "plan.json").write_text(json.dumps(meta, indent=1))
    print({k: len(v) for k, v in files.items()})


def sync():
    HX.ssh(f"mkdir -p {RSRC}/cands {RSRC}/jobs {RRUNS}/slurm && chmod 700 {RSRC} {RRUNS}")
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", str(HERE / "gs1.sbatch"), str(HERE / "anneal.py"), str(HERE / "runner_anneal.py"),
                     str(PLAN / "cands"), f"{HX.HOST}:{RSRC}/"], timeout=600)


def submit(which, debug=False, env=""):
    sync()
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
    done = {j["batch"] for j in rec["jobs"]}
    lines = (PLAN / f"{which}.txt").read_text().splitlines()
    mins = {"smoke": 30, "ann-cal": 30, "ann-smoke": 30, "leo-30": 65, "leo-4h": 280, "leo-ann": 280}[which]
    for i, g in enumerate(groups(lines)):
        batch = f"{which}-b{i}"
        if batch in done:
            continue
        jf = PLAN / f"jobs-{batch}.txt"
        jf.write_text("\n".join(g) + "\n")
        HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", str(jf), f"{HX.HOST}:{RSRC}/jobs/"])
        n = len(g)
        q = f"--qos=boost_qos_dbg --time=00:{mins:02d}:00" if debug else f"--time={mins // 60}:{mins % 60:02d}:00"
        if env:
            q += f" --export=ALL,{env}"
        if n != 4:
            q += f" --ntasks={n} --gres=gpu:{n} --mem={60 * n}G"
        out = HX.retry(HX.ssh, f"cd {RSRC} && sbatch --parsable {q} gs1.sbatch {RSRC}/jobs/{jf.name} runs/gs1/{batch}")
        jid = out.strip().split(";")[0]
        assert jid.isdigit(), out
        rec["jobs"].append(dict(batch=batch, id=jid, gpus=n, runs=[l.split()[0] for l in g], qos=q,
                                submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
        JOBS.write_text(json.dumps(rec, indent=1))
        HX.note(f"gs1 {batch}: {jid} ({'boost_qos_dbg' if debug else 'normal'}, {mins} min, {n} runs, {n} GPUs, "
                f"runs/gs1/{batch}) submitted {time.strftime('%b %d %H:%M %Z')}")
        print(batch, jid)


def states():
    rec = json.loads(JOBS.read_text())
    ids = ",".join(j["id"] for j in rec["jobs"])
    out = HX.retry(HX.ssh, f"sacct -X -n -P -j {ids} -o JobID,State,Elapsed,Start")
    return rec, {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def status():
    rec, st = states()
    for j in rec["jobs"]:
        print(j["batch"], j["id"], *st.get(j["id"], ["?"]))


def ledger():
    rec, st = states()
    led = {}
    for j in rec["jobs"]:
        s = st.get(j["id"])
        if s and s[0].split()[0] not in ("PENDING", "RUNNING"):
            led[j["id"]] = dict(batch=j["batch"], state=s[0], elapsed=s[1], a100_h=HX.gpu_hours(s[1], j["gpus"]))
    (DATA / "gpu_ledger_leonardo.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} finished jobs")


def wait(poll=600):
    while True:
        rec, st = states()
        live = [j["id"] for j in rec["jobs"] if st.get(j["id"], ["PENDING"])[0].split()[0] in
                ("PENDING", "RUNNING", "REQUEUED", "CONFIGURING", "COMPLETING")]
        if not live:
            return
        time.sleep(poll)


def pull():
    for j in json.loads(JOBS.read_text())["jobs"]:
        dst = DATA / "raw" / j["batch"]
        dst.mkdir(parents=True, exist_ok=True)
        HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", f"{HX.HOST}:{RRUNS}/{j['batch']}/", f"{dst}/"], timeout=900)
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", f"{HX.HOST}:{RRUNS}/slurm/", f"{DATA}/raw/slurm/"], timeout=600)


def galvani_queue():
    """Task file for the CT1 Galvani lane chain (lab/ct1/galvani/next.sh): 'name topo oseed run flags...'."""
    by = {c: (t, o) for c, t, o in R4}
    lines = [f"{a}-{c} {by[c][0]} {by[c][1]} run --k-steps 32 --commit-rows 4 --eval-equivalent --budget 14400 "
             f"--library assets/lib-v4.json {f} {STEERED}" for c in GALVANI_CASES for a, f in GALVANI_ARMS.items()]
    (PLAN / "galvani-tasks.txt").write_text("\n".join(lines) + "\n")
    print(len(lines))


if __name__ == "__main__":
    a = sys.argv[1:]
    cmds = {"plan": plan, "status": status, "wait": wait, "pull": pull, "ledger": ledger,
            "galvani-queue": galvani_queue,
            "submit": lambda: submit(a[1], "--debug" in a, "GS1_ANNEAL_CALIBRATE=1" if a[1] == "ann-cal" else "")}
    cmds[a[0]]()
