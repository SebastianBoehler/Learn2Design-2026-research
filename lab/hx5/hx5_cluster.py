"""HX5 Galvani plumbing (docs/operations/mlcloud.md; account gehler, a100-galvani, QOS normal). Every job goes through
lab/hx5/galvani/submit.sh (held submit, nonce, ledger, verify, release). Only job IDs recorded in data/hx5-20261129/
jobs.jsonl are queried or pulled; no other job is touched.

    .venv/bin/python lab/hx5/hx5_cluster.py setup | identity | mine
"""
import hashlib, json, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster_galvani as G  # noqa: E402  (ssh/rsync/retry helpers only)

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/hx5-20261129"
GS1G = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g"
R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/hx5"
CAP = 36            # our RUNNING Galvani jobs, every campaign (owner, November 29: the cap is on concurrent jobs)
HX5_MAX = 32        # HX5's own queued-or-running share
CT1_FILES = ("algo.py", "policy.py", "global_phase.py", "runner.py")
HX1_FILES = ("context.py", "sandbox.py")
_LOCK = threading.Lock()


def rsync(*a, timeout=900):
    return G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *a], timeout=timeout)


def ssh(cmd, timeout=180):
    return G.retry(G.ssh, cmd, timeout=timeout)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def setup():
    """Own campaign root: fused2 and differometor-fast copied from GS1-G's executed tree (cluster side), CT1/HX1 files
    from this checkout, the HX5 runner, controller, donor table and training set. GS1-G's CUDA 12 venv is used read-only."""
    ssh(f"umask 077; mkdir -p -m 700 {R} {R}/src/ct1 {R}/src/hx1 {R}/src/hx5 {R}/cands {R}/runs {R}/slurm; "
        f"test -d {R}/fused2 || cp -a {GS1G}/fused2 {R}/fused2; test -d {R}/dff || cp -a {GS1G}/dff {R}/dff")
    rsync(*[str(ROOT / "lab/ct1" / f) for f in CT1_FILES], f"{G.HOST}:{R}/src/ct1/")
    rsync(*[str(ROOT / "lab/hx1" / f) for f in HX1_FILES], f"{G.HOST}:{R}/src/hx1/")
    rsync(str(HERE / "hx5_runner.py"), str(HERE / "galvani/job.sbatch"), str(HERE / "galvani/submit.sh"),
          str(F2 / "data/hx4-20261128/donor-diag-table.json"), str(DATA / "train-hx5.json.gz"), f"{G.HOST}:{R}/src/hx5/")


def identity():
    """sha256 of every executed HX5-side file (local vs Galvani) plus the fused2/dff tree hashes (GS1-G vs HX5)."""
    loc = {f"src/ct1/{f}": sha(ROOT / "lab/ct1" / f) for f in CT1_FILES}
    loc |= {f"src/hx1/{f}": sha(ROOT / "lab/hx1" / f) for f in HX1_FILES}
    loc |= {"src/hx5/hx5_runner.py": sha(HERE / "hx5_runner.py"), "src/hx5/job.sbatch": sha(HERE / "galvani/job.sbatch"),
            "src/hx5/submit.sh": sha(HERE / "galvani/submit.sh"),
            "src/hx5/donor-diag-table.json": sha(F2 / "data/hx4-20261128/donor-diag-table.json"),
            "src/hx5/train-hx5.json.gz": sha(DATA / "train-hx5.json.gz"), "fused2/assets/lib-v5.json":
            sha(F2 / "assets/lib-v5.json")}
    out = ssh(f"cd {R} && sha256sum {' '.join(loc)}").split("\n")
    rem = {l.split()[1]: l.split()[0] for l in out if l.strip()}
    tree = "find . -type f ! -path '*__pycache__*' | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-64"
    trees = {f"{b}:{d}": ssh(f"cd {b}/{d} && {tree}").strip() for d in ("fused2", "dff") for b in (GS1G, R)}
    diff = sorted(k for k in loc if loc[k] != rem.get(k))
    rec = dict(checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), local=loc, galvani=rem,
               differences=diff, trees=trees, venv=f"{GS1G}/venv-cu12")
    (DATA / "galvani-source-identity.json").write_text(json.dumps(rec, indent=1))
    same = all(trees[f"{GS1G}:{d}"] == trees[f"{R}:{d}"] for d in ("fused2", "dff"))
    print(f"{len(loc)} files, differences {diff}; fused2/dff trees equal to GS1-G: {same}")
    assert not diff and same


def mine():
    """Number of our running Galvani jobs (every campaign); pending jobs do not count against the cap."""
    out = ssh("squeue -u $USER -h -t RUNNING -o %i")
    return len([l for l in out.split() if l.strip()])


def stage(rel, src):
    """Copy a candidate to {R}/<rel> (rel = cands/<file>.py)."""
    rsync(str(src), f"{G.HOST}:{R}/{rel}")


def submit(task, name, cand_rel, topo, oseed, budget, batch, wall):
    out = ssh(f"bash {R}/src/hx5/submit.sh {task} {name} {cand_rel} {topo} {oseed} {budget} {R}/runs/{batch} {wall}",
              timeout=240)
    jid = out.strip().splitlines()[-1]
    assert jid.isdigit(), out
    rec = dict(task=task, name=name, batch=batch, cand=cand_rel, topology_seed=topo, optimizer_seed=oseed,
               budget=budget, job=jid, submitted_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    with _LOCK, open(DATA / "jobs.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    return jid


def states(jids):
    """{job: (state, elapsed)} from sacct for our recorded job IDs."""
    if not jids:
        return {}
    res = {}
    for i in range(0, len(jids), 200):
        out = ssh(f"sacct -X -n -P -j {','.join(jids[i:i + 200])} -o JobID,State,Elapsed")
        for l in out.strip().splitlines():
            j, st, el = l.split("|")
            res[j] = (st.split()[0], el)
    return res


def pull(batch, name):
    dst = DATA / "raw" / batch
    dst.mkdir(parents=True, exist_ok=True)
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", f"--include={name}", f"--include={name}/***",
                   f"--include={name}.*", "--exclude=*", f"{G.HOST}:{R}/runs/{batch}/", f"{dst}/"], timeout=600)
    return dst


def jobs():
    p = DATA / "jobs.jsonl"
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def ledger():
    js = jobs()
    st = states([j["job"] for j in js])
    led = {j["job"]: dict(batch=j["batch"], name=j["name"], state=st.get(j["job"], ("?", "0"))[0],
                          elapsed=st.get(j["job"], ("?", "00:00:00"))[1],
                          a100_h=round(G._secs(st.get(j["job"], ("?", "00:00:00"))[1]) / 3600, 3)) for j in js}
    (DATA / "gpu_ledger_galvani.json").write_text(json.dumps(led, indent=1))
    return sum(v["a100_h"] for v in led.values())


if __name__ == "__main__":
    {"setup": setup, "identity": identity, "mine": lambda: print(mine()), "ledger": lambda: print(ledger())}[sys.argv[1]]()
