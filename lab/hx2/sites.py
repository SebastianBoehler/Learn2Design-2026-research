"""HX2 cluster plumbing: HX1's Leonardo and Galvani modules loaded as private copies with HX2 paths patched in.

Touches only jobs HX2 submitted (by ID). Transport retries are short (HX2_RETRY_TRIES, default 6): an expired SSH
certificate or MFA master needs the owner, so callers stop instead of looping.
"""
import importlib.util, json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
HX1 = HERE.parent / "hx1"
os.environ.setdefault("HX1_RETRY_TRIES", os.environ.get("HX2_RETRY_TRIES", "6"))
if str(HX1) not in sys.path:
    sys.path.append(str(HX1))  # cluster_galvani imports `cluster`

DATA_NAME = os.environ.get("HX2_DATA", "hx2-20261127")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


L = _load("hx2_leonardo", HX1 / "cluster.py")
L.DATA = L.F2 / "data" / DATA_NAME
L.RSRC, L.RRUNS = f"{L.L}/src/hx2", f"{L.L}/runs/hx2"
G = _load("hx2_galvani", HX1 / "cluster_galvani.py")
G.R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx2"
G.RSRC, G.RRUNS, G.DATA = f"{G.R}/src", f"{G.R}/runs", L.DATA
DATA, F2 = L.DATA, L.F2
TRAIN = F2 / "data/hx1-20261126/train-v1.json"
EVAL_FILES = [HERE / "evaluator.py", HERE / "evaluator_tail.py", HX1 / "context.py", HX1 / "sandbox.py"]


def note(line):
    with open(L.SUBMITTED, "a") as fh:
        fh.write(line.rstrip() + "\n")


# ---- Leonardo ---------------------------------------------------------------------------------------------------
def leo_sync():
    L.ssh(f"mkdir -p {L.RSRC}/cands {L.RRUNS}/slurm")
    files = [str(f) for f in EVAL_FILES] + [str(HERE / "hx2.sbatch"), str(TRAIN)]
    L.retry(L.sh, ["rsync", "-e", L.RSYNC_E, "-a", "--checksum", *files, f"{L.HOST}:{L.RSRC}/"], timeout=600)
    L.retry(L.sh, ["rsync", "-e", L.RSYNC_E, "-a", "--checksum", str(HX1 / "controls"), f"{L.HOST}:{L.RSRC}/"])


def leo_submit(batch, jobs, minutes=30, gpus=4):
    """jobs: [(name, topology seed, local candidate, budget, opt seed or None)]; debug QOS, one node."""
    cdir = DATA / "cands" / batch
    cdir.mkdir(parents=True, exist_ok=True)
    lines = []
    for name, seed, cand, bud, oseed in jobs:
        dst = cdir / f"{name}.py"
        dst.write_text(Path(cand).read_text())
        lines.append(f"{name} {seed} cands/{batch}/{dst.name} {bud} {'-' if oseed is None else oseed}")
    (cdir / "jobs.txt").write_text("\n".join(lines) + "\n")
    L.retry(L.sh, ["rsync", "-e", L.RSYNC_E, "-a", str(cdir), f"{L.HOST}:{L.RSRC}/cands/"])
    q = f"--qos=boost_qos_dbg --time=00:{minutes:02d}:00"
    if gpus != 4:
        q += f" --ntasks={gpus} --gres=gpu:{gpus} --mem={60 * gpus}G"
    out = L.retry(L.ssh, f"cd {L.RSRC} && sbatch --parsable {q} hx2.sbatch {L.RSRC}/cands/{batch}/jobs.txt "
                         f"{L.RRUNS}/{batch}")
    jid = out.strip().split(";")[0]
    note(f"hx2 {batch}: {jid} (boost_qos_dbg, {minutes} min, {len(jobs)} evals, {gpus} GPUs, runs/hx2/{batch}) "
         f"submitted {time.strftime('%b %d %H:%M %Z')}")
    return jid


# ---- Galvani ----------------------------------------------------------------------------------------------------
def gal_sync():
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {G.R} {G.RSRC}/cands {G.RRUNS} {G.R}/slurm {G.R}/fused2/assets")
    files = [str(f) for f in EVAL_FILES] + [str(HERE / "galvani/job.sbatch"), str(HERE / "galvani/submit.sh"),
                                            str(TRAIN)]
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *files, f"{G.HOST}:{G.RSRC}/"],
            timeout=600)
    py = sorted(str(p) for p in F2.glob("*.py"))
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *py, f"{G.HOST}:{G.R}/fused2/"],
            timeout=600)
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", str(F2 / "assets/lib-v4.json"),
                   str(F2 / "assets/endpoint_library.json"), f"{G.HOST}:{G.R}/fused2/assets/"], timeout=600)
    # fused_runner (S2fTX ctl) hashes assets/endpoint_library.json at start; missing on Nov 28 -> ctl rerun


def gal_submit(batch, jobs, minutes=30, mode="hx1"):
    """jobs: [(name, topology seed, candidate path | optimizer seed, budget, opt seed or None)]; one A100 per job.
    mode hx1 runs the HX2 evaluator; mode s2ftx runs S2fTX + lib-v4 (candidate slot holds the optimizer seed)."""
    cdir = DATA / "cands" / batch
    cdir.mkdir(parents=True, exist_ok=True)
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {G.RSRC}/cands/{batch}")
    rows = []
    for name, seed, cand, bud, oseed in jobs:
        if mode == "hx1":
            dst = cdir / f"{name}.py"
            dst.write_text(Path(cand).read_text())
            rows.append((name, seed, "-" if oseed is None else str(oseed), f"cands/{batch}/{dst.name}", bud))
        else:
            rows.append((name, seed, str(cand), "-", bud))
    (cdir / "jobs.txt").write_text("\n".join(" ".join(map(str, r)) for r in rows) + "\n")
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--chmod=go-rwx", f"{cdir}/", f"{G.HOST}:{G.RSRC}/cands/{batch}/"])
    t = f"{minutes // 60:02d}:{minutes % 60:02d}:00"
    ids = []
    for name, seed, oseed, cand, bud in rows:
        out = G.ssh(f"bash {G.RSRC}/submit.sh {batch}-{name} {mode} {name} {seed} {oseed} {cand} {bud} "
                    f"{G.RRUNS}/{batch} {t}", timeout=240)
        ids.append(out.strip().splitlines()[-1])
    G.note(f"hx2 {batch}: {','.join(ids)} (a100-galvani normal, {minutes} min, {len(jobs)} evals, {mode}, "
           f"runs/{batch}) submitted {time.strftime('%b %d %H:%M %Z')}")
    return ids


def gal_states(ids):
    """{job id: (state, elapsed seconds)} for exact IDs."""
    out = G.retry(G.ssh, f"sacct -X -n -P -j {','.join(ids)} -o JobID,State,Elapsed")
    st = {}
    for l in out.strip().splitlines():
        j, s, e = l.split("|")
        st[j] = (s.split()[0], G._secs(e))
    return st


GAL_CAP = int(os.environ.get("HX2_GAL_CAP", "12"))  # owner: at most 12 HX2 jobs on Galvani at once (Nov 27)


def gal_mine(prefix="l2d-hx2-"):
    """Number of this campaign's jobs in Galvani's queue (pending or running), by job-name prefix."""
    out = G.retry(G.ssh, "squeue -u $USER -h -o %j")
    return sum(1 for l in out.split() if l.startswith(prefix))


def gal_run(batch, jobs, ledger, minutes=32, poll=60):
    """Submit when the 12-job cap allows, wait for every job, book A100-hours, pull. Returns (results, ids)."""
    pend = DATA / "pending" / f"{batch}.json"
    if pend.exists():  # resume after a transport failure: wait on the jobs already submitted
        ids = json.loads(pend.read_text())["ids"]
    else:
        while gal_mine() + len(jobs) > GAL_CAP:
            time.sleep(poll)
        ids = gal_submit(batch, jobs, minutes=minutes)
        pend.parent.mkdir(parents=True, exist_ok=True)
        pend.write_text(json.dumps(dict(ids=ids, jobs=[j[0] for j in jobs])))
    while True:
        st = gal_states(ids)
        if len(st) == len(ids) and all(s not in G.TERMINAL_WAIT for s, _ in st.values()):
            break
        time.sleep(poll)
    for j, (s, sec) in st.items():
        book(ledger, j, sec / 3600, "galvani A100 (1 GPU)")
    dst = G.pull(batch)
    return {n: G.read_result(dst, n) for n, *_ in jobs}, ids


def book(ledger, key, gpu_h, hw):
    p = DATA / ledger
    d = json.loads(p.read_text()) if p.exists() else {}
    d[str(key)] = dict(gpu_h=round(gpu_h, 4), hw=hw)
    p.write_text(json.dumps(d, indent=1))


def spent():
    """A100-hours booked by HX2 across both clusters."""
    tot = 0.0
    for p in DATA.glob("gpu_*.json"):
        tot += sum(v["gpu_h"] for v in json.loads(p.read_text()).values())
    return tot
