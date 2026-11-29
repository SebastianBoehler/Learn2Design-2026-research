"""GM1 Galvani block: offline start check (gm_sweep.py), one job per (target, arm), through lab/gm1/galvani/submit.sh.

    .venv/bin/python lab/gm1/galvani.py sync STARTS_DIR TAG       # fused2 sources + gm_sweep.py + starts -> sb/gm1
    .venv/bin/python lab/gm1/galvani.py submit TAG ARMS [--smoke]  # one job per case x arm, keeps our jobs <= CAP
    .venv/bin/python lab/gm1/galvani.py status | pull TAG | ledger
Only job IDs recorded in data/gm1-20261129/galvani-jobs.json are queried, pulled or accounted; no other job is touched.
"""
import json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
import cluster_galvani as G  # noqa: E402

F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gm1-20261129"
JOBS = DATA / "galvani-jobs.json"
R = "/mnt/lustre/work/gehler/gfh527/learn2design/sb/gm1"
CAP = 34  # owner: <= 36 of ours across campaigns; leave headroom for HX5/ST2


def jobs():
    return json.loads(JOBS.read_text()) if JOBS.exists() else []


def rs(srcs, dst):
    G.retry(G.sh, ["rsync", "-e", G.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *map(str, srcs), dst], timeout=900)


def sync(starts_dir, tag):
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {R} {R}/src {R}/fused2 {R}/starts/{tag} {R}/runs/{tag} {R}/slurm")
    rs(sorted(F2.glob("*.py")) + [HERE / "gm_sweep.py"], f"{G.HOST}:{R}/fused2/")  # imports reach far (pf0, prune)
    rs([HERE / "galvani/job.sbatch", HERE / "galvani/submit.sh"], f"{G.HOST}:{R}/src/")
    G.retry(G.ssh, f"umask 077; mkdir -p -m 700 {R}/gm1 {R}/starts/data {R}/runs/models")
    rs([HERE / f for f in ("encoding.py", "model.py", "train.py", "data.py")], f"{G.HOST}:{R}/gm1/")
    rs(sorted(DATA.glob("train-*.json.gz")), f"{G.HOST}:{R}/starts/data/")
    rs(sorted(Path(starts_dir).glob("*.npz")), f"{G.HOST}:{R}/starts/{tag}/")
    print(G.ssh(f"cd {R} && sha256sum fused2/*.py src/* starts/{tag}/*.npz"))


def ours_in_queue():
    out = G.retry(G.ssh, "squeue -u $USER -h -o '%i'")
    return len([l for l in out.split() if l.strip()])


def submit(tag, arms, smoke=False, grouped=False, only=None, label=None):
    """One job per case and arm; grouped: one job per case running every arm in sequence (label 'all')."""
    cases = {c["case"]: c for c in json.loads((F2 / "data/hx3-20261128/fresh3-cases.json").read_text())["cases"]}
    rec = jobs()
    done = {(j["tag"], j["case"], j["arm"]) for j in rec}
    arms = ["+".join(arms)] if grouped else arms  # '+': sbatch --export splits values at commas
    todo = [(c, v["topology_seed"], a) for c, v in cases.items() for a in arms
            if (tag + ("-smoke" if smoke else ""), c, a) not in done and (DATA / f"starts-{tag}/{c}.npz").exists()]
    if smoke:
        todo = todo[:1]
    if only:
        todo = [t for t in todo if t[0] in only]
    for case, seed, arm in todo:
        while ours_in_queue() >= CAP:
            time.sleep(120)
        t = tag + ("-smoke" if smoke else "")
        label = label or ("all" if grouped else arm)
        name = f"{t}-{case}-{label}"
        extra = "--n 64 --deep-top 8 --steps 50 --deep-steps 100" if smoke else ""
        cmd = (f"bash {R}/src/submit.sh {name}-{int(time.time())} {name} {seed} {arm} {R}/starts/{tag}/{case}.npz "
               f"{R}/runs/{t}/{case}-{label}.json {'0:30:00' if smoke else ('9:00:00' if grouped else '3:00:00')} {extra}")
        jid = G.retry(G.ssh, cmd).strip().splitlines()[-1]
        assert jid.isdigit(), jid
        rec.append(dict(tag=t, case=case, arm=arm, topology_seed=seed, job_id=jid, submitted=time.time()))
        JOBS.write_text(json.dumps(rec, indent=1))
        print(name, jid, flush=True)


def status():
    ids = ",".join(j["job_id"] for j in jobs())
    print(G.ssh(f"sacct -j {ids} -X -n -o JobID,JobName%40,State,Elapsed,ExitCode") if ids else "no jobs")


def pull(tag):
    dst = DATA / f"raw-{tag}"
    dst.mkdir(parents=True, exist_ok=True)
    rs([f"{G.HOST}:{R}/runs/{tag}/"], str(dst) + "/")
    print(len(list(dst.glob("*.json"))), "results in", dst)


def ledger():
    ids = ",".join(j["job_id"] for j in jobs())
    out = G.ssh(f"sacct -j {ids} -X -n -P -o JobID,JobName,State,ElapsedRaw,AllocTRES")
    rows, gpu_h = [], 0.0
    for l in out.splitlines():
        jid, name, state, el, tres = l.split("|")
        g = 1 if "gpu=1" in tres or "gres/gpu=1" in tres else (0 if "gpu" not in tres else int(tres.split("gpu=")[1].split(",")[0]))
        h = int(el or 0) * g / 3600
        gpu_h += h
        rows.append(dict(job_id=jid, name=name, state=state, elapsed_s=int(el or 0), gpus=g, a100_h=round(h, 3)))
    (DATA / "gpu_ledger_galvani.json").write_text(json.dumps(dict(total_a100_h=round(gpu_h, 2), jobs=rows), indent=1))
    print(f"{gpu_h:.2f} A100-h over {len(rows)} jobs")


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:]
    if cmd == "sync":
        sync(*rest)
    elif cmd == "submit":
        opt = {k: rest[rest.index(k) + 1] for k in ("--only", "--label") if k in rest}
        submit(rest[0], rest[1].split(","), smoke="--smoke" in rest, grouped="--grouped" in rest,
               only=opt["--only"].split(",") if "--only" in opt else None, label=opt.get("--label"))
    elif cmd == "train":  # train DATASET_NAME STEPS: one GPU job, model -> runs/models/<name>.pkl
        name, steps = rest[0], rest[1]
        jid = G.retry(G.ssh, f"bash {R}/src/submit.sh train-{name}-{int(time.time())} train-{name} 0 train "
                             f"{R}/starts/data/train-{name}.json.gz {R}/runs/models/model-{name}-{steps}.pkl 4:00:00 "
                             f"--steps {steps}").strip().splitlines()[-1]
        rec = jobs(); rec.append(dict(tag="train", case=name, arm="train", job_id=jid, submitted=time.time()))
        JOBS.write_text(json.dumps(rec, indent=1)); print(jid)
    elif cmd == "status":
        status()
    elif cmd == "pull":
        pull(rest[0])
    elif cmd == "ledger":
        ledger()
    else:
        raise SystemExit(__doc__)
