"""FL1 (docs/research/2026-11-28-fl1-protocol.md): source-identity check, submit, wait, pull and book L4 and AD.

    .venv/bin/python lab/fl1/campaign.py check                 # remote hashes vs REF's (DL1 lib-v5) recorded hashes
    .venv/bin/python lab/fl1/campaign.py submit smoke|fid|r4
    .venv/bin/python lab/fl1/campaign.py status | wait | pull | ledger

Leonardo plumbing is lab/hx1/cluster.py's. Only jobs this module submitted (jobs.json, by ID) are queried or pulled.
"""
import hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster as HX  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/fl1-20261128"
JOBS = DATA / "jobs.json"
REF = F2 / "data/dl1-20261128"  # REF: DL1 lib-v5 Leonardo runs r4-b0..b2 (65421603/08/13)
REF_TREE = json.loads((REF / "source-identity.json").read_text())["remote"]["differometor-fast tree"]
LIB = F2 / "data/assets/lib-v5.json"
ARMS = {"l4": HERE / "cands/rep2-long-l4.py", "ad": HERE / "cands/rep2-long-ad.py"}
RH, RF, RRUNS, RFL = f"{HX.L}/src/hx1", f"{HX.L}/src/fused2", f"{HX.L}/runs/fl1", f"{HX.L}/src/fl1"
R4 = [(f"r4-c{l.split()[0]}", int(l.split()[1])) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
R3C2 = ("r3-c2", 650941223)  # development case, smoke only
FID = (650941223, 1363760596, 239637960, 1211049875)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ref_sha():
    r = json.loads((REF / "raw/r4-b0/r4-c1-rep2-long-v5.json").read_text())
    return r["code_sha256"]


def check():
    """Remote executed sources vs REF's recorded hashes; only the candidate may differ. Writes source-identity.json."""
    code = ref_sha()
    remote = {"evaluator.py": f"{RH}/evaluator.py", "context.py": f"{RH}/context.py", "sandbox.py": f"{RH}/sandbox.py",
              "s2ft_base.py": f"{RF}/s2ft_base.py", "skeleton_moves.py": f"{RF}/skeleton_moves.py",
              "kl_sweep.py": f"{RF}/kl_sweep.py", "assets/lib-v5.json": f"{RF}/assets/lib-v5.json",
              "train-v1.json": f"{RH}/train-v1.json", "cands/fl1/rep2-long-l4.py": f"{RH}/cands/fl1/rep2-long-l4.py",
              "cands/fl1/rep2-long-ad.py": f"{RH}/cands/fl1/rep2-long-ad.py", "fl1.sbatch": f"{RRUNS}/fl1.sbatch",
              "dl1.sbatch": f"{HX.L}/runs/dl1/dl1.sbatch"}
    out = HX.retry(HX.ssh, "sha256sum " + " ".join(remote.values()) +
                   f"; find {HX.L}/src/differometor-fast/src -name '*.py' | sort | xargs sha256sum | sha256sum")
    lines = out.strip().splitlines()
    got = {k: l.split()[0] for k, l in zip(remote, lines)}
    got["differometor-fast tree"] = lines[-1].split()[0]
    want = dict(code, **{"train-v1.json": sha(F2 / "data/hx1-20261126/train-v1.json"), "differometor-fast tree": REF_TREE,
                         "cands/fl1/rep2-long-l4.py": sha(ARMS["l4"]), "cands/fl1/rep2-long-ad.py": sha(ARMS["ad"]),
                         "fl1.sbatch": sha(HERE / "fl1.sbatch"), "dl1.sbatch": sha(ROOT / "lab/dl1/dl1.sbatch")})
    assert want["assets/lib-v5.json"] == sha(LIB)
    diff = {k: (want.get(k), v) for k, v in got.items() if want.get(k) != v}
    rec = dict(checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), ref_code_sha256=code, remote=got,
               differences=diff, ref_differometor_tree=REF_TREE, fl1_sbatch_sha256=sha(HERE / "fl1.sbatch"))
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "source-identity.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))
    assert not diff, diff
    return rec


def sync():
    HX.ssh(f"mkdir -p {RH}/cands/fl1 {RRUNS}/slurm {RRUNS}/jobs {RFL}/fid && chmod 700 {RRUNS} {RFL}")
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", *map(str, ARMS.values()), f"{HX.HOST}:{RH}/cands/fl1/"])
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", str(HERE / "fl1.sbatch"), str(HERE / "fid.sbatch"),
                     f"{HX.HOST}:{RRUNS}/"])
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", str(HERE / "fidelity.py"), f"{HX.HOST}:{RFL}/"])
    HX.retry(HX.sh, ["rsync", "-e", HX.RSYNC_E, "-a", "--checksum", f"{DATA}/fid/", f"{HX.HOST}:{RFL}/fid/"], timeout=600)


def batches(which):
    """(batch, job lines, debug, minutes); r4 batches interleave the arms and group cases as REF (c1-4, c5-8, c9-10)."""
    if which == "smoke":
        return [("smoke-b0", [f"{R3C2[0]}-rep2-long-{a} {R3C2[1]} cands/fl1/rep2-long-{a}.py 600" for a in ARMS], True, 20)]
    out = []
    for i, g in enumerate((R4[0:4], R4[4:8], R4[8:10])):
        for a in ARMS:
            out.append((f"r4-{a}-b{i}", [f"{c}-rep2-long-{a} {t} cands/fl1/rep2-long-{a}.py 1800" for c, t in g], False, 40))
    return out


def record(rec, **job):
    rec["jobs"].append(dict(job, submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
    JOBS.write_text(json.dumps(rec, indent=1))


def submit(which):
    sync()
    check()
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
    done = {j["batch"] for j in rec["jobs"]}
    if which == "fid":
        if "fid-b0" not in done:
            out = HX.retry(HX.ssh, f"cd {RRUNS} && sbatch --parsable fid.sbatch {RRUNS}/fid-b0 {' '.join(map(str, FID))}")
            jid = out.strip().split(";")[0]
            assert jid.isdigit(), out
            record(rec, batch="fid-b0", id=jid, gpus=4, runs=[f"fid-{t}" for t in FID], qos="boost_qos_dbg 25 min")
            HX.note(f"fl1 fid-b0: {jid} (boost_qos_dbg, 25 min, 4 GPUs, runs/fl1/fid-b0) submitted "
                    f"{time.strftime('%b %d %H:%M %Z')}")
            print("fid-b0", jid)
        return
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
        out = HX.retry(HX.ssh, f"cd {RRUNS} && sbatch --parsable {q} fl1.sbatch {RRUNS}/jobs/{jf.name} "
                               f"{RRUNS}/{batch} assets/lib-v5.json")
        jid = out.strip().split(";")[0]
        assert jid.isdigit(), out
        record(rec, batch=batch, id=jid, gpus=n, runs=[l.split()[0] for l in g], qos=q)
        HX.note(f"fl1 {batch}: {jid} ({'boost_qos_dbg' if debug else 'normal'}, {mins} min, {n} runs, {n} GPUs, "
                f"runs/fl1/{batch}) submitted {time.strftime('%b %d %H:%M %Z')}")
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
        live = [j["batch"] for j in rec["jobs"] if st.get(j["id"], ["PENDING"])[0].split()[0] in LIVE]
        print(time.strftime("%H:%M"), "live:", live, flush=True)
        if not live:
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
                HX.note(f"fl1 {j['batch']}: {j['id']} {s[0]} {s[1]} ({led[j['id']]['a100_h']:.2f} A100-h)")
    (DATA / "gpu_ledger.json").write_text(json.dumps(led, indent=1))
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} finished jobs")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"check": check, "status": status, "wait": wait, "pull": pull, "ledger": ledger,
     "submit": lambda: submit(a[1])}[a[0]]()
