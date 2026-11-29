"""GM1 offline check on Leonardo (aifac_p02_1675): the fresh-3 targets not already submitted on Galvani, four targets
per node, every arm of a target on one GPU (so each paired contrast is within one cluster and one device).

    .venv/bin/python lab/gm1/leonardo.py sync | submit [--smoke] | status | pull | ledger
Only job IDs recorded in data/gm1-20261129/leonardo-jobs.json are queried; nothing else on the account is touched.
"""
import json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster as HX  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gm1-20261129"
JOBS = DATA / "leonardo-jobs.json"
RSRC, RRUNS = f"{HX.L}/src/gm1", f"{HX.L}/runs/gm1"
TAG = "xf3"


def rs(srcs, dst):
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *map(str, srcs), dst], timeout=1800)


def rec():
    return json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])


def galvani_cases():
    g = DATA / "galvani-jobs.json"
    return {j["case"] for j in json.loads(g.read_text()) if j["tag"] == TAG} if g.exists() else set()


def sync():
    HX.ssh(f"umask 077; mkdir -p {RSRC}/fused2 {RSRC}/starts/{TAG} {RSRC}/jobs {RRUNS}/slurm {RRUNS}/logs {RRUNS}/{TAG}"
           f" && chmod 700 {RSRC} {RRUNS}")
    rs(sorted(F2.glob("*.py")) + [HERE / "gm_sweep.py"], f"{HX.HOST}:{RSRC}/fused2/")
    rs([HERE / "leonardo/gm1.sbatch"], f"{HX.HOST}:{RSRC}/")
    rs(sorted((DATA / f"starts-{TAG}").glob("*.npz")), f"{HX.HOST}:{RSRC}/starts/{TAG}/")
    print(HX.ssh(f"cd {RSRC} && sha256sum fused2/gm_sweep.py fused2/init_sweep.py fused2/s2ft_base.py starts/{TAG}/*.npz"))


def sbatch(batch, lines, extra=""):
    r = rec()
    jf = DATA / f"plan/{batch}.txt"
    jf.parent.mkdir(exist_ok=True)
    jf.write_text("\n".join(lines) + "\n")
    rs([jf], f"{HX.HOST}:{RSRC}/jobs/")
    n = len(lines)
    q = extra + (f" --ntasks={n} --gres=gpu:{n} --mem={60 * n}G" if n != 4 else "")
    out = HX.retry(HX.ssh, f"cd {RSRC} && sbatch --parsable {q} gm1.sbatch {RSRC}/jobs/{jf.name}")
    jid = out.strip().split(";")[0]
    assert jid.isdigit(), out
    r["jobs"].append(dict(batch=batch, id=jid, gpus=n, qos=q.strip(), lines=lines, submitted=time.strftime("%FT%T%z")))
    JOBS.write_text(json.dumps(r, indent=1))
    HX.note(f"gm1 {batch}: {jid} ({n} targets, runs/gm1) submitted {time.strftime('%b %d %H:%M %Z')}")
    print(batch, jid, flush=True)


def submit(smoke=False):
    cases = json.loads((F2 / "data/hx3-20261128/fresh3-cases.json").read_text())["cases"]
    have = {b for j in rec()["jobs"] for b in [j["batch"]]}
    if smoke:
        c = cases[1]
        line = f"smoke-{c['case']} {c['topology_seed']} {RSRC}/starts/{TAG}/{c['case']}.npz {RRUNS}/smoke/{c['case']}-all.json"
        if "smoke" not in have:
            HX.ssh(f"mkdir -p {RRUNS}/smoke")
            sbatch("smoke", [line + " --n 64 --deep-top 8 --steps 50 --deep-steps 100"],
                   "--qos=boost_qos_dbg --time=00:30:00")
        return
    skip = galvani_cases()
    todo = [c for c in cases if c["case"] not in skip]
    for i in range(0, len(todo), 4):
        group = todo[i:i + 4]
        batch = f"{TAG}-" + "-".join(c["case"].split("-")[1] for c in group)
        if batch in have:
            continue
        sbatch(batch, [f"{c['case']} {c['topology_seed']} {RSRC}/starts/{TAG}/{c['case']}.npz "
                       f"{RRUNS}/{TAG}/{c['case']}-all.json" for c in group])


def status():
    ids = ",".join(j["id"] for j in rec()["jobs"])
    print(HX.ssh(f"sacct -j {ids} -X -n -o JobID,JobName%20,State,Elapsed,ExitCode") if ids else "no jobs")


def pull():
    dst = DATA / f"raw-{TAG}"
    dst.mkdir(exist_ok=True)
    rs([f"{HX.HOST}:{RRUNS}/{TAG}/"], str(dst) + "/")
    rs([f"{HX.HOST}:{RRUNS}/logs/"], str(DATA / "leonardo-logs") + "/")
    print(len(list(dst.glob("*.json"))), "results in", dst)


def ledger():
    r = rec()
    ids = ",".join(j["id"] for j in r["jobs"])
    out = HX.ssh(f"sacct -j {ids} -X -n -P -o JobID,State,Elapsed")
    gpus = {j["id"]: j["gpus"] for j in r["jobs"]}
    led = {}
    for l in out.splitlines():
        jid, st, el = l.split("|")
        led[jid] = dict(state=st, elapsed=el, a100_h=HX.gpu_hours(el, gpus[jid]))
    (DATA / "gpu_ledger_leonardo.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"sync": sync, "status": status, "pull": pull, "ledger": ledger,
     "submit": lambda: submit("--smoke" in a)}[a[0]]()
