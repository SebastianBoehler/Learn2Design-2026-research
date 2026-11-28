"""GS1-G (docs/research/2026-11-28-gs1-galvani-addendum.md): the decisive GS1 arms as a self-contained Galvani block.

    .venv/bin/python lab/gs1/galvani.py stage        # copy the executed source tree from Leonardo $L/src (scratch)
    .venv/bin/python lab/gs1/galvani.py sync | check # upload to sb/gs1g; sha256 manifest diff Leonardo vs Galvani
    .venv/bin/python lab/gs1/galvani.py tasks        # writes plan/galvani-g-tasks.txt (40 lines, case-major)
    .venv/bin/python lab/gs1/galvani.py smoke        # short unscored runs (QDIR empty: no chaining)
    .venv/bin/python lab/gs1/galvani.py start N      # upload the queue (once) and start N lanes (next.sh)
    .venv/bin/python lab/gs1/galvani.py status | pull | ledger

Every job goes through lab/gs1/galvani/submit.sh (held submit, nonce, ledger, verify, release). Only job IDs recorded
in the queue's launched.txt or galvani-g-jobs.json are queried or pulled; no other job is touched.
"""
import hashlib, json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster_galvani as G  # noqa: E402  (ssh/rsync/retry/_secs helpers only)

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gs1-20261128"
TASKS = DATA / "plan/galvani-g-tasks.txt"
JOBS = DATA / "galvani-g-jobs.json"
STAGE = Path(os.environ.get("GS1G_STAGE", "/private/tmp/gs1g-leo-src"))
LEO, LSRC = "cineca-leonardo", "/leonardo_work/AIFAC_P02_1675/l2d/src"
R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/gs1g"
Q = f"{R}/queue/gs1g"
OLD_VENV = "/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv"
R4 = [(f"r4-c{l.split()[0]}", int(l.split()[1]), int(l.split()[2]))
      for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
GLOBAL = "--policy global --global-frac 0.40 --threshold -0.3"
ARMS = {"ctl": ("ctl", ""), "global40": ("ct1", f"{GLOBAL} --steered frozen/steered-r14.py"),
        "anneal40": ("ann", f"{GLOBAL} --steered gs1/anneal.py"), "rep2-long-4h": ("hx1", "cands/rep2-long.py")}
# relative path on Leonardo $L/src -> relative path below $R on Galvani
FILES = {**{f"ct1/{f}": f"src/ct1/{f}" for f in ("algo.py", "policy.py", "global_phase.py", "runner.py",
                                                 "det_check.py", "frozen/steered-r14.py")},
         **{f"gs1/{f}": f"src/gs1/{f}" for f in ("anneal.py", "runner_anneal.py", "cands/rep2-long.py")},
         **{f"hx1/{f}": f"src/hx1/{f}" for f in ("evaluator.py", "context.py", "sandbox.py", "train-v1.json")},
         "fused2/assets/lib-v4.json": "fused2/assets/lib-v4.json",
         "fused2/assets/endpoint_library.json": "fused2/assets/endpoint_library.json"}  # in fused_runner's package hash
EXCL = ("--exclude=__pycache__", "--exclude=/leonardo", "--exclude=/runs")
CTRL = ("job.sbatch", "submit.sh", "next.sh", "requirements-leo.txt", "venv.sbatch")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rsync(*a, timeout=900):
    return G.retry(G.sh, ["rsync", "-a", "--checksum", *a], timeout=timeout)


def stage():
    for d in ("ct1/frozen", "gs1/cands", "hx1", "fused2/assets", "dff-src"):
        (STAGE / d).mkdir(parents=True, exist_ok=True)
    for src in FILES:
        rsync(f"{LEO}:{LSRC}/{src}", str(STAGE / src))
    rsync(*EXCL, f"{LEO}:{LSRC}/fused2/", f"{STAGE}/fused2/")  # whole tree: data files are read too
    rsync(*EXCL, f"{LEO}:{LSRC}/differometor-fast/src/", f"{STAGE}/dff-src/")
    print(sum(1 for p in STAGE.rglob("*") if p.is_file()), "files staged")


def sync():
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {R} {R}/src/ct1/frozen {R}/src/gs1/cands {R}/src/hx1 {R}/fused2/assets "
                   f"{R}/dff/src {R}/runs {R}/slurm {R}/queue")
    for src, dst in FILES.items():
        rsync("--chmod=go-rwx", str(STAGE / src), f"{G.HOST}:{R}/{dst}")
    rsync("--chmod=go-rwx", *EXCL, f"{STAGE}/fused2/", f"{G.HOST}:{R}/fused2/")
    rsync("--chmod=go-rwx", *EXCL, f"{STAGE}/dff-src/", f"{G.HOST}:{R}/dff/src/")
    rsync("--chmod=go-rwx", *[str(HERE / "galvani" / f) for f in CTRL], f"{G.HOST}:{R}/src/gs1/")


TREE = "find . -type f ! -path '*__pycache__*' ! -path './leonardo/*' ! -path './runs/*' | LC_ALL=C sort | xargs sha256sum"


def manifest(host, base, pairs, trees):
    """sha256 of each mapped file, plus a hash and file count of each whole tree (relative paths, sorted)."""
    cmd = f"cd {base} && sha256sum {' '.join(pairs)}" + "".join(
        f" && echo TREE $(cd {t} && {TREE} | sha256sum | cut -c1-64) $(cd {t} && {TREE} | wc -l)" for t in trees)
    out = G.retry(G.sh, ["ssh", "-o", "BatchMode=yes", host, cmd]).strip().splitlines()
    files = {l.split()[1]: l.split()[0] for l in out if not l.startswith("TREE")}
    return files, [l.split()[1:] for l in out if l.startswith("TREE")]


def check():
    """Executed-source identity: every file GS1 runs, Leonardo $L/src vs Galvani sb/gs1g (paths mapped)."""
    f2 = sorted(p.name for p in (STAGE / "fused2").glob("*.py"))
    leo_rel = list(FILES) + [f"fused2/{f}" for f in f2]
    gal_rel = list(FILES.values()) + [f"fused2/{f}" for f in f2]
    leo, leo_dff = manifest(LEO, LSRC, leo_rel, (f"{LSRC}/differometor-fast/src", f"{LSRC}/fused2"))
    gal, gal_dff = manifest(G.HOST, R, gal_rel, (f"{R}/dff/src", f"{R}/fused2"))
    rows = [dict(leonardo=a, galvani=b, sha256_leonardo=leo.get(a), sha256_galvani=gal.get(b))
            for a, b in zip(leo_rel, gal_rel)]
    diff = [r for r in rows if r["sha256_leonardo"] != r["sha256_galvani"] or not r["sha256_leonardo"]]
    rec = dict(checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), files=rows, differences=diff,
               trees_differometor_fast_src_and_fused2=dict(leonardo=leo_dff, galvani=gal_dff),
               controller={f: sha(HERE / "galvani" / f) for f in CTRL})
    (DATA / "galvani-g-source-identity.json").write_text(json.dumps(rec, indent=1))
    print(f"{len(rows)} files, {len(diff)} differences; trees (dff src, fused2) {gal_dff}, equal: {leo_dff == gal_dff}")
    assert not diff and leo_dff == gal_dff


def tasks():
    """Case-major, so the four arms of a case start together; arms in a fixed order within a case."""
    lines = [" ".join(x for x in (f"{a}-{c}", k, str(t), str(o), "14400", f) if x).rstrip()
             for c, t, o in R4 for a, (k, f) in ARMS.items()]
    TASKS.write_text("\n".join(lines) + "\n")
    print(len(lines), "tasks")


SMOKE = [  # (name, case, arm, budget, venv) -- not scored
    ("ctl-r4-c3-cu12", "r4-c3", "ctl", 300, None), ("ctl-r4-c3-cu13", "r4-c3", "ctl", 300, OLD_VENV),
    ("ctl-r4-c2-cu12", "r4-c2", "ctl", 300, None), ("ctl-r4-c10-cu12", "r4-c10", "ctl", 300, None),
    ("global40-r4-c3", "r4-c3", "global40", 1080, None), ("anneal40-r4-c5", "r4-c5", "anneal40", 1080, None),
    ("rep2-long-r4-c7", "r4-c7", "rep2-long-4h", 600, None),
    # second attempt (first four failed in 3-12 s: assets/endpoint_library.json was not copied; global40/anneal40
    # smokes 3176088/3176089 cancelled before they started)
    ("ctl-r4-c3-cu12-b", "r4-c3", "ctl", 300, None), ("ctl-r4-c3-cu13-b", "r4-c3", "ctl", 300, OLD_VENV),
    ("ctl-r4-c2-cu12-b", "r4-c2", "ctl", 300, None), ("ctl-r4-c10-cu12-b", "r4-c10", "ctl", 300, None),
    ("global40-r4-c3-b", "r4-c3", "global40", 1080, None), ("anneal40-r4-c5-b", "r4-c5", "anneal40", 1080, None)]
# third attempt: the -b set and rep2-long failed in 6-7 s (differometor_fast/data/gravitune_grids.json missing; the
# whole differometor-fast src and fused2 trees are now copied and hashed)
SMOKE += [(n.replace("-b", "") + "-c", c, a, b, v) for n, c, a, b, v in SMOKE if n.endswith("-b")] + \
         [("rep2-long-r4-c7-c", "r4-c7", "rep2-long-4h", 600, None)]


def record(entry):
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs=[])
    rec["jobs"].append(entry)
    JOBS.write_text(json.dumps(rec, indent=1))


def smoke(only=None):
    by = {c: (t, o) for c, t, o in R4}
    done = {j["name"] for j in json.loads(JOBS.read_text())["jobs"]} if JOBS.exists() else set()
    for name, case, arm, bud, venv in SMOKE:
        if name in done or (only and name not in only):
            continue
        kind, flags = ARMS[arm]
        env = (f"GS1_VENV={venv} " if venv else "") + (f"GS1_DEP={os.environ['GS1_DEP']} " if os.environ.get("GS1_DEP") else "")
        out = G.ssh(f"{env}bash {R}/src/gs1/submit.sh '' smoke-{name} {name} {kind} {by[case][0]} {by[case][1]} {bud} "
                    f"{R}/runs/smoke 01:15:00 {flags}", timeout=240)
        jid = out.strip().splitlines()[-1]
        assert jid.isdigit(), out
        record(dict(batch="smoke", name=name, arm=arm, case=case, budget=bud, venv=venv or f"{R}/venv-cu12", id=jid,
                    submitted=time.strftime("%Y-%m-%dT%H:%M:%S%z")))
        print(name, jid, flush=True)


def start(n):
    if G.ssh(f"test -e {Q}/tasks.txt && echo yes || true").strip() != "yes":
        G.ssh(f"umask 077; mkdir -p -m 700 {Q} {R}/runs/gs1g")
        rsync("--chmod=go-rwx", str(TASKS), f"{G.HOST}:{Q}/tasks.txt")
    for _ in range(n):
        G.retry(G.ssh, f"bash {R}/src/gs1/next.sh {Q}", tries=1)
    print(G.ssh(f"cat {Q}/launched.txt"))


def launched():
    out = G.retry(G.ssh, f"cat {Q}/launched.txt 2>/dev/null || true")
    rows = [l.split() for l in out.splitlines() if l.strip()]
    smk = json.loads(JOBS.read_text())["jobs"] if JOBS.exists() else []
    return [dict(batch="gs1g", name=r[0], id=r[1]) for r in rows] + smk


def states(jobs):
    if not jobs:
        return {}
    out = G.retry(G.ssh, f"sacct -X -n -P -j {','.join(j['id'] for j in jobs)} -o JobID,State,Elapsed,NodeList")
    return {l.split("|")[0]: l.split("|")[1:] for l in out.strip().splitlines()}


def status():
    js = launched()
    st = states(js)
    for j in js:
        print(j["batch"], j["name"], j["id"], *st.get(j["id"], ["?"]))


def pull():
    for b in ("smoke", "gs1g"):
        dst = DATA / "raw" / f"galvani-g-{b}"
        dst.mkdir(parents=True, exist_ok=True)
        rsync(f"{G.HOST}:{R}/runs/{b}/", f"{dst}/")
    rsync(f"{G.HOST}:{Q}/", f"{DATA}/raw/galvani-g-gs1g/queue/")


def ledger():
    js = launched()
    st = states(js)
    led = {j["id"]: dict(batch=j["batch"], name=j["name"], state=st[j["id"]][0], elapsed=st[j["id"]][1],
                         node=st[j["id"]][2], a100_h=round(G._secs(st[j["id"]][1]) / 3600, 3))
           for j in js if j["id"] in st}
    (DATA / "gpu_ledger_galvani_g.json").write_text(json.dumps(led, indent=1))
    fin = [v for v in led.values() if v["state"].split()[0] not in G.TERMINAL_WAIT]
    print(f"{sum(v['a100_h'] for v in led.values()):.2f} A100-h over {len(led)} jobs ({len(fin)} finished)")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"stage": stage, "sync": sync, "check": check, "tasks": tasks, "status": status, "pull": pull, "ledger": ledger,
     "smoke": lambda: smoke(a[1:] or None), "start": lambda: start(int(a[1]))}[a[0]]()
