"""DL1 (docs/research/2026-11-28-dl1-protocol.md): source-identity check, submit, wait, pull and book the lib-v5 arm.

    .venv/bin/python lab/dl1/campaign.py check            # remote hashes vs the control's recorded code_sha256
    .venv/bin/python lab/dl1/campaign.py submit smoke|r4
    .venv/bin/python lab/dl1/campaign.py status | wait | pull | ledger

Leonardo plumbing is lab/hx1/cluster.py's. Only jobs this module submitted (jobs.json, by ID) are queried or pulled.
"""
import hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster as HX  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/dl1-20261128"
JOBS = DATA / "jobs.json"
CTL = F2 / "data/hx1-20261126/raw"  # control: r4-leo-b5..b7, <case>-rep2-long.json
CTL_BATCHES = ("r4-leo-b5", "r4-leo-b6", "r4-leo-b7")
REP2 = F2 / "data/hx1-20261126/cands/followup/rep2-long.py"
REP2_SHA = "c4e591e349e3e57a912dfb15d4aff514d2653113098b59008e1f5c111fc81dc0"
LIB = F2 / "data/assets/lib-v5.json"
RH, RF, RRUNS = f"{HX.L}/src/hx1", f"{HX.L}/src/fused2", f"{HX.L}/runs/dl1"
R4 = [(f"r4-c{l.split()[0]}", int(l.split()[1])) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
R3C2 = ("r3-c2", 650941223)  # development case, smoke only


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def control_sha():
    r = json.loads((CTL / "r4-leo-b5/r4-c1-rep2-long.json").read_text())
    return r["code_sha256"], r["candidate_sha256"]


def check():
    """Remote executed sources vs the control's recorded hashes; only the library may differ. Writes source-identity.json."""
    code, cand = control_sha()
    assert sha(REP2) == REP2_SHA == cand
    remote = {"evaluator.py": f"{RH}/evaluator.py", "context.py": f"{RH}/context.py", "sandbox.py": f"{RH}/sandbox.py",
              "s2ft_base.py": f"{RF}/s2ft_base.py", "skeleton_moves.py": f"{RF}/skeleton_moves.py",
              "kl_sweep.py": f"{RF}/kl_sweep.py", "assets/lib-v4.json": f"{RF}/assets/lib-v4.json",
              "assets/lib-v5.json": f"{RF}/assets/lib-v5.json", "train-v1.json": f"{RH}/train-v1.json",
              "cands/dl1/rep2-long.py": f"{RH}/cands/dl1/rep2-long.py"}
    out = HX.retry(HX.ssh, "sha256sum " + " ".join(remote.values()) +
                   f"; find {HX.L}/src/differometor-fast/src -name '*.py' | sort | xargs sha256sum | sha256sum")
    lines = out.strip().splitlines()
    got = {k: l.split()[0] for k, l in zip(remote, lines)}
    got["differometor-fast tree"] = lines[-1].split()[0]
    want = dict(code, **{"assets/lib-v5.json": sha(LIB), "cands/dl1/rep2-long.py": REP2_SHA,
                         "train-v1.json": sha(F2 / "data/hx1-20261126/train-v1.json")})
    diff = {k: (want.get(k), v) for k, v in got.items() if k in want and want[k] != v}
    rec = dict(checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), control_code_sha256=code, remote=got,
               differences=diff, sbatch_sha256=sha(HERE / "dl1.sbatch"), hx1_sbatch_sha256=sha(ROOT / "lab/hx1/hx1.sbatch"))
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "source-identity.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))
    assert not diff, diff
    return rec


def sync():
    HX.ssh(f"mkdir -p {RH}/cands/dl1 {RRUNS}/slurm {RRUNS}/jobs && chmod 700 {RRUNS}")
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", str(REP2), f"{HX.HOST}:{RH}/cands/dl1/rep2-long.py"])
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", str(LIB), f"{HX.HOST}:{RF}/assets/lib-v5.json"], timeout=600)
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", str(HERE / "dl1.sbatch"), f"{HX.HOST}:{RRUNS}/"])


def batches(which):
    if which == "smoke":
        return [("smoke-b0", [f"{R3C2[0]}-rep2-long-v5 {R3C2[1]} cands/dl1/rep2-long.py 600"], True, 20)]
    lines = [f"{c}-rep2-long-v5 {t} cands/dl1/rep2-long.py 1800" for c, t in R4]
    return [(f"r4-b{i}", g, False, 40) for i, g in enumerate((lines[0:4], lines[4:8], lines[8:10]))]


def submit(which):
    sync()
    check()
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
    done = {j["batch"] for j in rec["jobs"]}
    for batch, g, debug, mins in batches(which):
        if batch in done:
            continue
        jf = DATA / "plan" / f"jobs-{batch}.txt"
        jf.parent.mkdir(parents=True, exist_ok=True)
        jf.write_text("\n".join(g) + "\n")
        HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", str(jf), f"{HX.HOST}:{RRUNS}/jobs/"])
        n = len(g)
        q = f"--qos=boost_qos_dbg --time=00:{mins:02d}:00" if debug else f"--time=00:{mins:02d}:00"
        if n != 4:
            q += f" --ntasks={n} --gres=gpu:{n} --mem={60 * n}G"
        out = HX.retry(HX.ssh, f"cd {RRUNS} && sbatch --parsable {q} dl1.sbatch {RRUNS}/jobs/{jf.name} "
                               f"{RRUNS}/{batch} assets/lib-v5.json")
        jid = out.strip().split(";")[0]
        assert jid.isdigit(), out
        rec["jobs"].append(dict(batch=batch, id=jid, gpus=n, runs=[l.split()[0] for l in g], qos=q,
                                submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
        JOBS.write_text(json.dumps(rec, indent=1))
        HX.note(f"dl1 {batch}: {jid} ({'boost_qos_dbg' if debug else 'normal'}, {mins} min, {n} runs, {n} GPUs, "
                f"runs/dl1/{batch}) submitted {time.strftime('%b %d %H:%M %Z')}")
        print(batch, jid)


def states():
    rec = json.loads(JOBS.read_text())
    out = HX.retry(HX.ssh, f"sacct -X -n -P -j {','.join(j['id'] for j in rec['jobs'])} -o JobID,State,Elapsed,Start")
    return rec, {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def status():
    rec, st = states()
    for j in rec["jobs"]:
        print(j["batch"], j["id"], *st.get(j["id"], ["?"]))


LIVE = ("PENDING", "RUNNING", "REQUEUED", "CONFIGURING", "COMPLETING")


def wait(poll=300):
    while True:
        rec, st = states()
        if not [j for j in rec["jobs"] if st.get(j["id"], ["PENDING"])[0].split()[0] in LIVE]:
            return
        time.sleep(poll)


def pull():
    for j in json.loads(JOBS.read_text())["jobs"]:
        dst = DATA / "raw" / j["batch"]
        dst.mkdir(parents=True, exist_ok=True)
        HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", f"{HX.HOST}:{RRUNS}/{j['batch']}/", f"{dst}/"], timeout=900)
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", f"{HX.HOST}:{RRUNS}/slurm/", f"{DATA}/raw/slurm/"], timeout=600)


def ledger():
    rec, st = states()
    led = {}
    for j in rec["jobs"]:
        s = st.get(j["id"])
        if s and s[0].split()[0] not in LIVE:
            led[j["id"]] = dict(batch=j["batch"], state=s[0], elapsed=s[1], gpus=j["gpus"],
                                a100_h=round(HX.gpu_hours(s[1], j["gpus"]), 3))
            if not any(f" {j['id']} {s[0]}" in l for l in HX.SUBMITTED.read_text().splitlines()):
                HX.note(f"dl1 {j['batch']}: {j['id']} {s[0]} {s[1]} ({led[j['id']]['a100_h']:.2f} A100-h)")
    (DATA / "gpu_ledger.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} finished jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"check": check, "status": status, "wait": wait, "pull": pull, "ledger": ledger,
     "submit": lambda: submit(a[1])}[a[0]]()
