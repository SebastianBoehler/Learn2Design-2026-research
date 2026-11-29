"""ST2 Leonardo driver (aifac_p02_1675 only): the check's 30 targets as node jobs of four (st2.sbatch).

    .venv/bin/python lab/st2/leonardo.py submit smoke|check [--debug]
    .venv/bin/python lab/st2/leonardo.py status|pull|ledger

Plumbing is lab/hx1/cluster.py's (one multiplexed SSH master). Only jobs recorded in jobs-leonardo.json by ID are
queried or pulled; nothing else on the account is touched. Task files come from campaign.py plan.
"""
import json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hx1"))
import cluster as HX  # noqa: E402

F2 = HERE.parents[1] / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/st2-20261129"
PLAN = DATA / "plan"
JOBS = DATA / "jobs-leonardo.json"
RSRC, RRUNS = f"{HX.L}/src/st2", f"{HX.L}/runs/st2"
SRC = ["sweep.py", "structural.py", "st2.sbatch"]


def sync():
    HX.ssh(f"mkdir -p {RSRC}/jobs {RRUNS}/slurm && chmod 700 {RSRC} {RRUNS}")
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", *[str(HERE / f) for f in SRC], f"{HX.HOST}:{RSRC}/"],
             timeout=600)


def submit(which, debug=False):
    sync()
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
    done = {j["batch"] for j in rec["jobs"]}
    lines = [l for l in (PLAN / f"{which}.txt").read_text().splitlines() if l.strip()]
    if which == "smoke":
        lines = [l.replace("smoke-r3-c2", "smoke-leo-r3-c2") for l in lines]
    for i in range(0, len(lines), 4):
        g, batch = lines[i:i + 4], f"{which}-b{i // 4}"
        if batch in done:
            continue
        jf = PLAN / f"leo-{batch}.txt"
        jf.write_text("\n".join(g) + "\n")
        HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", str(jf), f"{HX.HOST}:{RSRC}/jobs/"])
        n = len(g)
        q = "--qos=boost_qos_dbg --time=00:30:00" if debug else "--time=01:30:00"
        if n != 4:
            q += f" --ntasks={n} --gres=gpu:{n} --mem={60 * n}G"
        out = HX.retry(HX.ssh, f"cd {RSRC} && sbatch --parsable {q} st2.sbatch {RSRC}/jobs/{jf.name} runs/st2/{which}")
        jid = out.strip().split(";")[0]
        assert jid.isdigit(), out
        rec["jobs"].append(dict(batch=batch, id=jid, gpus=n, cases=[l.split()[0] for l in g], qos=q,
                                submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
        JOBS.write_text(json.dumps(rec, indent=1))
        HX.note(f"st2 {batch}: {jid} ({q}, {n} targets, runs/st2/{which}) submitted {time.strftime('%b %d %H:%M %Z')}")
        print(batch, jid)


def states():
    rec = json.loads(JOBS.read_text())
    out = HX.retry(HX.ssh, f"sacct -X -n -P -j {','.join(j['id'] for j in rec['jobs'])} -o JobID,State,Elapsed,Start")
    return rec, {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def status():
    rec, st = states()
    for j in rec["jobs"]:
        print(j["batch"], j["id"], *st.get(j["id"], ["?"]))


def pull():
    for which in ("smoke", "check"):
        dst = DATA / "raw" / which
        dst.mkdir(parents=True, exist_ok=True)
        HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", f"{HX.HOST}:{RRUNS}/{which}/", f"{dst}/"], timeout=900, check=False)
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", f"{HX.HOST}:{RRUNS}/slurm/", f"{DATA}/raw/slurm-leonardo/"])


def ledger():
    rec, st = states()
    led = {j["id"]: dict(batch=j["batch"], state=st[j["id"]][0], elapsed=st[j["id"]][1],
                         a100_h=HX.gpu_hours(st[j["id"]][1], j["gpus"]))
           for j in rec["jobs"] if j["id"] in st and st[j["id"]][0].split()[0] not in ("PENDING", "RUNNING")}
    (DATA / "gpu_ledger_leonardo.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} finished jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"submit": lambda: submit(a[1], "--debug" in a), "status": status, "pull": pull, "ledger": ledger}[a[0]]()
