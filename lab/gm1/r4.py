"""GM1 Round 4 test (docs/research/2026-11-29-gm1-protocol.md) on Leonardo: rep2-long at 1800 s through HX3's evaluator,
arms ctl (lib-v5), aug (lib-v5 + 512 model samples) and swap (lib-v5 with 512 entries replaced by the same samples),
optimizer seeds 1 and 2, all ten Round 4 cases. One node per (case, seed) runs the three arms side by side.

    .venv/bin/python lab/gm1/r4.py sync | check | submit smoke|main | status | pull | ledger
Only job IDs recorded in data/gm1-20261129/r4-jobs.json are queried; nothing else on the account is touched.
"""
import hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster as HX  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gm1-20261129"
JOBS = DATA / "r4-jobs.json"
LIBS = DATA / "r4-libs"
RSRC, RRUNS = f"{HX.L}/src/gm1", f"{HX.L}/runs/gm1/r4"
REP2_SHA = "c4e591e349e3e57a912dfb15d4aff514d2653113098b59008e1f5c111fc81dc0"
BUDGET, KILL, SEEDS = 1800, 2640, (1, 2)
R4 = [(f"r4-c{l.split()[0]}", int(l.split()[1])) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
ARMS = {"ctl": "assets/lib-v5.json", "aug": "@G@/r4-libs/lib-gm1-augment-{case}.json",
        "swap": "@G@/r4-libs/lib-gm1-swap-{case}.json"}


def rs(srcs, dst):
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *map(str, srcs), dst], timeout=3600)


def rec():
    return json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])


def sync():
    HX.ssh(f"umask 077; mkdir -p {RSRC}/r4-libs {RSRC}/r4-plans {RRUNS} {HX.L}/runs/gm1/slurm")
    rs(sorted(LIBS.glob("lib-gm1-*.json")), f"{HX.HOST}:{RSRC}/r4-libs/")
    rs([HERE / "leonardo/r4.sbatch"], f"{HX.HOST}:{RSRC}/")


def check():
    """Remote hashes: rep2-long equals the HX3 final candidate, lib-v5 equals ours, every GM1 library equals ours."""
    want = {f"{HX.L}/src/hx3c/cands/final/rep2-long.py": REP2_SHA,
            f"{HX.L}/src/fused2/assets/lib-v5.json": hashlib.sha256((F2 / "data/assets/lib-v5.json").read_bytes()).hexdigest()}
    want |= {f"{RSRC}/r4-libs/{p.name}": hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(LIBS.glob("lib-gm1-*.json"))}
    got = dict(reversed(l.split()) for l in HX.ssh("sha256sum " + " ".join(want), timeout=600).strip().splitlines())
    diff = {k: (v, got.get(k)) for k, v in want.items() if got.get(k) != v}
    (DATA / "r4-source-identity.json").write_text(json.dumps(dict(checked=time.strftime("%FT%T%z"), want=want,
                                                                  differences=diff), indent=1))
    assert not diff, diff
    print("source identity ok:", len(want), "files")


def lines(case, seed, oseed, budget=BUDGET, kill=KILL):
    out = []
    for arm, lib in ARMS.items():
        name = f"{case}-{arm}-s{oseed}"
        out.append(f"{name} {kill} --candidate @H@/cands/final/rep2-long.py --topology-seed {seed} --budget-s {budget} "
                   f"--train @H@/train-v1.json --require-gpu --opt-seed {oseed} --library {lib.format(case=case)} "
                   f"--out @O@/{name}.json")
    return out


def sbatch(batch, ls, extra=""):
    r = rec()
    pf = DATA / f"plan/r4-{batch}.txt"
    pf.parent.mkdir(exist_ok=True)
    pf.write_text("\n".join(ls) + "\n")
    rs([pf], f"{HX.HOST}:{RSRC}/r4-plans/")
    n = len(ls)
    q = extra + (f" --ntasks={n} --gres=gpu:{n} --mem={60 * n}G" if n != 4 else "")
    out = HX.retry(HX.ssh, f"cd {RSRC} && sbatch --parsable {q} r4.sbatch {RSRC}/r4-plans/{pf.name} {RRUNS}/{batch}")
    jid = out.strip().split(";")[0]
    assert jid.isdigit(), out
    r["jobs"].append(dict(batch=batch, id=jid, gpus=n, qos=q.strip(), lines=ls, submitted=time.strftime("%FT%T%z")))
    JOBS.write_text(json.dumps(r, indent=1))
    HX.note(f"gm1 r4 {batch}: {jid} ({n} runs, runs/gm1/r4/{batch}) submitted {time.strftime('%b %d %H:%M %Z')}")
    print(batch, jid, flush=True)


def submit(which):
    sync()
    check()
    have = {j["batch"] for j in rec()["jobs"]}
    if which == "smoke":  # unscored: r4-c1 seed 1 at 600 s on the debug QOS
        if "smoke" not in have:
            sbatch("smoke", lines(*R4[0], 1, budget=600, kill=1440), "--qos=boost_qos_dbg --time=00:30:00")
        return
    for case, seed in R4:
        for o in SEEDS:
            b = f"{case}-s{o}"
            if b not in have:
                sbatch(b, lines(case, seed, o))


def status():
    ids = ",".join(j["id"] for j in rec()["jobs"])
    print(HX.ssh(f"sacct -j {ids} -X -n -o JobID,JobName%12,State,Elapsed,ExitCode") if ids else "no jobs")


def pull():
    dst = DATA / "r4-raw"
    dst.mkdir(exist_ok=True)
    rs([f"{HX.HOST}:{RRUNS}/"], str(dst) + "/")
    print(len(list(dst.glob("*/*.json"))), "results")


def ledger():
    r = rec()
    out = HX.ssh(f"sacct -j {','.join(j['id'] for j in r['jobs'])} -X -n -P -o JobID,State,Elapsed")
    gpus = {j["id"]: j["gpus"] for j in r["jobs"]}
    led = {l.split("|")[0]: dict(state=l.split("|")[1], elapsed=l.split("|")[2],
                                 a100_h=HX.gpu_hours(l.split("|")[2], gpus[l.split("|")[0]])) for l in out.splitlines()}
    (DATA / "gpu_ledger_r4.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"sync": sync, "check": check, "status": status, "pull": pull, "ledger": ledger,
     "submit": lambda: submit(a[1])}[a[0]]()
