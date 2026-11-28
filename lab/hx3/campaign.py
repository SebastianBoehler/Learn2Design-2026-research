"""HX3 campaign plumbing on Leonardo (account aifac_p02_1675 only): sync, plan lines, submit, wait, book, pull.
Transport (one SSH master connection, retries) comes from lab/hx1/cluster.py. Touches only l2d-hx3c jobs it submitted
itself, by job ID. Remote code lives in src/hx3c (the HX3 checks' src/hx3 stays as it was).

    .venv/bin/python lab/hx3/campaign.py sync | state JOBID | book JOBID
"""
import importlib.util
import json
import shutil
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("hx1_cluster", HERE.parent / "hx1" / "cluster.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

ACCOUNT = "aifac_p02_1675"
RH, RRUNS, CACHE = f"{C.L}/src/hx3c", f"{C.L}/runs/hx3c", f"{C.L}/cache/hx3c/shared"
DATA = C.F2 / "data" / "hx3-20261128"
CODE = ["evaluator.py", "budget.py", "jaxcache.py", "blocks.py", "hx3.sbatch"]
HX1_CORE = ["evaluator.py", "context.py", "sandbox.py"]
R3 = {f"r3-c{i}": (int(l.split()[1]), int(l.split()[2]))
      for i, l in enumerate((C.F2 / "r3cases.txt").read_text().splitlines(), 1)}
DEV = [(c, R3[c][0]) for c in ("r3-c1", "r3-c2", "r3-c3", "r3-c4", "r3-c5", "r3-c7", "r3-c8", "r3-c9")]
DEBUG_SLOT = threading.Semaphore(1)  # at most one debug job of ours at a time (half of MaxJobsPU = 2)
_LEDGER_LOCK = threading.Lock()


def sync():
    C.ssh(f"mkdir -p {RH}/hx1 {RH}/cands {RH}/probes {RRUNS}/slurm {CACHE}")
    files = [str(HERE / f) for f in CODE] + [str(C.F2 / "data/hx1-20261126/train-v1.json")]
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", *files, f"{C.HOST}:{RH}/"], timeout=600)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", *[str(HERE.parent / "hx1" / f) for f in HX1_CORE],
                   f"{C.HOST}:{RH}/hx1/"])
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", str(HERE / "probes" / "warm.py"), f"{C.HOST}:{RH}/probes/"])


def ev_line(name, cand_rel, seed, budget, cache=True, opt_seed=None):
    """Plan line for one evaluator run; cand_rel is relative to the remote hx3c dir (e.g. cands/r01/V1.py)."""
    kill = int(budget) + 600 + 240
    return (f"{name} {kill} @H@/evaluator.py --candidate @H@/{cand_rel} --topology-seed {seed} --budget-s {budget} "
            f"--train @H@/train-v1.json --require-gpu" + (f" --cache-root {CACHE}" if cache else "")
            + (f" --opt-seed {opt_seed}" if opt_seed is not None else "") + f" --out @O@/{name}.json")


def ctl_line(name, seed, opt_seed, budget=1800):
    """S2fTX + lib-v4 with H2H ctl flags on its own schedule (as lab/hx1/hx1ctl.sbatch)."""
    return (f"{name} {budget + 900} fused_runner.py --k-steps 32 --commit-rows 4 --eval-equivalent --budget {budget} "
            f"--topology-seed {seed} --optimizer-seed {opt_seed} --out @O@/{name} --library assets/lib-v4.json")


def stage_cands(batch, cands):
    """Copy {file name: local path} to DATA/cands/<batch>/ and to the cluster; returns the remote-relative dir."""
    d = DATA / "cands" / batch
    d.mkdir(parents=True, exist_ok=True)
    for fname, src in cands.items():
        if Path(src).resolve() != (d / fname).resolve():
            shutil.copyfile(src, d / fname)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", str(d), f"{C.HOST}:{RH}/cands/"])
    return f"cands/{batch}"


def submit(batch, lines, nodes, debug=True, minutes=30, tag="hx3"):
    assert len(lines) <= 4 * nodes, (len(lines), nodes)
    plan = DATA / "plans" / f"{batch}.txt"
    plan.parent.mkdir(parents=True, exist_ok=True)
    plan.write_text("\n".join(lines) + "\n")
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", str(plan), f"{C.HOST}:{RH}/plan-{batch}.txt"])
    q = f"--qos=boost_qos_dbg --time=00:{minutes:02d}:00" if debug else f"--time={minutes // 60}:{minutes % 60:02d}:00"
    out = C.retry(C.ssh, f"cd {RH} && sbatch --parsable --account={ACCOUNT} {q} --nodes={nodes} --ntasks={4 * nodes} "
                         f"hx3.sbatch {RH}/plan-{batch}.txt {RRUNS}/{batch}")
    jid = out.strip().split(";")[0]
    assert jid.isdigit(), out
    rec = dict(batch=batch, job=jid, account=ACCOUNT, qos="boost_qos_dbg" if debug else "normal", minutes=minutes,
               nodes=nodes, gpus=4 * nodes, runs=len(lines), plan=str(plan.relative_to(C.ROOT)),
               submitted=time.strftime("%Y-%m-%d %H:%M %Z"))
    with _LEDGER_LOCK, open(DATA / "jobs.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    C.note(f"{tag} {batch}: {jid} ({rec['qos']}, {minutes} min, {len(lines)} runs, {nodes} nodes, runs/hx3c/{batch}) "
           f"submitted {time.strftime('%b %d %H:%M %Z')}")
    return jid


def book(jid, gpus):
    st, el = C.state(jid)
    with _LEDGER_LOCK:
        p = DATA / "gpu_ledger.json"
        d = json.loads(p.read_text()) if p.exists() else {}
        d[str(jid)] = round(C.gpu_hours(el, gpus), 3)
        p.write_text(json.dumps(d, indent=1))
    return st, el, d[str(jid)]


def gpu_spent():
    p = DATA / "gpu_ledger.json"
    return sum(json.loads(p.read_text()).values()) if p.exists() else 0.0


def pull(batch):
    dst = DATA / "raw" / batch
    dst.mkdir(parents=True, exist_ok=True)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", f"{C.HOST}:{RRUNS}/{batch}/", f"{dst}/"], timeout=900)
    return dst


def run(batch, lines, nodes, debug=True, minutes=30, tag="hx3", poll=60):
    """Submit, wait, book and pull one batch; the debug slot is held from submit to finish."""
    if debug:
        DEBUG_SLOT.acquire()
    try:
        jid = submit(batch, lines, nodes, debug, minutes, tag)
        print(f"{batch}: job {jid} ({len(lines)} runs, {nodes} nodes)", flush=True)
        st, el = C.wait(jid, poll=poll)
    finally:
        if debug:
            DEBUG_SLOT.release()
    st, el, gh = book(jid, 4 * nodes)
    C.note(f"{tag} {batch}: {jid} {st} {el} ({gh:.2f} A100-h)")
    return jid, st, pull(batch)


def read_result(dst, name):
    return C.read_result(dst, name)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sync":
        sync()
    elif cmd == "state":
        print(C.state(sys.argv[2]))
    elif cmd == "book":
        print(book(sys.argv[2], int(sys.argv[3])))
