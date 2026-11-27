"""Galvani plumbing for the HX1 follow-up (replicate 2 and fresh held-out runs), same interface as cluster.py.

One evaluation per one-A100 job, each through the on-cluster controller galvani/submit.sh (held submit, nonce,
ledger, verify, release). A batch's ID is the comma-joined list of its job IDs. Touches only jobs it submitted.
Uses the operator's Galvani SSH master (~/.ssh/config); when it is gone, transport fails after a few tries and the
caller stops instead of waiting for a human MFA login.
"""
import os, subprocess, time
from pathlib import Path

from cluster import DATA, F2, SUBMITTED, read_result  # noqa: F401  (shared local layout and result reader)

HOST = "mlcloud-galvani"
R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx1r2"
RSRC, RRUNS = f"{R}/src", f"{R}/runs"
HERE = Path(__file__).resolve().parent
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20"]
RSYNC_E = "ssh -o BatchMode=yes -o ConnectTimeout=20"
SUFFIX = os.environ.get("HX1_BATCH_SUFFIX", "")  # rerun of a round whose first attempt lost its record (r20 -> r20b)
TERMINAL_WAIT = ("PENDING", "RUNNING", "REQUEUED", "CONFIGURING", "COMPLETING", "SUSPENDED")


def sh(cmd, timeout=180, check=True):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and p.returncode:
        raise RuntimeError(f"{cmd}: {p.returncode} {p.stderr[-800:]}")
    return p.stdout


def ssh(remote, timeout=180, check=True):
    return sh([*SSH, HOST, remote], timeout, check)


def retry(f, *a, tries=int(os.environ.get("HX1_RETRY_TRIES", "6")), **k):
    for i in range(tries):
        try:
            return f(*a, **k)
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            if i == tries - 1:
                raise
            print(f"galvani transport retry {i + 1}: {str(e)[:200]}", flush=True)
            time.sleep(min(120, 20 * (i + 1)))


def note(line):
    with open(DATA / "galvani-submitted.txt", "a") as fh:
        fh.write(line.rstrip() + "\n")


def sync_code():
    """Evaluator, controller, job script, controls, train data and the frozen fused2 modules (own copy)."""
    retry(ssh, f"umask 077; mkdir -p -m 700 {R} {RSRC}/cands {RRUNS} {R}/slurm {R}/fused2/assets")
    files = [str(HERE / f) for f in ("evaluator.py", "context.py", "sandbox.py", "galvani/job.sbatch",
                                     "galvani/submit.sh")] + [str(DATA.parent / "hx1-20261126/train-v1.json")]
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *files, f"{HOST}:{RSRC}/"], timeout=600)
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", str(HERE / "controls"),
               f"{HOST}:{RSRC}/"])
    py = sorted(str(p) for p in F2.glob("*.py"))
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *py, f"{HOST}:{R}/fused2/"], timeout=600)
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", str(F2 / "assets/lib-v4.json"),
               f"{HOST}:{R}/fused2/assets/"], timeout=600)


def mine():
    """Number of this task's queued or running Galvani jobs (names l2d-hx1-*); the owner's cap is 12 at once."""
    out = retry(ssh, "squeue -u $USER -h -o %j")
    return sum(1 for l in out.split() if l.startswith("l2d-hx1-"))


def submit(batch, jobs, debug=False, minutes=45, mode="hx1", cap=12, cpus=8):
    """Each job waits until fewer than cap of this task's jobs are queued or running (rounds use 12, others 8)."""
    batch += SUFFIX
    """jobs: [(name, seed, local candidate path, budget)] (mode hx1) or [(name, seed, oseed, budget)] (mode s2ftx)."""
    cdir = DATA / "cands" / batch
    cdir.mkdir(parents=True, exist_ok=True)
    lines = []
    for name, seed, cand, bud in jobs:
        if mode == "hx1":
            dst = cdir / Path(cand).name
            if Path(cand).resolve() != dst.resolve():
                dst.write_text(Path(cand).read_text())
            cand = f"cands/{batch}/{dst.name}"
        lines.append(f"{name} {seed} {cand} {bud}")
    (cdir / "jobs.txt").write_text("\n".join(lines) + "\n")
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", "--chmod=go-rwx", str(cdir), f"{HOST}:{RSRC}/cands/"])
    t = f"{minutes // 60:02d}:{minutes % 60:02d}:00"
    ids = []
    for l in lines:
        name, seed, cand, bud = l.split()
        oseed, cand = (cand, "-") if mode == "s2ftx" else ("0", cand)
        task = f"{batch}-{name}"
        while mine() >= cap:
            time.sleep(120)
        # one sbatch attempt per task: a transport failure here is not retried (the ledger/reserve would refuse)
        out = ssh(f"bash {RSRC}/submit.sh {task} {mode} {name} {seed} {oseed} {cand} {bud} {RRUNS}/{batch} {t} {cpus}",
                  timeout=240)
        ids.append(out.strip().splitlines()[-1])
    jid = ",".join(ids)
    note(f"hx1r2 {batch}: {jid} (a100-galvani normal, {minutes} min, {len(jobs)} evals, {mode}, runs/{batch}) "
         f"{cpus} CPUs, submitted {time.strftime('%b %d %H:%M %Z')}")
    return jid


def _secs(el):
    d, _, hms = el.rpartition("-")
    h, m, s = (int(x) for x in hms.split(":")) if hms.count(":") == 2 else (0, *map(int, hms.split(":")))
    return int(d or 0) * 86400 + h * 3600 + m * 60 + s


def state(jid):
    out = retry(ssh, f"sacct -X -n -P -j {jid} -o JobID,State,Elapsed")
    rows = [l.split("|") for l in out.strip().splitlines() if l.strip()]
    if len(rows) < len(jid.split(",")):
        return ["PENDING", "00:00:00"]
    tot = sum(_secs(r[2]) for r in rows)
    sts = [r[1].split()[0] for r in rows]
    agg = next((s for s in sts if s in TERMINAL_WAIT), None) or ("COMPLETED" if set(sts) == {"COMPLETED"}
                                                                  else ",".join(sorted(set(sts))))
    return [agg, f"{tot // 3600:02d}:{tot % 3600 // 60:02d}:{tot % 60:02d}"]


def wait(jid, poll=60):
    while True:
        st, el = state(jid)
        if st.split()[0] not in TERMINAL_WAIT:
            return st, el
        time.sleep(poll)


def pull(batch):
    batch += SUFFIX
    dst = DATA / "raw" / batch
    dst.mkdir(parents=True, exist_ok=True)
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", f"{HOST}:{RRUNS}/{batch}/", f"{dst}/"], timeout=600)
    return dst


def gpu_hours(elapsed):
    """elapsed is the summed one-GPU elapsed time of the batch's jobs."""
    return _secs(elapsed) / 3600
