"""DX1 campaign plumbing (docs/research/2026-11-30-dx1-protocol.md): sync, submit node jobs, status, pull, ledger.

    .venv/bin/python lab/dx1/campaign.py sync  <cluster>
    .venv/bin/python lab/dx1/campaign.py submit <cluster> <batch> <jobs.txt> [--gpus 4] [--time 04:10:00] [--debug]
    .venv/bin/python lab/dx1/campaign.py status | pull | ledger

Clusters: leonardo (aifac_p02_1675 only, boost_usr_prod) and ferranti (gehler, h100-ferranti). Jobs files hold
"name kill_s opt.py-args" lines; every DX1 job ID is recorded in data/dx1-20261130/jobs.json and only those IDs are
ever queried. Nothing here cancels jobs.
"""
import argparse, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / ".journal/day-review-20261011/fused2/data/dx1-20261130"
JOBS = DATA / "jobs.json"
CODE = ["opt.py", "charts.py", "starts.py", "verify.py", "dense.py", "template.py", "tstarts.py", "dx1.sbatch"]
MUX = ["-o", "BatchMode=yes", "-o", "ControlMaster=auto", "-o", "ControlPath=~/.ssh/hx1-cm-%C",
       "-o", "ControlPersist=24h", "-o", "ServerAliveInterval=30"]
CL = {
    "leonardo": dict(host="cineca-leonardo", ssh=MUX, root="/leonardo_work/AIFAC_P02_1675/l2d/dx1",
                     account="aifac_p02_1675", partition="boost_usr_prod", qos="normal", mem=60, gpu="A100",
                     env="module load python/3.11.7\n. /leonardo_work/AIFAC_P02_1675/l2d/venv/bin/activate\n"
                         "DX1_PY=python\nDX1_DFF=/leonardo_work/AIFAC_P02_1675/l2d/src/differometor-fast\n"),
    "ferranti": dict(host="mlcloud-ferranti", ssh=["-o", "BatchMode=yes", "-o", "ConnectTimeout=15"],
                     root="/weka/gehler/gfh527/learn2design/dx1", account="gehler", partition="h100-ferranti",
                     qos="normal", mem=64, gpu="H100",
                     env="DX1_PY=/weka/gehler/gfh527/learn2design/lab/venv-cu12/bin/python\n"
                         "DX1_DFF=/weka/gehler/gfh527/learn2design/lab/dff\n"),
    "galvani": dict(host="mlcloud-galvani", ssh=["-o", "BatchMode=yes", "-o", "ConnectTimeout=15"],
                    root="/mnt/lustre/work/gehler/gfh527/learn2design/sb/dx1", account="gehler",
                    partition="a100-galvani", qos="normal", mem=64, gpu="A100",
                    env="DX1_PY=/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g/venv-cu12/bin/python\n"
                        "DX1_DFF=/mnt/lustre/work/gehler/gfh527/learn2design/sb/lab/dff\n"),
}
PREEMPT = {"ferranti": "h100-preemptable-ferranti", "galvani": "a100-preemptable-galvani"}
assert "1636" not in CL["leonardo"]["account"]


def sh(cmd, timeout=600):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(f"{cmd[:4]}: {p.returncode} {p.stderr[-600:]}")
    return p.stdout


def ssh(c, remote, timeout=180):
    return sh(["ssh", *CL[c]["ssh"], CL[c]["host"], remote], timeout)


def rsync(c, src, dst, down=False):
    e = "ssh " + " ".join(CL[c]["ssh"])
    remote = f"{CL[c]['host']}:{dst if not down else src}"
    args = [remote, str(dst)] if down else [*map(str, src), remote]
    return sh(["rsync", "-e", e, "-a", "--checksum", *args], timeout=1800)


def sync(c):
    r = CL[c]["root"]
    ssh(c, f"umask 077; mkdir -p {r}/src/dx1 {r}/jobs {r}/runs/slurm {r}/runs/logs && chmod 700 {r}")
    env = DATA / f"env-{c}.sh"
    env.write_text(CL[c]["env"])
    rsync(c, [HERE / f for f in CODE], f"{r}/src/dx1/")
    rsync(c, [env], f"{r}/env.sh")
    extras = ["donors.jsonl", "designs/e10-x-sn5-best.jsonl", "designs/d10-pol-s-best.jsonl"]
    extras += [f"tstarts/{p.name}" for p in sorted((DATA / "tstarts").glob("*.jsonl"))]
    for extra in extras:
        if (DATA / extra).exists():
            rsync(c, [DATA / extra], f"{r}/src/dx1/")


def record():
    return json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])


def nodes_args(n, k):
    """<= 4 GPUs: one node; more (Leonardo, 4 A100 per node): whole nodes, 4 tasks each."""
    if n <= 4:
        return f"--nodes=1 --gres=gpu:{n} --mem={k['mem'] * n}G"
    assert n % 4 == 0, "multi-node jobs take whole 4-GPU nodes"
    return f"--nodes={n // 4} --ntasks-per-node=4 --gres=gpu:4 --mem={k['mem'] * 4}G"


def submit(c, batch, jobs_file, gpus, wall, debug, preempt=False, dep=None):
    rec = record()
    if any(j["batch"] == batch and j["cluster"] == c for j in rec["jobs"]) and not debug:
        sys.exit(f"batch {batch} already submitted on {c}")
    sync(c)
    k, r = CL[c], CL[c]["root"]
    jf = Path(jobs_file)
    lines = [l for l in jf.read_text().splitlines() if l.strip()]
    if len(lines) > gpus:
        sys.exit(f"{len(lines)} runs > {gpus} GPUs")
    remote_jf = f"{r}/jobs/{c}-{batch}.txt"
    rsync(c, [jf], remote_jf)
    qos = "boost_qos_dbg" if debug and c == "leonardo" else k["qos"]
    n = len(lines)
    part = PREEMPT[c] if preempt else k["partition"]
    req = (" --requeue" if preempt else "") + (f" --dependency=afterany:{dep}" if dep else "")
    cmd = (f"cd {r}/src/dx1 && sbatch --parsable{req} --job-name=l2d-dx1-{batch} --account={k['account']} "
           f"--partition={part} --qos={qos} --ntasks={n} {nodes_args(n, k)} "
           f"--time={'00:30:00' if debug else wall} --output={r}/runs/slurm/%x-%j.out dx1.sbatch {r} {remote_jf}")
    out = ssh(c, cmd).strip()
    jid = out.split(";")[0]
    assert jid.isdigit(), out
    rec["jobs"].append(dict(cluster=c, batch=batch, id=jid, gpus=n, gpu=k["gpu"], qos=qos, wall=wall, partition=part,
                            runs=[l.split()[0] for l in lines], submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
    JOBS.write_text(json.dumps(rec, indent=1))
    print(c, batch, jid, flush=True)


def states():
    rec, st = record(), {}
    for c in CL:
        ids = [j["id"] for j in rec["jobs"] if j["cluster"] == c]
        if ids:
            out = ssh(c, f"sacct -X -n -P -j {','.join(ids)} -o JobID,State,Elapsed,Start")
            st.update({(c, l.split("|")[0]): l.split("|")[1:] for l in out.strip().splitlines()})
    return rec, st


def status():
    rec, st = states()
    for j in rec["jobs"]:
        print(j["cluster"], j["batch"], j["id"], *st.get((j["cluster"], j["id"]), ["?"]))


def pull():
    rec = record()
    for c in {j["cluster"] for j in rec["jobs"]}:
        (DATA / "raw" / c).mkdir(parents=True, exist_ok=True)
        rsync(c, f"{CL[c]['root']}/runs/", DATA / "raw" / c, down=True)


def gpu_hours(elapsed, n):
    d, _, hms = elapsed.rpartition("-")
    h, m, s = (int(x) for x in hms.split(":"))
    return n * ((int(d) if d else 0) * 24 + h + m / 60 + s / 3600)


def ledger():
    rec, st = states()
    led = {}
    for j in rec["jobs"]:
        s = st.get((j["cluster"], j["id"]))
        if s and s[0].split()[0] not in ("PENDING",):
            led[f"{j['cluster']}:{j['id']}"] = dict(batch=j["batch"], state=s[0], elapsed=s[1], gpu=j["gpu"],
                                                     gpu_h=round(gpu_hours(s[1], j["gpus"]), 2))
    (DATA / "gpu_ledger.json").write_text(json.dumps(led, indent=1))
    for g in ("A100", "H100"):
        print(g, round(sum(v["gpu_h"] for v in led.values() if v["gpu"] == g), 2), "GPU-h")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--gpus", type=int, default=4)
    ap.add_argument("--time", default="04:10:00")
    ap.add_argument("--debug", action="store_true")
    ap.add_argument("--preempt", action="store_true", help="preemptable partition, --requeue (runs resume from ckpt)")
    ap.add_argument("--dep", default=None, help="afterany dependency (debug chains: runs resume from ckpt)")
    a = ap.parse_args()
    if a.cmd == "sync":
        sync(a.args[0])
    elif a.cmd == "submit":
        submit(a.args[0], a.args[1], a.args[2], a.gpus, a.time, a.debug, a.preempt, a.dep)
    else:
        {"status": status, "pull": pull, "ledger": ledger}[a.cmd]()
