"""HX4 Leonardo plumbing (account aifac_p02_1675 only; debug QOS for development rounds): sync, plan lines, submit,
wait, book, pull. Transport from lab/hx1/cluster.py. Touches only l2d-hx4 jobs it submitted itself, by job ID.
Remote code in src/hx4 (the HX3 evaluator files, unchanged, plus lab/hx1 core); runs in runs/hx4; cache cache/hx4.

    .venv/bin/python lab/hx4/hx4_campaign.py sync | cases | state JOBID
"""
import hashlib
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
RH, RRUNS, CACHE = f"{C.L}/src/hx4", f"{C.L}/runs/hx4", f"{C.L}/cache/hx4/shared"
DATA = C.F2 / "data" / "hx4-20261128"
LIB = "assets/lib-v5.json"
LIB_SHA = "db2999a6cbb1bf1dce38c00287c63b43689aa1daf917f2d02c21c592b4adec99"
HX3_CODE = ["evaluator.py", "budget.py", "jaxcache.py", "blocks.py"]
HX1_CORE = ["evaluator.py", "context.py", "sandbox.py"]
OPT_SEEDS = (1, 2)
DEV_BUDGET = 600
DEBUG_SLOT = threading.Semaphore(1)  # at most one debug job of ours at a time (MaxJobsPU = 2; GS1 may need one)
_LOCK = threading.Lock()


def dev_cases():
    """R3 development cases of HX3 (c1-c5, c7-c9) plus HX1 fresh set 1's fx-c1..c4 (none in Round 4 or fresh set 4)."""
    r3 = [(f"r3-c{i}", int(l.split()[1])) for i, l in enumerate((C.F2 / "r3cases.txt").read_text().splitlines(), 1)]
    fx = json.loads((C.F2 / "data/hx1-20261126/fresh-cases.json").read_text())["cases"]
    return [(c, s) for c, s in r3 if c not in ("r3-c6", "r3-c10")] + [(c["case"], c["topology_seed"]) for c in fx[:4]]


DEV = dev_cases()
PAIRS = [(c, s, o) for c, s in DEV for o in OPT_SEEDS]  # (case, topology seed, optimizer seed)


def key(case, o):
    return f"{case}-s{o}"


def write_cases():
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "dev-cases.json").write_text(json.dumps(dict(
        rule="R3 c1-c5, c7-c9 (HX3 development) + HX1 fresh set 1 fx-c1..c4; optimizer seeds 1, 2",
        cases=[dict(case=c, topology_seed=s) for c, s in DEV], opt_seeds=list(OPT_SEEDS)), indent=1))


def sync():
    C.ssh(f"mkdir -p {RH}/hx1 {RH}/cands {RH}/probes {RRUNS}/slurm {CACHE}")
    files = [str(HERE.parent / "hx3" / f) for f in HX3_CODE] + [str(HERE / "hx4.sbatch"),
                                                                 str(C.F2 / "data/hx1-20261126/train-v1.json")]
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", *files, f"{C.HOST}:{RH}/"], timeout=600)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", *[str(HERE.parent / "hx1" / f) for f in HX1_CORE],
                   f"{C.HOST}:{RH}/hx1/"])
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", str(HERE.parent / "hx3/probes/warm.py"),
                   f"{C.HOST}:{RH}/probes/"])
    got = C.retry(C.ssh, f"sha256sum {C.L}/src/fused2/{LIB}").split()[0]
    assert got == LIB_SHA, ("lib-v5 on Leonardo differs", got)


def ev_line(name, cand_rel, seed, budget, opt_seed, cache=True):
    """Plan line for one evaluator run; cand_rel is relative to the remote hx4 dir (e.g. cands/r01/c.py)."""
    kill = int(budget) + 600 + 240
    return (f"{name} {kill} @H@/evaluator.py --candidate @H@/{cand_rel} --topology-seed {seed} --budget-s {budget} "
            f"--train @H@/train-v1.json --require-gpu --library {LIB} --opt-seed {opt_seed}"
            + (f" --cache-root {CACHE}" if cache else "") + f" --out @O@/{name}.json")


def dev_lines(tag, cand_rel):
    return [ev_line(f"{key(c, o)}-{tag}", cand_rel, s, DEV_BUDGET, o) for c, s, o in PAIRS]


def stage_cands(batch, cands):
    """Copy {file name: local path} to DATA/cands/<batch>/ and to the cluster; returns the remote-relative dir."""
    d = DATA / "cands" / batch
    d.mkdir(parents=True, exist_ok=True)
    for fname, src in cands.items():
        if Path(src).resolve() != (d / fname).resolve():
            shutil.copyfile(src, d / fname)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", str(d), f"{C.HOST}:{RH}/cands/"])
    return f"cands/{batch}"


def submit(batch, lines, nodes, debug=True, minutes=30, tag="hx4"):
    assert len(lines) <= 4 * nodes, (len(lines), nodes)
    plan = DATA / "plans" / f"{batch}.txt"
    plan.parent.mkdir(parents=True, exist_ok=True)
    plan.write_text("\n".join(lines) + "\n")
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", str(plan), f"{C.HOST}:{RH}/plan-{batch}.txt"])
    q = f"--qos=boost_qos_dbg --time=00:{minutes:02d}:00" if debug else f"--time={minutes // 60}:{minutes % 60:02d}:00"
    out = C.retry(C.ssh, f"cd {RH} && sbatch --parsable --account={ACCOUNT} {q} --nodes={nodes} --ntasks={4 * nodes} "
                         f"hx4.sbatch {RH}/plan-{batch}.txt {RRUNS}/{batch}")
    jid = out.strip().split(";")[0]
    assert jid.isdigit(), out
    rec = dict(batch=batch, job=jid, account=ACCOUNT, qos="boost_qos_dbg" if debug else "normal", minutes=minutes,
               nodes=nodes, gpus=4 * nodes, runs=len(lines), plan=str(plan.relative_to(C.ROOT)),
               plan_sha256=hashlib.sha256(plan.read_bytes()).hexdigest(), submitted=time.strftime("%Y-%m-%d %H:%M %Z"))
    with _LOCK, open(DATA / "jobs.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    C.note(f"{tag} {batch}: {jid} ({rec['qos']}, {minutes} min, {len(lines)} runs, {nodes} nodes, runs/hx4/{batch}) "
           f"submitted {time.strftime('%b %d %H:%M %Z')}")
    return jid


def book(jid, gpus):
    st, el = C.state(jid)
    with _LOCK:
        p = DATA / "gpu_ledger.json"
        d = json.loads(p.read_text()) if p.exists() else {}
        d[str(jid)] = round(C.gpu_hours(el, gpus), 3)
        p.write_text(json.dumps(d, indent=1))
    return st, el, d[str(jid)]


def gpu_spent():
    tot = 0.0
    for f in ("gpu_ledger.json", "gpu_ledger_galvani.json"):
        p = DATA / f
        if p.exists():
            d = json.loads(p.read_text())
            tot += sum(v if isinstance(v, (int, float)) else v["a100_h"] for v in d.values())
    return tot


def pull(batch):
    dst = DATA / "raw" / batch
    dst.mkdir(parents=True, exist_ok=True)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", f"{C.HOST}:{RRUNS}/{batch}/", f"{dst}/"], timeout=900)
    return dst


def run(batch, lines, nodes, debug=True, minutes=30, tag="hx4", poll=60):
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


def commit_frac(dst, name):
    """Commit fraction from the frame's log line in the run's stdout (None if missing or deadline missed)."""
    p = dst / f"{name}.stdout.txt"
    if not p.exists():
        return None
    for l in p.read_text().splitlines():
        if "HX4 commit " in l and "at frac" in l:
            try:
                return float(l.split("at frac")[1].split()[0])
            except (IndexError, ValueError):
                return None
    return None


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sync":
        sync()
    elif cmd == "cases":
        write_cases()
    elif cmd == "state":
        print(C.state(sys.argv[2]))
