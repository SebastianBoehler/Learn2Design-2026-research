"""Leonardo plumbing for HX1: sync code and candidates, submit one node per batch, wait, pull results.
Touches only l2d-hx1 jobs it submitted itself (by job ID); never other jobs on the account."""
import json, os, subprocess, time
from pathlib import Path

HOST = "cineca-leonardo"
L = "/leonardo_work/AIFAC_P02_1675/l2d"
RSRC, RRUNS = f"{L}/src/hx1", f"{L}/runs/hx1"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data" / os.environ.get("HX1_DATA", "hx1-20261126")  # replicate 2: hx1r2-20261127
SUBMITTED = F2 / "leonardo/submitted.txt"
CODE = ["evaluator.py", "context.py", "sandbox.py", "hx1.sbatch", "hx1ctl.sbatch"]
# One persistent master connection, opened while the short-lived SSH certificate is valid, carries every later
# ssh/rsync call (the certificate is checked only at authentication).
MUX = ["-o", "BatchMode=yes", "-o", "ControlMaster=auto", "-o", "ControlPath=~/.ssh/hx1-cm-%C",
       "-o", "ControlPersist=24h", "-o", "ServerAliveInterval=30"]
RSYNC_E = "ssh " + " ".join(MUX)


def sh(cmd, timeout=180, check=True):
    p = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=timeout)
    if check and p.returncode:
        raise RuntimeError(f"{cmd}: {p.returncode} {p.stderr[-800:]}")
    return p.stdout


def ssh(remote, timeout=180, check=True):
    return sh(["ssh", *MUX, HOST, remote], timeout, check)


def retry(f, *a, tries=int(os.environ.get("HX1_RETRY_TRIES", "100")), **k):
    """Transport failures wait (100 tries: up to about 8 h; follow-up runs use 12) instead of crashing: an expired
    certificate needs the owner."""
    for i in range(tries):
        try:
            return f(*a, **k)
        except (RuntimeError, subprocess.TimeoutExpired) as e:
            if i == tries - 1:
                raise
            print(f"transport retry {i + 1}: {str(e)[:200]}", flush=True)
            time.sleep(min(300, 30 * (i + 1)))


def sync_code():
    ssh(f"mkdir -p {RSRC}/cands {RRUNS}/slurm")
    files = [str(HERE / f) for f in CODE] + [str(DATA / "train-v1.json")]
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", "--checksum", *files, f"{HOST}:{RSRC}/"], timeout=600)
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", "--checksum", str(HERE / "controls"), str(HERE / "smoke"), f"{HOST}:{RSRC}/"])


def note(line):
    with open(SUBMITTED, "a") as fh:
        fh.write(line.rstrip() + "\n")


def submit(batch, jobs, debug=True, minutes=30, gpus=4, script="hx1.sbatch"):
    """jobs: [(name, seed, local candidate path, budget)]; candidates are copied to cands/<batch>/.
    script hx1ctl.sbatch takes (name, seed, optimizer seed, budget) lines (S2fTX control, no candidate)."""
    cdir = DATA / "cands" / batch
    cdir.mkdir(parents=True, exist_ok=True)
    lines = []
    for name, seed, cand, bud in jobs:
        if script != "hx1.sbatch":
            lines.append(f"{name} {seed} {cand} {bud}")
            continue
        dst = cdir / Path(cand).name
        if Path(cand).resolve() != dst.resolve():
            dst.write_text(Path(cand).read_text())
        lines.append(f"{name} {seed} cands/{batch}/{dst.name} {bud}")
    (cdir / "jobs.txt").write_text("\n".join(lines) + "\n")
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", str(cdir), f"{HOST}:{RSRC}/cands/"])
    qos = f"--qos=boost_qos_dbg --time=00:{minutes:02d}:00" if debug else f"--time={minutes // 60}:{minutes % 60:02d}:00"
    if gpus != 4:
        qos += f" --ntasks={gpus} --gres=gpu:{gpus} --mem={60 * gpus}G"
    out = retry(ssh, f"cd {RSRC} && sbatch --parsable {qos} {script} {RSRC}/cands/{batch}/jobs.txt {RRUNS}/{batch}")
    jid = out.strip().split(";")[0]
    note(f"hx1 {batch}: {jid} ({'boost_qos_dbg' if debug else 'normal'}, {minutes} min, {len(jobs)} evals, {gpus} GPUs, "
         f"runs/hx1/{batch}) submitted {time.strftime('%b %d %H:%M %Z')}")
    return jid


def state(jid):
    out = retry(ssh, f"sacct -X -n -P -j {jid} -o State,Elapsed")  # noqa: E501
    return out.strip().splitlines()[0].split("|") if out.strip() else ["PENDING", "00:00:00"]


def wait(jid, poll=60):
    while True:
        st, el = state(jid)
        if st.split()[0] not in ("PENDING", "RUNNING", "REQUEUED", "CONFIGURING", "COMPLETING"):
            return st, el
        time.sleep(poll)


def pull(batch):
    dst = DATA / "raw" / batch
    dst.mkdir(parents=True, exist_ok=True)
    retry(sh, ["rsync", "-e", RSYNC_E, "-a", f"{HOST}:{RRUNS}/{batch}/", f"{dst}/"], timeout=600)
    return dst


def read_result(dst, name):
    """Evaluator JSON, or a partial record rebuilt from the trace when the process was killed."""
    p = dst / f"{name}.json"
    if p.exists():
        return json.loads(p.read_text())
    tr = dst / f"{name}.trace.jsonl"
    trace = [json.loads(l) for l in tr.read_text().splitlines() if l.strip()] if tr.exists() else []
    err = (dst / f"{name}.err").read_text()[-2000:] if (dst / f"{name}.err").exists() else ""
    marks = {str(s): min([b for t, b, _ in trace if t <= s], default=None) for s in (300, 600, 900, 1200, 1800)}
    return dict(status="killed", error="no result written (hard timeout or crash)\n" + err, trace=trace,
                best_at=marks, best=min([b for _, b, _ in trace], default=None))


def gpu_hours(elapsed, gpus=4):
    h, m, s = (int(x) for x in elapsed.split(":")[-3:]) if elapsed.count(":") == 2 else (0, *map(int, elapsed.split(":")))
    return gpus * (h + m / 60 + s / 3600)
