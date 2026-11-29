"""ST2 Galvani driver (docs/research/2026-11-29-st2-check.md): plan, sync, start lanes, status, pull, ledger.

    .venv/bin/python lab/st2/campaign.py plan                   # data/st2-20261129/plan/{check,smoke}.txt
    .venv/bin/python lab/st2/campaign.py sync                   # sources + queues to sb/st2 (mode 700)
    .venv/bin/python lab/st2/campaign.py start QUEUE N          # launch N lanes of queue QUEUE (next.sh)
    .venv/bin/python lab/st2/campaign.py status|pull|ledger QUEUE

Only jobs recorded in the queue's launched.txt (by exact ID) are queried; nothing else on the account is touched.
"""
import hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/st2-20261129"
PLAN = DATA / "plan"
HOST = "mlcloud-galvani"
R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/st2"
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", HOST]
SRC = [HERE / "sweep.py", HERE / "structural.py", HERE / "galvani/job.sbatch", HERE / "galvani/next.sh",
       HERE / "galvani/submit.sh"]
SMOKE_ARGS = "--top 8 --steps 20 --deep-top 4 --deep-steps 40 --power-top 2"


def cases():
    """R3 dev (10), HX1 fresh set 1 (10), HX2 fresh set 2 (10): no Round 4, no fresh set 4."""
    r3 = [(f"r3-c{l.split()[0]}", int(l.split()[1])) for l in (F2 / "r3cases.txt").read_text().splitlines() if l.strip()]
    out = list(r3)
    for f in ("hx1-20261126/fresh-cases.json", "hx2-20261127/test-cases.json"):
        out += [(c["case"], int(c["topology_seed"])) for c in json.loads((F2 / "data" / f).read_text())["cases"]]
    return out


def plan():
    PLAN.mkdir(parents=True, exist_ok=True)
    cs = cases()
    assert len(cs) == 30 and len({t for _, t in cs}) == 30
    excl = {int(c["topology_seed"]) for c in json.loads((F2 / "data/hx4-20261128/fresh4-cases.json").read_text())["cases"]}
    r4 = {int(l.split()[1]) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()}
    assert not ({t for _, t in cs} & (excl | r4))
    (PLAN / "check.txt").write_text("".join(f"{c} {t}\n" for c, t in cs))
    (PLAN / "smoke.txt").write_text(f"smoke-r3-c2 {cs[1][1]} {SMOKE_ARGS}\n")
    meta = dict(cases=cs, sources={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC})
    (PLAN / "plan.json").write_text(json.dumps(meta, indent=1))
    print(len(cs), "cases")


def sh(cmd, **k):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=600, **k).stdout


def sync():
    sh(SSH + [f"umask 077; mkdir -p -m 700 {R} {R}/src {R}/queue {R}/runs {R}/slurm"])
    sh(["rsync", "-a", "--checksum", "--chmod=go-rwx", *map(str, SRC), f"{HOST}:{R}/src/"])
    for q in ("check", "smoke"):
        sh(SSH + [f"umask 077; mkdir -p -m 700 {R}/queue/{q}"])
        sh(["rsync", "-a", "--ignore-existing", "--chmod=go-rwx", str(PLAN / f"{q}.txt"), f"{HOST}:{R}/queue/{q}/tasks.txt"])
    print(sh(SSH + [f"cd {R}/src && sha256sum *"]))


def start(q, n):
    for _ in range(int(n)):
        sh(SSH + [f"bash {R}/src/next.sh {R}/queue/{q}"])
    print(sh(SSH + [f"cat {R}/queue/{q}/launched.txt; tail -3 {R}/queue/{q}/next.log"]))


def launched(q):
    out = sh(SSH + [f"cat {R}/queue/{q}/launched.txt"])
    return [l.split()[:2] for l in out.splitlines() if l.strip()]


def states(q):
    ids = ",".join(j for _, j in launched(q))
    out = sh(SSH + [f"sacct -X -n -P -j {ids} -o JobID,State,Elapsed,Start,NodeList"]) if ids else ""
    return {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def status(q):
    st = states(q)
    for c, j in launched(q):
        print(c, j, *st.get(j, ["?"]))


def pull(q):
    dst = DATA / "raw" / q
    dst.mkdir(parents=True, exist_ok=True)
    sh(["rsync", "-a", f"{HOST}:{R}/runs/{q}/", f"{dst}/"])
    sh(["rsync", "-a", f"{HOST}:{R}/queue/{q}/launched.txt", f"{HOST}:{R}/queue/{q}/next.log", f"{dst}/"])
    sh(["rsync", "-a", f"{HOST}:{R}/slurm/", f"{DATA}/raw/slurm/"])


def ledger(q):
    st, led = states(q), {}
    for c, j in launched(q):
        s = st.get(j)
        if s and s[0].split()[0] not in ("PENDING", "RUNNING"):
            h, m, sec = (int(v) for v in s[1].split("-")[-1].split(":"))
            days = int(s[1].split("-")[0]) if "-" in s[1] else 0
            led[j] = dict(case=c, state=s[0], elapsed=s[1], node=s[3], a100_h=round(days * 24 + h + m / 60 + sec / 3600, 3))
    (DATA / f"gpu_ledger_{q}.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} finished jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"plan": plan, "sync": sync, "start": lambda: start(a[1], a[2]), "status": lambda: status(a[1]),
     "pull": lambda: pull(a[1]), "ledger": lambda: ledger(a[1])}[a[0]]()
