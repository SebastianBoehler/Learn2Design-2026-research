"""ST1 (docs/research/2026-11-28-st1-protocol.md): plan, submit, track and pull the continuation runs on Leonardo.

    .venv/bin/python lab/st1/campaign.py plan            # data/st1-20261128/plan/*.txt (one job file per case and wave)
    .venv/bin/python lab/st1/campaign.py submit smoke     # boost_qos_dbg, 30 min, case r4-c10
    .venv/bin/python lab/st1/campaign.py submit main      # waves 1-3 per case, chained with afterany dependencies
    .venv/bin/python lab/st1/campaign.py status | wait | pull | ledger

Waves per case (all on one node, so a case's arms share hardware):
  w1: p1 (polish), r2-1 (all limits x2), r2h-1 (hard limit x2), h (hop variants)      3000 s each
  w2: p2, r2-2, r2h-2 continue from w1 at a lower learning rate                         3000 s each
  w3: p3 continues p2; rp re-imposes the limit on r2-2 in stages 1.6, 1.3, 1.1, 1.0      3000 s / 4 x 720 s (85 min)
Only jobs recorded in jobs.json (by ID) are queried; nothing else on the account is touched.
"""
import json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster as HX  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/st1-20261128"
PLAN, JOBS = DATA / "plan", DATA / "jobs.json"
RSRC, RRUNS = f"{HX.L}/src/st1", f"{HX.L}/runs/st1"
BUD, KILL = 3000, 3900
LOW_LR = "--lr-start 0.005 --lr-end 0.0002"
MARGINS, STAGE_BUD, RP_KILL = "1.6,1.3,1.1,1.0", 720, 4800  # each stage pays ~4.5 min start-up (smoke)
CODE = ["runner.py", "stages.py", "st1.sbatch"]


def starts():
    return [json.loads(l) for l in (DATA / "starts.jsonl").read_text().splitlines() if l.strip()]


def pol(name, t, o, bud=BUD, pre="", post="", designs="@S/starts.jsonl", kill=KILL):
    src = "" if "--designs-from" in pre else f"--designs {designs} "
    return (f"{name} {kill} runner.py {pre} -- --topology-seed {t} --optimizer-seed {o} {src}"
            f"--budget {bud} --out @R/{name} {post}").replace("  ", " ").rstrip()


def waves(s, bud=BUD, stage_bud=STAGE_BUD, margins=MARGINS):
    c, t, o = s["case"].replace("r4-", ""), s["topology_seed"], s["optimizer_seed"]
    prev = lambda n: f"--designs-from @R/{n}-{c}/result.json"  # noqa: E731
    w1 = [pol(f"p1-{c}", t, o, bud), pol(f"r2-1-{c}", t, o, bud, "--margin 2 --scope all"),
          pol(f"r2h-1-{c}", t, o, bud, "--margin 2 --scope hard"),
          pol(f"h-{c}", t, o, bud, post="--min-u 0", designs="@S/hop-designs.jsonl")]
    w2 = [pol(f"p2-{c}", t, o + 1, bud, prev("p1"), LOW_LR),
          pol(f"r2-2-{c}", t, o + 1, bud, f"--margin 2 --scope all {prev('r2-1')}", LOW_LR),
          pol(f"r2h-2-{c}", t, o + 1, bud, f"--margin 2 --scope hard {prev('r2h-1')}", LOW_LR)]
    rp = (f"rp-{c} {RP_KILL} stages.py --from @R/r2-2-{c}/result.json --margins {margins} --stage-budget {stage_bud} "
          f"--out @R/rp-{c} -- --topology-seed {t} --optimizer-seed {o + 2} {LOW_LR}")
    w3 = [pol(f"p3-{c}", t, o + 2, bud, prev("p2"), LOW_LR), rp]
    return {"w1": w1, "w2": w2, "w3": w3}


def plan():
    PLAN.mkdir(parents=True, exist_ok=True)
    out = {}
    for s in starts():
        for w, lines in waves(s).items():
            out[f"{w}-{s['case']}"] = lines
    smoke_s = [s for s in starts() if s["case"] == "r4-c10"][0]
    t, o = smoke_s["topology_seed"], smoke_s["optimizer_seed"]
    smoke = [pol("smoke-p1-c10", t, o, 300, kill=1500),
             pol("smoke-r2-c10", t, o, 300, "--margin 2 --scope all", kill=1500),
             pol("smoke-h-c10", t, o, 300, post="--min-u 0", designs="@S/hop-designs.jsonl", kill=1500),
             f"smoke-rp-c10 1500 stages.py --from @S/smoke-r.json --margins 1.6,1.0 --stage-budget 120 "
             f"--out @R/smoke-rp-c10 -- --topology-seed {t} --optimizer-seed {o + 2} {LOW_LR}"]
    out["smoke"] = smoke
    (DATA / "smoke-r.json").write_text(json.dumps(dict(topology_seed=smoke_s["topology_seed"], best=smoke_s["best"],
                                                       best_bounded=smoke_s["best_bounded"], status="stand-in")))
    for k, v in out.items():
        (PLAN / f"{k}.txt").write_text("\n".join(v) + "\n")
    print({k: len(v) for k, v in out.items()})


def sync():
    HX.ssh(f"mkdir -p {RSRC}/jobs {RRUNS}/slurm {RRUNS}/logs && chmod 700 {RSRC} {RRUNS}")
    files = [str(HERE / f) for f in CODE] + [str(DATA / f) for f in ("starts.jsonl", "hop-designs.jsonl", "smoke-r.json")]
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", *files, f"{HX.HOST}:{RSRC}/"], timeout=600)


def sbatch(batch, rec, extra=""):
    jf = PLAN / f"{batch}.txt"
    n = len([l for l in jf.read_text().splitlines() if l.strip()])
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", str(jf), f"{HX.HOST}:{RSRC}/jobs/"])
    q = extra + (f" --ntasks={n} --gres=gpu:{n} --mem={60 * n}G" if n != 4 else "")
    out = HX.retry(HX.ssh, f"cd {RSRC} && sbatch --parsable {q} st1.sbatch {RSRC}/jobs/{jf.name}")
    jid = out.strip().split(";")[0]
    assert jid.isdigit(), out
    rec["jobs"].append(dict(batch=batch, id=jid, gpus=n, qos=q.strip(), submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
    JOBS.write_text(json.dumps(rec, indent=1))
    HX.note(f"st1 {batch}: {jid} ({q.strip() or 'normal 70 min'}, {n} runs, runs/st1) submitted {time.strftime('%b %d %H:%M %Z')}")
    print(batch, jid, flush=True)
    return jid


def submit(which):
    sync()
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
    have = {j["batch"]: j["id"] for j in rec["jobs"]}
    if which == "smoke":
        if "smoke" not in have:
            sbatch("smoke", rec, "--qos=boost_qos_dbg --time=00:30:00")
        return
    for s in starts():
        dep = None
        for w in ("w1", "w2", "w3"):
            b = f"{w}-{s['case']}"
            if b not in have:
                q = (f"--dependency=afterany:{dep}" if dep else "") + (" --time=01:25:00" if w == "w3" else "")
                have[b] = sbatch(b, rec, q.strip())
            dep = have[b]


def states():
    rec = json.loads(JOBS.read_text())
    out = HX.retry(HX.ssh, f"sacct -X -n -P -j {','.join(j['id'] for j in rec['jobs'])} -o JobID,State,Elapsed,Start")
    return rec, {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def status():
    rec, st = states()
    for j in rec["jobs"]:
        print(j["batch"], j["id"], *st.get(j["id"], ["?"]))


def live():
    rec, st = states()
    return [j["id"] for j in rec["jobs"] if st.get(j["id"], ["PENDING"])[0].split()[0] in
            ("PENDING", "RUNNING", "REQUEUED", "CONFIGURING", "COMPLETING")]


def wait(poll=600):
    while live():
        time.sleep(poll)


def pull():
    (DATA / "raw").mkdir(parents=True, exist_ok=True)
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", f"{HX.HOST}:{RRUNS}/", f"{DATA}/raw/"], timeout=1800)


def ledger():
    rec, st = states()
    led = {j["id"]: dict(batch=j["batch"], state=st[j["id"]][0], elapsed=st[j["id"]][1],
                         a100_h=HX.gpu_hours(st[j["id"]][1], j["gpus"]))
           for j in rec["jobs"] if j["id"] in st and st[j["id"]][0].split()[0] not in ("PENDING", "RUNNING")}
    (DATA / "gpu_ledger.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} finished jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"plan": plan, "status": status, "wait": wait, "pull": pull, "ledger": ledger,
     "submit": lambda: submit(a[1])}[a[0]]()
